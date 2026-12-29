import argparse
import copy
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
import webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data.json"
TOKEN_PATH = ROOT / ".auth-token"
MAX_BODY = 32 * 1024
PURCHASE_STATUSES = {"needed", "ordered", "in_transit", "received", "verified"}
PURCHASE_TRANSITIONS = {
    "needed": {"ordered"},
    "ordered": {"needed", "in_transit"},
    "in_transit": {"ordered", "received"},
    "received": {"in_transit", "verified"},
    "verified": {"received"},
}
PRINT_STATUSES = {"not_ready", "ready", "sent", "printing", "printed", "verified", "reprint"}
PRINT_TRANSITIONS = {
    "not_ready": {"ready"},
    "ready": {"sent"},
    "sent": {"printing"},
    "printing": {"printed"},
    "printed": {"verified", "reprint"},
    "verified": {"reprint"},
    "reprint": {"ready"},
}
PRODUCTION_PRINT_STATUSES = {"ready", "sent", "printing", "printed", "verified"}
STATIC_PATHS = {"/", "/index.html", "/styles.css", "/app.js"}
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


class APIError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Повторяющееся поле JSON")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"Недопустимое значение JSON: {value}")


def valid_quantity(value):
    return value is None or type(value) is int and value >= 0


def valid_revision(value):
    return type(value) is int and value >= 1


PURCHASE_FIELDS = {
    "id", "name", "category", "required", "bench_required", "unit", "price_rub", "url", "search",
    "status", "ordered_qty", "received_qty", "notes", "revision", "link_kind",
}
PRINT_FIELDS = {"id", "name", "stl", "qty", "material", "status", "notes", "revision"}
STAGE_FIELDS = {"id", "title", "depends_on", "done", "description", "revision"}


def validate_purchase_text(item):
    require(all(isinstance(item[key], str) and item[key] for key in ("id", "name", "category", "unit")), "Неверные текстовые поля покупки")
    require(all(isinstance(item[key], str) for key in ("url", "search", "notes")), "Неверные текстовые поля покупки")
    require(item["link_kind"] in {"", "purchase_option", "actual_order"}, "Неверный тип ссылки")
    require(len(item["notes"]) <= 1000, "Слишком длинное примечание")


def validate_purchase_numbers(item):
    require(type(item["required"]) is int and item["required"] >= 0, "Неверное требуемое количество")
    require(type(item["bench_required"]) is int and 0 <= item["bench_required"] <= item["required"], "Неверное количество для стенда")
    require(item["price_rub"] is None or type(item["price_rub"]) is int and item["price_rub"] >= 0, "Неверная цена")
    require(item["status"] in PURCHASE_STATUSES, "Неверный статус покупки")
    require(valid_quantity(item["ordered_qty"]) and valid_quantity(item["received_qty"]), "Неверное количество")
    if item["status"] == "verified":
        require(item["received_qty"] is not None and item["received_qty"] >= item["required"], "Покупка не готова к проверке")


def validate_purchase(item):
    require("id" in item, "У покупки отсутствует id")
    require(set(item) == PURCHASE_FIELDS, f"Неверные поля покупки {item['id']}")
    validate_purchase_text(item)
    validate_purchase_numbers(item)


def validate_print(item):
    require("id" in item, "У детали отсутствует id")
    require(set(item) == PRINT_FIELDS, f"Неверные поля печати {item['id']}")
    require(all(isinstance(item[key], str) and item[key] for key in ("id", "name", "stl", "material")), "Неверные текстовые поля печати")
    require(isinstance(item["notes"], str) and len(item["notes"]) <= 1000, "Неверное примечание печати")
    require(type(item["qty"]) is int and item["qty"] > 0, "Неверное количество печати")
    require(item["status"] in PRINT_STATUSES, "Неверный статус печати")


def validate_stage(stage, stage_ids):
    require("id" in stage, "У этапа отсутствует id")
    require(set(stage) == STAGE_FIELDS, f"Неверные поля стадии {stage['id']}")
    require(all(isinstance(stage[key], str) and stage[key] for key in ("id", "title", "description")), "Неверные текстовые поля стадии")
    require(type(stage["done"]) is bool, "Неверное состояние стадии")
    require(type(stage["depends_on"]) is list, "Неверные зависимости стадии")
    require(all(isinstance(item, str) and item in stage_ids and item != stage["id"] for item in stage["depends_on"]), "Неизвестная зависимость стадии")
    require(len(stage["depends_on"]) == len(set(stage["depends_on"])), "Повторяющаяся зависимость стадии")


def validate_state(state):
    require(type(state) is dict, "Состояние должно быть объектом")
    require(set(state) == {"version", "project", "purchases", "prints", "stages"}, "Неверная структура состояния")
    require(state["version"] == 3, "Неверная версия")
    require(isinstance(state["project"], str) and state["project"], "Неверное название проекта")
    for collection in ("purchases", "prints", "stages"):
        require(type(state[collection]) is list, f"{collection} должно быть списком")
        ids = [item.get("id") for item in state[collection] if type(item) is dict]
        require(len(ids) == len(state[collection]), "У элемента отсутствует id")
        require(len(ids) == len(set(ids)), f"Повторяющийся id в {collection}")
        require(all(valid_revision(item["revision"]) for item in state[collection]), "Неверная ревизия")
    for item in state["purchases"]:
        validate_purchase(item)
    for item in state["prints"]:
        validate_print(item)
    stage_ids = {stage["id"] for stage in state["stages"]}
    for stage in state["stages"]:
        validate_stage(stage, stage_ids)


class StateStore:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()

    def read_unlocked(self):
        with self.path.open("r", encoding="utf-8") as handle:
            state = json.load(handle)
        validate_state(state)
        return state

    def read(self):
        with self.lock:
            return self.read_unlocked()

    def update(self, collection, item_id, changes, expected_revision):
        with self.lock:
            state = self.read_unlocked()
            original_item = next((item for item in state[collection] if item["id"] == item_id), None)
            if original_item is None:
                raise APIError(404, "Элемент не найден")
            candidate = copy.deepcopy(state)
            item = next(item for item in candidate[collection] if item["id"] == item_id)
            item.update(changes)
            if candidate == state:
                return state
            if expected_revision is None:
                raise APIError(400, "Для изменения требуется заголовок If-Match")
            if original_item["revision"] != expected_revision:
                raise APIError(409, "Данные изменились в другой вкладке. Обновите страницу перед сохранением")
            self.check_transition(candidate, collection, item_id, original_item["status"] if "status" in original_item else None)
            item["revision"] += 1
            if collection == "stages" and not item["done"]:
                self.cascade_reopen(candidate, item_id)
            validate_state(candidate)
            self.write_unlocked(candidate)
            return candidate

    def cascade_reopen(self, state, item_id):
        index = next(index for index, stage in enumerate(state["stages"]) if stage["id"] == item_id)
        for stage in state["stages"][index:]:
            stage["done"] = False
            if stage["id"] != item_id:
                stage["revision"] += 1

    def check_purchase_transition(self, item, previous_status):
        next_status = item["status"]
        if next_status != previous_status and next_status not in PURCHASE_TRANSITIONS[previous_status]:
            raise APIError(409, f"Недопустимый переход покупки: {previous_status} → {next_status}")
        if next_status == "verified":
            received = item["received_qty"]
            if received is None or received < item["required"]:
                raise APIError(409, "Для статуса «Проверено» укажите полученное количество не меньше требуемого")

    def check_print_transition(self, state, item, previous_status):
        next_status = item["status"]
        if next_status != previous_status and next_status not in PRINT_TRANSITIONS[previous_status]:
            raise APIError(409, f"Недопустимый переход печати: {previous_status} → {next_status}")
        if next_status != previous_status and next_status in PRODUCTION_PRINT_STATUSES:
            models = next(stage for stage in state["stages"] if stage["id"] == "models")
            if not models["done"]:
                raise APIError(409, "Производственные статусы печати доступны только после завершения этапа «Модели»")

    def check_stage_dependencies(self, state, item):
        stages = {stage["id"]: stage for stage in state["stages"]}
        missing = [stages[dependency]["title"] for dependency in item["depends_on"] if not stages[dependency]["done"]]
        if missing:
            raise APIError(409, "Сначала завершите: " + ", ".join(missing))

    def check_procurement_complete(self, state):
        blockers = [
            purchase["name"] for purchase in state["purchases"]
            if purchase["bench_required"] > 0 and (
                purchase["status"] != "verified"
                or purchase["received_qty"] is None
                or purchase["received_qty"] < purchase["bench_required"]
            )
        ]
        if blockers:
            raise APIError(409, "Для стенда ещё нужно получить и проверить: " + ", ".join(blockers))

    def check_printing_complete(self, state):
        remaining = sum(print_item["status"] != "verified" for print_item in state["prints"])
        if remaining:
            raise APIError(409, f"Этап можно завершить только после проверки всех деталей. Осталось проверить: {remaining}")

    def check_stage_transition(self, state, item):
        if not item["done"]:
            return
        self.check_stage_dependencies(state, item)
        if item["id"] == "procurement":
            self.check_procurement_complete(state)
        if item["id"] == "printing":
            self.check_printing_complete(state)

    def check_transition(self, state, collection, item_id, previous_status):
        item = next(item for item in state[collection] if item["id"] == item_id)
        if collection == "purchases":
            self.check_purchase_transition(item, previous_status)
        elif collection == "prints":
            self.check_print_transition(state, item, previous_status)
        else:
            self.check_stage_transition(state, item)

    def write_unlocked(self, state):
        backup_dir = self.path.parent / ".backups"
        backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup_path = backup_dir / f"data-{timestamp}.json"
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=".data-", suffix=".tmp", delete=False,
            ) as handle:
                temporary_path = Path(handle.name)
                json.dump(state, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            shutil.copy2(self.path, backup_path)
            os.replace(temporary_path, self.path)
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()


class PanelHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def guard_request(self, write=False, api=False):
        host_header = self.headers.get("Host", "")
        hostname = urlsplit(f"//{host_header}").hostname
        if hostname not in self.server.allowed_hosts:
            self.send_json(403, {"error": "Недопустимый Host"})
            return False
        if write:
            origin = self.headers.get("Origin")
            if origin:
                parsed = urlsplit(origin)
                if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != host_header.lower():
                    self.send_json(403, {"error": "Недопустимый Origin"})
                    return False
        if api and self.server.auth_token:
            expected = f"Bearer {self.server.auth_token}"
            if not secrets.compare_digest(self.headers.get("Authorization", ""), expected):
                self.send_json(401, {"error": "Нужен токен доступа из адреса, напечатанного при запуске"})
                return False
        return True

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self.guard_request(api=path.startswith("/api/")):
            return
        if path == "/api/health":
            self.send_json(200, {"ok": True})
            return
        if path == "/api/state":
            try:
                self.send_json(200, self.server.store.read())
            except (OSError, ValueError):
                self.send_json(500, {"error": "Не удалось прочитать состояние"})
            return
        if path.startswith("/api/"):
            self.send_json(404, {"error": "Маршрут не найден"})
            return
        if path not in STATIC_PATHS:
            self.send_json(404, {"error": "Файл не найден"})
            return
        super().do_GET()

    def do_HEAD(self):
        path = urlsplit(self.path).path
        if not self.guard_request():
            return
        if path not in STATIC_PATHS:
            self.send_json(404, {"error": "Файл не найден"})
            return
        super().do_HEAD()

    def read_payload(self):
        length_header = self.headers.get("Content-Length")
        if length_header is None:
            raise APIError(400, "Отсутствует Content-Length")
        try:
            length = int(length_header)
        except ValueError:
            raise APIError(400, "Неверный Content-Length") from None
        if length < 0 or length > MAX_BODY:
            self.close_connection = True
            raise APIError(400, "Размер запроса превышает 32 КиБ")
        try:
            text = self.rfile.read(length).decode("utf-8")
            payload = json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            raise APIError(400, "Некорректный JSON") from None
        if type(payload) is not dict or not payload:
            raise APIError(400, "Ожидается непустой JSON-объект")
        return payload

    def validate_status(self, collection, payload):
        if "status" not in payload:
            return
        statuses = PURCHASE_STATUSES if collection == "purchases" else PRINT_STATUSES
        if not isinstance(payload["status"], str) or payload["status"] not in statuses:
            raise APIError(400, "Недопустимый статус")

    def validate_quantities(self, payload):
        for field in ("ordered_qty", "received_qty"):
            if field in payload and not valid_quantity(payload[field]):
                raise APIError(400, f"{field} должно быть null или целым числом не меньше нуля")

    def validate_notes_done(self, payload):
        if "notes" in payload and (not isinstance(payload["notes"], str) or len(payload["notes"]) > 1000):
            raise APIError(400, "notes должно быть строкой длиной не более 1000 символов")
        if "done" in payload and type(payload["done"]) is not bool:
            raise APIError(400, "done должно быть boolean")

    def validate_payload(self, collection, payload):
        allowed = {
            "purchases": {"status", "ordered_qty", "received_qty", "notes"},
            "prints": {"status", "notes"},
            "stages": {"done"},
        }[collection]
        if not set(payload) <= allowed:
            raise APIError(400, "Запрос содержит недопустимые поля")
        self.validate_status(collection, payload)
        self.validate_quantities(payload)
        self.validate_notes_done(payload)
        return payload

    def expected_revision(self):
        header = self.headers.get("If-Match")
        if header is None:
            return None
        try:
            value = int(header.strip().strip('"'))
        except ValueError:
            raise APIError(400, "If-Match должен содержать номер ревизии") from None
        if value < 1:
            raise APIError(400, "Ревизия должна быть положительной")
        return value

    def do_PATCH(self):
        path = urlsplit(self.path).path
        if not self.guard_request(write=True, api=True):
            return
        match = re.fullmatch(r"/api/(purchases|prints|stages)/([^/]+)", path)
        if not match:
            self.send_json(404, {"error": "Маршрут не найден"})
            return
        try:
            payload = self.read_payload()
            collection, item_id = match.groups()
            changes = self.validate_payload(collection, payload)
            state = self.server.store.update(collection, item_id, changes, self.expected_revision())
            self.send_json(200, state)
        except APIError as error:
            self.send_json(error.status, {"error": error.message})
        except ValueError:
            self.send_json(400, {"error": "Данные не прошли проверку"})
        except OSError:
            self.send_json(500, {"error": "Не удалось сохранить состояние"})


class PanelServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, data_path, auth_token=None, allowed_hosts=None):
        self.store = StateStore(data_path)
        self.auth_token = auth_token
        self.allowed_hosts = set(allowed_hosts) if allowed_hosts is not None else set(LOCAL_HOSTS)
        super().__init__(address, PanelHandler)


def create_server(host="127.0.0.1", port=8787, data_path=DATA_PATH, auth_token=None, allowed_hosts=None):
    return PanelServer((host, port), data_path, auth_token, allowed_hosts)


def is_routable(address):
    return bool(address and not address.startswith("127."))


def probe_lan_address():
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))
        address = probe.getsockname()[0]
        return address if is_routable(address) else None
    except OSError:
        return None
    finally:
        probe.close()


def hostname_lan_address():
    try:
        addresses = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
        return next((item[4][0] for item in addresses if not item[4][0].startswith("127.")), "127.0.0.1")
    except socket.gaierror:
        return "127.0.0.1"


def windows_lan_address():
    command = (
        "$route=Get-NetRoute -DestinationPrefix '0.0.0.0/0' | "
        "Sort-Object -Property @{Expression={$_.RouteMetric + $_.InterfaceMetric}} | Select-Object -First 1; "
        "if ($route) { Get-NetIPAddress -AddressFamily IPv4 -InterfaceIndex $route.InterfaceIndex | "
        "Where-Object { $_.AddressState -eq 'Preferred' } | Select-Object -First 1 -ExpandProperty IPAddress }"
    )
    try:
        result = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command", command],
            text=True, encoding="utf-8", errors="replace", timeout=5,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return result if is_routable(result) else None


def lan_address():
    windows_address = windows_lan_address() if os.name == "nt" else None
    return windows_address or probe_lan_address() or hostname_lan_address()


def get_or_create_token():
    try:
        token = TOKEN_PATH.read_text(encoding="ascii").strip()
        if len(token) >= 24:
            return token
    except FileNotFoundError:
        pass
    token = secrets.token_urlsafe(24)
    TOKEN_PATH.write_text(token + "\n", encoding="ascii")
    return token


def allowed_hosts_for(lan):
    if not lan:
        return set(LOCAL_HOSTS)
    return set(LOCAL_HOSTS) | {lan_address(), socket.gethostname()}


def server_settings(lan):
    host = "0.0.0.0" if lan else "127.0.0.1"
    token = get_or_create_token() if lan else None
    return host, token, allowed_hosts_for(lan)


def open_panel(url):
    timer = threading.Timer(0.5, webbrowser.open, args=(url,))
    timer.daemon = True
    timer.start()


def panel_query(token):
    return "?" + urlencode({"token": token}) if token else ""


def print_panel_urls(lan, port, query):
    print(f"Harvey OS: http://127.0.0.1:{port}/{query}", flush=True)
    if lan:
        print(f"Для телефона: http://{lan_address()}:{port}/{query}", flush=True)
    print("Остановка: Ctrl+C", flush=True)


def serve(server):
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main():
    parser = argparse.ArgumentParser(description="Локальная панель Harvey OS")
    parser.add_argument("--lan", action="store_true", help="Разрешить доступ из локальной сети по токену")
    parser.add_argument("--open", action="store_true", help="Открыть панель в браузере после запуска")
    args = parser.parse_args()
    host, token, allowed_hosts = server_settings(args.lan)
    server = create_server(host, auth_token=token, allowed_hosts=allowed_hosts)
    query = panel_query(token)
    local_url = f"http://127.0.0.1:{server.server_address[1]}/{query}"
    print_panel_urls(args.lan, server.server_address[1], query)
    if args.open:
        open_panel(local_url)
    serve(server)


if __name__ == "__main__":
    main()
