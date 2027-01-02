"""LLM в облаке (Yandex AI Studio) и запасная локальная модель, когда облако не отвечает (нет интернета, денег, ключа)."""
import http.client
import json
import os
import time
import urllib.request
from pathlib import Path

from .llm import OllamaChat
from .persona import REPLY_SCHEMA
from .reply import Reply

URL = "https://ai.api.cloud.yandex.net/v1"
KEY_VARIABLE = "HARVEY_LLM_KEY"
SETTINGS_FILE = "llm.json"      # в папке памяти, вне репозитория: {"folder": "<идентификатор каталога>"}
TEMPERATURE = 0.3               # при 0,7 Qwen4 вставляет в русские слова иероглифы и латиницу (замер 2027-01-02)
RETRY_S = 30.0                  # после сбоя столько не ждать облако: каждый таймаут — это молчание Харви


def user_variable(name: str) -> str:
    """Переменная пользователя Windows из реестра: программы, запущенные до её создания, в окружении её не видят."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            return str(winreg.QueryValueEx(key, name)[0])
    except (ImportError, OSError):
        return ""


def cloud_settings(home: Path, env=os.environ) -> tuple[str, str] | None:
    """(ключ, каталог) или None, если чего-то нет. Ключ никуда не печатать."""
    try:
        folder = json.loads((Path(home) / SETTINGS_FILE).read_text("utf-8"))["folder"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    key = (env.get(KEY_VARIABLE) or user_variable(KEY_VARIABLE)).strip()
    return (key, folder) if key and folder and isinstance(folder, str) else None


def post_json(url: str, payload: dict, timeout: float, headers: dict):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


class YandexChat(OllamaChat):
    """Тот же разговор (промпт, история, разбор), другой транспорт: OpenAI-совместимый API."""

    def __init__(self, model: str, key: str, folder: str, timeout: float = 6.0, post=post_json, about=lambda: ""):
        super().__init__(model, URL, timeout=timeout, post=self._send, about=about)
        self._http, self._folder = post, folder
        self._headers = {"Authorization": f"Bearer {key}", "OpenAI-Project": folder}

    def _send(self, url: str, payload: dict, timeout: float) -> dict:
        body = {"model": f"gpt://{self._folder}/{self.model}", "messages": payload["messages"],
                "temperature": TEMPERATURE, "reasoning_effort": "none",
                "response_format": {"type": "json_schema", "json_schema": {"name": "reply", "schema": REPLY_SCHEMA}}}
        try:
            content = self._http(f"{self.url}/chat/completions", body, timeout, self._headers)["choices"][0]["message"]["content"]
        except (http.client.HTTPException, LookupError, TypeError) as e:     # Яндекс шлёт ошибку модели и внутри HTTP 200
            raise ValueError("облако ответило не по форме") from e
        if not content:
            raise ValueError("пустой ответ облака")
        return {"message": {"content": content}}

    def warm(self, timeout: float | None = None) -> bool:
        return super().warm(timeout or self.timeout)


class BackupChat:
    """Отвечает облако; не смогло — локальная модель с той же историей, а облако пробуем снова через RETRY_S."""

    def __init__(self, cloud: YandexChat, local: OllamaChat, out=print, clock=time.monotonic):
        self.cloud, self.local, self._out, self._clock = cloud, local, out, clock
        self._cloud_from = float("-inf")
        self._on_local = False

    def _switch(self, on_local: bool) -> None:
        if on_local != self._on_local:
            self._out(f"Облако не отвечает — говорю через {self.local.model}." if on_local
                      else f"Облако снова на связи — говорю через {self.cloud.model}.")
        self._on_local = on_local
        if on_local:
            self._cloud_from = self._clock() + RETRY_S

    def warm(self) -> bool:
        if self.cloud.warm():
            return True
        self._switch(True)
        return self.local.warm()

    def ask(self, text: str) -> Reply:
        if self._clock() >= self._cloud_from:
            reply = self.cloud.ask(text)
            if reply is not self.cloud.FALLBACK:
                self._switch(False)
                return reply
            self._switch(True)
        self.local.history = self.cloud.history
        reply = self.local.ask(text)
        self.cloud.history = self.local.history
        return reply
