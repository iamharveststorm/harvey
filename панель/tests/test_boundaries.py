import copy
import http.client
import json
import shutil
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import app


class BoundaryTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_path = Path(self.temp_dir.name) / "data.json"
        shutil.copyfile(app.DATA_PATH, self.data_path)
        self.server = app.create_server("127.0.0.1", 0, self.data_path)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp_dir.cleanup()

    def request(self, method, path, payload=None, raw_body=None, headers=None, revision=True):
        headers = dict(headers or {})
        body = raw_body
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if method == "PATCH" and revision:
            collection, item_id = path.split("/")[2:4]
            state = json.loads(self.data_path.read_text(encoding="utf-8"))
            item = next((entry for entry in state[collection] if entry["id"] == item_id), None)
            if item is not None:
                headers["If-Match"] = str(item["revision"])
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        response_body = response.read()
        content_type = response.getheader("Content-Type", "")
        parsed = json.loads(response_body) if "application/json" in content_type and method != "HEAD" else response_body
        status = response.status
        connection.close()
        return status, parsed

    def complete_models(self):
        for purchase_id, quantity in (("fe_urt_1", 1), ("sts3032_bench", 4)):
            status, body = self.request(
                "PATCH", f"/api/purchases/{purchase_id}",
                {"status": "verified", "received_qty": quantity},
            )
            self.assertEqual(status, 200, body)
        for stage_id in ("procurement", "measurements", "models"):
            status, body = self.request("PATCH", f"/api/stages/{stage_id}", {"done": True})
            self.assertEqual(status, 200, body)

    def test_quantity_and_revision_boundaries(self):
        for value in (None, 0, 1, 100):
            with self.subTest(valid_quantity=value):
                self.assertTrue(app.valid_quantity(value))
        for value in (-1, True, 1.5, "1", [], {}):
            with self.subTest(invalid_quantity=value):
                self.assertFalse(app.valid_quantity(value))
        for value in (1, 2, 100):
            with self.subTest(valid_revision=value):
                self.assertTrue(app.valid_revision(value))
        for value in (0, -1, True, 1.5, "1", None):
            with self.subTest(invalid_revision=value):
                self.assertFalse(app.valid_revision(value))

    def test_purchase_validation_rejects_invalid_values(self):
        base = next(item for item in json.loads(self.data_path.read_text(encoding="utf-8"))["purchases"] if item["id"] == "microsd")
        cases = {
            "text": lambda item: item.update(name=""),
            "url_type": lambda item: item.update(url=None),
            "notes_type": lambda item: item.update(notes=None),
            "notes_long": lambda item: item.update(notes="x" * 1001),
            "required_type": lambda item: item.update(required=True),
            "required_negative": lambda item: item.update(required=-1),
            "bench_negative": lambda item: item.update(bench_required=-1),
            "bench_over": lambda item: item.update(bench_required=item["required"] + 1),
            "price_negative": lambda item: item.update(price_rub=-1),
            "price_type": lambda item: item.update(price_rub=True),
            "status": lambda item: item.update(status="unknown"),
            "ordered": lambda item: item.update(ordered_qty=-1),
            "received": lambda item: item.update(received_qty=1.5),
            "verified_short": lambda item: item.update(status="verified", received_qty=0),
            "fields": lambda item: item.pop("name"),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                item = copy.deepcopy(base)
                change(item)
                with self.assertRaises(ValueError):
                    app.validate_purchase(item)

    def test_state_validation_rejects_invalid_shape(self):
        original = json.loads(self.data_path.read_text(encoding="utf-8"))
        cases = {
            "root": lambda state: [],
            "keys": lambda state: state.pop("project"),
            "version": lambda state: state.update(version=1),
            "project": lambda state: state.update(project=""),
            "collection": lambda state: state.update(prints={}),
            "missing_id": lambda state: state["prints"][0].pop("id"),
            "duplicate_id": lambda state: state["prints"][1].update(id=state["prints"][0]["id"]),
            "revision": lambda state: state["stages"][0].update(revision=0),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                state = copy.deepcopy(original)
                if name == "root":
                    state = change(state)
                else:
                    change(state)
                with self.assertRaises(ValueError):
                    app.validate_state(state)

    def test_print_and_stage_validation_rejects_invalid_values(self):
        state = json.loads(self.data_path.read_text(encoding="utf-8"))
        print_item = state["prints"][0]
        print_cases = {
            "text": lambda item: item.update(name=""),
            "notes_type": lambda item: item.update(notes=None),
            "notes_long": lambda item: item.update(notes="x" * 1001),
            "qty_zero": lambda item: item.update(qty=0),
            "qty_type": lambda item: item.update(qty=True),
            "status": lambda item: item.update(status="unknown"),
            "fields": lambda item: item.pop("stl"),
        }
        for name, change in print_cases.items():
            with self.subTest(print=name):
                item = copy.deepcopy(print_item)
                change(item)
                with self.assertRaises(ValueError):
                    app.validate_print(item)
        stage = state["stages"][1]
        stage_ids = {item["id"] for item in state["stages"]}
        stage_cases = {
            "text": lambda item: item.update(title=""),
            "done": lambda item: item.update(done="yes"),
            "depends_type": lambda item: item.update(depends_on="models"),
            "depends_unknown": lambda item: item.update(depends_on=["unknown"]),
            "depends_self": lambda item: item.update(depends_on=[item["id"]]),
            "depends_duplicate": lambda item: item.update(depends_on=[item["depends_on"][0], item["depends_on"][0]]),
            "fields": lambda item: item.pop("description"),
        }
        for name, change in stage_cases.items():
            with self.subTest(stage=name):
                item = copy.deepcopy(stage)
                change(item)
                with self.assertRaises(ValueError):
                    app.validate_stage(item, stage_ids)

    def test_reopening_updates_revision_of_each_later_stage(self):
        self.complete_models()
        status, body = self.request("PATCH", "/api/prints/chassis", {"status": "ready"})
        self.assertEqual(status, 200, body)
        status, body = self.request("PATCH", "/api/stages/measurements", {"done": False})
        self.assertEqual(status, 200, body)
        revisions = {stage["id"]: stage["revision"] for stage in body["stages"]}
        self.assertEqual(revisions["procurement"], 2)
        self.assertEqual(revisions["measurements"], 3)
        self.assertEqual(revisions["models"], 3)
        status, body = self.request("PATCH", "/api/stages/models", {"done": False})
        self.assertEqual(status, 200, body)
        status, body = self.request("PATCH", "/api/prints/chassis", {"notes": "keep draft"})
        self.assertEqual(status, 200, body)
        item = next(item for item in body["prints"] if item["id"] == "chassis")
        self.assertEqual(item["status"], "ready")
        self.assertEqual(item["revision"], 3)

    def test_payload_and_revision_errors(self):
        cases = (
            b'{"notes":"a","notes":"b"}',
            b'{"notes":NaN}',
            b'{}',
            b'\xff',
        )
        for body in cases:
            with self.subTest(body=body):
                status, _ = self.request(
                    "PATCH", "/api/purchases/microsd", raw_body=body,
                    headers={"Content-Type": "application/json"},
                )
                self.assertEqual(status, 400)
        for length in ("abc", "-1"):
            with self.subTest(content_length=length):
                status, _ = self.request(
                    "PATCH", "/api/purchases/microsd", raw_body=b"{}",
                    headers={"Content-Type": "application/json", "Content-Length": length},
                )
                self.assertEqual(status, 400)
        for revision in ("abc", "0"):
            with self.subTest(revision=revision):
                status, _ = self.request(
                    "PATCH", "/api/purchases/microsd", {"notes": "x"},
                    headers={"If-Match": revision}, revision=False,
                )
                self.assertEqual(status, 400)

    def test_head_and_same_origin(self):
        status, body = self.request("HEAD", "/api/health")
        self.assertEqual(status, 404)
        self.assertEqual(body, b"")
        origin = f"http://127.0.0.1:{self.port}"
        status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "same origin"},
            headers={"Origin": origin},
        )
        self.assertEqual(status, 200)
        status, _ = self.request("HEAD", "/api/health", headers={"Host": "attacker.example"})
        self.assertEqual(status, 403)

    def test_valid_validation_boundaries(self):
        state = json.loads(self.data_path.read_text(encoding="utf-8"))
        purchase = next(item for item in state["purchases"] if item["id"] == "microsd")
        purchase.update(required=0, bench_required=0, price_rub=None, notes="x" * 1000)
        app.validate_purchase(purchase)
        purchase.update(required=1, bench_required=1, status="verified", received_qty=1)
        app.validate_purchase(purchase)
        purchase["id"] = ""
        with self.assertRaises(ValueError):
            app.validate_purchase_text(purchase)
        print_item = state["prints"][0]
        print_item.update(qty=1, notes="x" * 1000)
        app.validate_print(print_item)
        status, _ = self.request(
            "PATCH", "/api/stages/procurement", {"done": "yes"},
        )
        self.assertEqual(status, 400)
        status, _ = self.request("PATCH", "/api/purchases/microsd", {"notes": None})
        self.assertEqual(status, 400)

    def test_max_body_and_origin_boundaries(self):
        body = json.dumps({"notes": "x" * 1000}).encode("utf-8")
        body += b" " * (app.MAX_BODY - len(body))
        self.assertEqual(len(body), app.MAX_BODY)
        status, _ = self.request("PATCH", "/api/purchases/microsd", raw_body=body)
        self.assertEqual(status, 200)
        status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "bad scheme"},
            headers={"Origin": "javascript:alert(1)"},
        )
        self.assertEqual(status, 403)
        status, _ = self.request(
            "GET", "/api/state", headers={"Origin": "https://attacker.example"},
        )
        self.assertEqual(status, 200)

    def test_missing_content_length_and_read_error(self):
        request = (
            "PATCH /api/purchases/microsd HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{self.port}\r\n"
            "Content-Type: application/json\r\n"
            "If-Match: 1\r\n\r\n"
            "{}"
        ).encode("ascii")
        with socket.create_connection(("127.0.0.1", self.port), timeout=3) as connection:
            connection.sendall(request)
            response = connection.recv(4096)
        self.assertIn(b" 400 ", response.splitlines()[0])
        self.data_path.unlink()
        status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "x"},
            headers={"If-Match": "1"}, revision=False,
        )
        self.assertEqual(status, 500)

    def test_failed_backup_removes_temporary_file(self):
        store = app.StateStore(self.data_path)
        state = store.read()
        with mock.patch("app.shutil.copy2", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                store.write_unlocked(state)
        self.assertEqual(list(self.data_path.parent.glob(".data-*.tmp")), [])

    def test_windows_default_route_address_is_used(self):
        with mock.patch("app.subprocess.check_output", return_value="192.168.0.10\r\n") as command:
            self.assertEqual(app.windows_lan_address(), "192.168.0.10")
        self.assertIn("Get-NetRoute", command.call_args.args[0][-1])


if __name__ == "__main__":
    unittest.main()
