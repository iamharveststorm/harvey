import http.client
import json
import urllib.error

import pytest

from harvey_brain.cloud import BackupChat, YandexChat, cloud_settings
from harvey_brain.llm import OllamaChat
from harvey_brain.persona import REPLY_SCHEMA
from harvey_brain.reply import Reply

GOOD = {"choices": [{"message": {"content": '{"say":"Привет!","emote":"happy","goal":"none"}'}}]}


class Http:
    def __init__(self, response=GOOD):
        self.response, self.calls = response, []

    def __call__(self, url, payload, timeout, headers):
        self.calls.append((url, payload, timeout, headers))
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def cloud(http, **kw):
    return YandexChat("qwen4-35b-a3b", "секрет", "folder1", post=http, **kw)


def test_request_and_reply():
    http = Http()
    assert cloud(http, about=lambda: "Собеседника зовут Аня.").ask("привет") == Reply("Привет!", "happy", None)
    url, body, timeout, headers = http.calls[0]
    assert url == "https://ai.api.cloud.yandex.net/v1/chat/completions" and timeout <= 10
    assert body["model"] == "gpt://folder1/qwen4-35b-a3b"
    assert body["temperature"] == 0.3 and body["reasoning_effort"] == "none"      # при 0,7 — иероглифы в русском
    assert body["response_format"]["json_schema"]["schema"] == REPLY_SCHEMA
    assert body["messages"][1]["content"] == "Собеседника зовут Аня." and body["messages"][-1]["content"] == "привет"
    assert headers == {"Authorization": "Bearer секрет", "OpenAI-Project": "folder1"}


@pytest.mark.parametrize("bad", [
    urllib.error.URLError("нет сети"), TimeoutError(), http.client.IncompleteRead(b""),
    urllib.error.HTTPError("u", 402, "нет денег", {}, None),
    {"error": {"message": "model_call_error"}}, {"choices": []}, {"choices": [{"message": {"content": None}}]},
    {"choices": [{"message": {"content": ""}}]}, {"choices": None}, []])
def test_any_cloud_failure_is_fallback(bad):
    chat = cloud(Http(bad))
    assert chat.ask("привет") is chat.FALLBACK and chat.history == []
    assert chat.warm() is False


class Ollama:
    def __init__(self, ok=True):
        self.ok, self.payloads = ok, []

    def __call__(self, url, payload, timeout):
        self.payloads.append(payload)
        if not self.ok:
            raise urllib.error.URLError("x")
        return {"message": {"content": '{"say":"Я местный.","emote":"happy","goal":"none"}'}}


def pair(http, ollama, now=None):
    out, now = [], now or [0.0]
    return BackupChat(cloud(http), OllamaChat("qwen3.5:9b", post=ollama), out=out.append, clock=lambda: now[0]), out


def test_cloud_answers_and_local_is_not_touched():
    ollama = Ollama()
    chat, out = pair(Http(), ollama)
    assert chat.warm() and chat.ask("привет").say == "Привет!"
    assert ollama.payloads == [] and out == []


def test_no_internet_local_answers_with_the_same_history():
    http, ollama = Http(), Ollama()
    chat, out = pair(http, ollama)
    chat.ask("раз")
    http.response = urllib.error.URLError("нет сети")
    assert chat.ask("два").say == "Я местный."
    assert [m["content"] for m in ollama.payloads[0]["messages"][1:]] == ["раз", "Привет!", "два"]
    assert len(out) == 1 and "qwen3.5:9b" in out[0]


def test_cloud_is_retried_after_a_pause_and_gets_the_history_back():
    http, now = Http(urllib.error.URLError("нет сети")), [100.0]
    chat, out = pair(http, Ollama(), now)
    chat.ask("раз")
    now[0] += 29
    chat.ask("два")
    assert len(http.calls) == 1                         # облако не дёргаем на каждой фразе: таймаут — это молчание
    http.response = GOOD
    now[0] += 2
    assert chat.ask("три").say == "Привет!"
    assert [m["content"] for m in http.calls[-1][1]["messages"][1:]] == ["раз", "Я местный.", "два", "Я местный.", "три"]
    assert len(out) == 2 and "облак" in out[1].lower()


def test_both_down():
    chat, _ = pair(Http(TimeoutError()), Ollama(ok=False))
    assert chat.warm() is False
    assert chat.ask("привет") == OllamaChat.FALLBACK


def test_warm_without_internet_warms_the_local_model_and_first_question_goes_there():
    http, ollama = Http(TimeoutError()), Ollama()
    chat, _ = pair(http, ollama)
    assert chat.warm() is True and len(ollama.payloads) == 1
    chat.ask("привет")
    assert len(http.calls) == 1


def test_settings_from_home_and_env(tmp_path):
    (tmp_path / "llm.json").write_text(json.dumps({"folder": "f1"}), "utf-8")
    assert cloud_settings(tmp_path, {"HARVEY_LLM_KEY": " k \n"}) == ("k", "f1")


@pytest.mark.parametrize("text", [None, "{", "[]", "{}", '{"folder": 5}'])
def test_no_settings_no_cloud(tmp_path, text):
    if text is not None:
        (tmp_path / "llm.json").write_text(text, "utf-8")
    assert cloud_settings(tmp_path, {"HARVEY_LLM_KEY": "k"}) is None


def test_no_key_no_cloud(tmp_path, monkeypatch):
    monkeypatch.setattr("harvey_brain.cloud.user_variable", lambda name: "")
    (tmp_path / "llm.json").write_text('{"folder": "f1"}', "utf-8")
    assert cloud_settings(tmp_path, {}) is None
