import copy
import http.client
import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path

import app


class PanelAPITest(unittest.TestCase):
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

    def request(self, method, path, payload=None, raw_body=None):
        body = raw_body
        headers = {}
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif raw_body is not None:
            headers["Content-Type"] = "application/json"
        if method == "PATCH":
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
        parsed = json.loads(response_body) if "application/json" in content_type else response_body
        status = response.status
        response_headers = {key.lower(): value for key, value in response.getheaders()}
        connection.close()
        return status, parsed, response_headers

    def state(self):
        status, body, _ = self.request("GET", "/api/state")
        self.assertEqual(status, 200)
        return body

    def complete_stage(self, stage_id):
        if stage_id == "procurement":
            for purchase_id, quantity in (("fe_urt_1", 1), ("sts3032_bench", 4)):
                status, body, _ = self.request(
                    "PATCH", f"/api/purchases/{purchase_id}",
                    {"status": "verified", "received_qty": quantity},
                )
                self.assertEqual(status, 200, body)
        status, body, _ = self.request("PATCH", f"/api/stages/{stage_id}", {"done": True})
        self.assertEqual(status, 200, body)
        return body

    def complete_models(self):
        for stage_id in ("procurement", "measurements", "models"):
            self.complete_stage(stage_id)

    def advance_print(self, print_id, statuses):
        body = None
        for status_value in statuses:
            status, body, _ = self.request("PATCH", f"/api/prints/{print_id}", {"status": status_value})
            self.assertEqual(status, 200, body)
        return body

    def test_health_and_initial_state(self):
        status, body, _ = self.request("GET", "/api/health")
        self.assertEqual((status, body), (200, {"ok": True}))
        state = self.state()
        self.assertEqual(set(state), {"version", "project", "purchases", "prints", "stages"})
        self.assertEqual(state["project"], "Harvey OS — Компакт мини")
        purchases = {item["id"]: item for item in state["purchases"]}
        self.assertEqual(purchases["pico2h"]["status"], "verified")
        self.assertEqual(purchases["pico2h"]["received_qty"], 1)
        self.assertEqual(purchases["bus_adapter"]["status"], "received")
        self.assertEqual(purchases["bus_adapter"]["received_qty"], 1)
        self.assertEqual(purchases["sts3032_bench"]["required"], 4)
        self.assertEqual(purchases["sts3032_bench"]["status"], "received")
        self.assertEqual(purchases["sts3032_bench"]["received_qty"], 2)
        self.assertEqual(purchases["sts3032_full"]["required"], 26)
        self.assertEqual(purchases["pi_zero_2w"]["status"], "needed")
        self.assertIsNone(purchases["pi_zero_2w"]["received_qty"])
        self.assertEqual(len(state["prints"]), 17)
        self.assertTrue(all(item["status"] == "not_ready" for item in state["prints"]))
        self.assertEqual([stage["id"] for stage in state["stages"]], [
            "procurement", "measurements", "models", "printing", "mechanical",
            "electronics", "calibration", "behavior", "final",
        ])
        self.assertTrue(all(not stage["done"] for stage in state["stages"]))

    def test_initial_purchases_include_bus_buffers(self):
        state = self.state()
        self.assertEqual(len(state["purchases"]), 64)
        item = next(item for item in state["purchases"] if item["id"] == "bus_buffers")
        self.assertIn("74LVC1G125", item["name"])
        self.assertEqual(item["required"], 3)
        self.assertEqual(item["unit"], "комплект")
        self.assertEqual(item["price_rub"], 513)
        self.assertEqual(item["url"], "https://www.ozon.ru/product/859767979/")
        self.assertIn("74LVC1G125", item["search"])
        self.assertEqual(item["status"], "needed")
        self.assertIsNone(item["ordered_qty"])
        self.assertIsNone(item["received_qty"])

    def test_purchase_update_persists_across_fresh_get(self):
        patch = {
            "status": "in_transit",
            "ordered_qty": 4,
            "received_qty": 2,
            "notes": "Часть приводов уже получена",
        }
        status, body, _ = self.request("PATCH", "/api/purchases/sts3032_bench", patch)
        self.assertEqual(status, 200, body)
        stored = self.state()
        item = next(item for item in stored["purchases"] if item["id"] == "sts3032_bench")
        self.assertEqual(item["status"], "in_transit")
        self.assertEqual(item["ordered_qty"], 4)
        self.assertEqual(item["received_qty"], 2)
        self.assertEqual(item["notes"], "Часть приводов уже получена")
        on_disk = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.assertEqual(on_disk, stored)

    def test_invalid_status_and_unknown_field_do_not_change_state(self):
        before = self.state()
        for payload in ({"status": "delivered"}, {"unexpected": 1}):
            with self.subTest(payload=payload):
                status, _, _ = self.request("PATCH", "/api/purchases/pico2h", payload)
                self.assertEqual(status, 400)
                self.assertEqual(self.state(), before)
                self.assertEqual(json.loads(self.data_path.read_text(encoding="utf-8")), before)

    def test_verified_requires_known_sufficient_quantity(self):
        for received_qty in (None, 3):
            with self.subTest(received_qty=received_qty):
                status, _, _ = self.request(
                    "PATCH", "/api/purchases/sts3032_bench",
                    {"status": "received", "received_qty": received_qty},
                )
                self.assertEqual(status, 200)
                before = self.state()
                status, _, _ = self.request("PATCH", "/api/purchases/sts3032_bench", {"status": "verified"})
                self.assertEqual(status, 409)
                self.assertEqual(self.state(), before)

    def test_invalid_quantities_notes_and_json_return_400(self):
        before = self.state()
        cases = (
            {"ordered_qty": True},
            {"received_qty": -1},
            {"ordered_qty": 1.5},
            {"notes": "x" * 1001},
        )
        for payload in cases:
            with self.subTest(payload=str(payload)[:80]):
                status, _, _ = self.request("PATCH", "/api/purchases/pico2h", payload)
                self.assertEqual(status, 400)
                self.assertEqual(self.state(), before)
        for raw_body in (b"not json", b"[]", b"null"):
            with self.subTest(raw_body=raw_body):
                status, _, _ = self.request("PATCH", "/api/purchases/pico2h", raw_body=raw_body)
                self.assertEqual(status, 400)
                self.assertEqual(self.state(), before)

    def test_content_length_limit(self):
        before = self.state()
        status, _, _ = self.request(
            "PATCH", "/api/purchases/pico2h", raw_body=b" " * (32 * 1024 + 1),
        )
        self.assertEqual(status, 400)
        self.assertEqual(self.state(), before)

    def test_unknown_id_returns_404(self):
        for path in ("/api/purchases/missing", "/api/prints/missing", "/api/stages/missing"):
            with self.subTest(path=path):
                payload = {"done": True} if "stages" in path else {"notes": "test"}
                status, _, _ = self.request("PATCH", path, payload)
                self.assertEqual(status, 404)

    def test_print_ready_blocked_until_models_done(self):
        status, _, _ = self.request("PATCH", "/api/prints/chassis", {"status": "ready"})
        self.assertEqual(status, 409)
        self.assertEqual(self.state()["prints"][0]["status"], "not_ready")
        self.complete_stage("procurement")
        self.complete_stage("measurements")
        self.complete_stage("models")
        status, body, _ = self.request("PATCH", "/api/prints/chassis", {"status": "ready"})
        self.assertEqual(status, 200, body)
        item = next(item for item in body["prints"] if item["id"] == "chassis")
        self.assertEqual(item["status"], "ready")

    def test_print_transition_skips_return_409_and_preserve_state(self):
        before = self.state()
        status, _, _ = self.request("PATCH", "/api/prints/chassis", {"status": "printed"})
        self.assertEqual(status, 409)
        self.assertEqual(self.state(), before)

        self.complete_models()
        self.advance_print("chassis", ["ready"])
        before = self.state()
        status, body, _ = self.request("PATCH", "/api/prints/chassis", {"status": "ready"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body, before)
        status, _, _ = self.request("PATCH", "/api/prints/chassis", {"status": "verified"})
        self.assertEqual(status, 409)
        self.assertEqual(self.state(), before)

        self.advance_print("chassis", ["sent"])
        before = self.state()
        status, _, _ = self.request("PATCH", "/api/prints/chassis", {"status": "printed"})
        self.assertEqual(status, 409)
        self.assertEqual(self.state(), before)

    def test_reprint_flow_from_printed_and_verified(self):
        self.complete_models()
        self.advance_print("chassis", ["ready", "sent", "printing", "printed", "verified", "reprint", "ready"])
        chassis = next(item for item in self.state()["prints"] if item["id"] == "chassis")
        self.assertEqual(chassis["status"], "ready")
        self.advance_print("lid", ["ready", "sent", "printing", "printed", "reprint", "ready"])
        lid = next(item for item in self.state()["prints"] if item["id"] == "lid")
        self.assertEqual(lid["status"], "ready")

    def test_printing_stage_requires_verified_prints_and_full_flow_unlocks_it(self):
        self.complete_models()
        before = self.state()
        status, body, _ = self.request("PATCH", "/api/stages/printing", {"done": True})
        self.assertEqual(status, 409, body)
        self.assertIn("детал", body["error"].lower())
        self.assertIn("провер", body["error"].lower())
        self.assertEqual(self.state(), before)

        prints = before["prints"]
        self.advance_print(prints[0]["id"], ["ready", "sent", "printing", "printed", "verified"])
        status, _, _ = self.request("PATCH", "/api/stages/printing", {"done": True})
        self.assertEqual(status, 409)
        for item in prints[1:]:
            self.advance_print(item["id"], ["ready", "sent", "printing", "printed", "verified"])
        body = self.complete_stage("printing")
        self.assertTrue(next(stage for stage in body["stages"] if stage["id"] == "printing")["done"])
        self.assertTrue(all(item["status"] == "verified" for item in body["prints"]))

    def test_invalid_print_status_returns_400(self):
        before = self.state()
        status, _, _ = self.request("PATCH", "/api/prints/chassis", {"status": "unknown"})
        self.assertEqual(status, 400)
        self.assertEqual(self.state(), before)

    def test_stage_dependency_blocks_completion(self):
        before = self.state()
        status, _, _ = self.request("PATCH", "/api/stages/models", {"done": True})
        self.assertEqual(status, 409)
        self.assertEqual(self.state(), before)

    def test_reopening_stage_cascades_to_later_stages(self):
        for stage_id in ("procurement", "measurements", "models"):
            self.complete_stage(stage_id)
        status, body, _ = self.request("PATCH", "/api/stages/measurements", {"done": False})
        self.assertEqual(status, 200, body)
        stages = {stage["id"]: stage["done"] for stage in body["stages"]}
        self.assertTrue(stages["procurement"])
        self.assertFalse(stages["measurements"])
        self.assertFalse(stages["models"])
        self.assertFalse(stages["printing"])

    def test_successful_update_creates_backup_of_previous_state(self):
        before = self.state()
        status, _, _ = self.request("PATCH", "/api/purchases/pico2h", {"notes": "Проверено"})
        self.assertEqual(status, 200)
        backups = list((self.data_path.parent / ".backups").glob("data-*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text(encoding="utf-8")), before)

    def test_identical_patch_is_idempotent_and_does_not_add_backup(self):
        patch = {"status": "ordered", "ordered_qty": 1, "notes": "Повторный запрос"}
        first_status, first, _ = self.request("PATCH", "/api/purchases/microsd", patch)
        second_status, second, _ = self.request("PATCH", "/api/purchases/microsd", patch)
        self.assertEqual((first_status, second_status), (200, 200))
        self.assertEqual(first, second)
        backups = list((self.data_path.parent / ".backups").glob("data-*.json"))
        self.assertEqual(len(backups), 1)

    def test_static_index_and_traversal_protection(self):
        status, body, headers = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("Harvey OS", body.decode("utf-8"))
        self.assertIn("text/html", headers["content-type"])
        for path in ("/../data.json", "/%2e%2e/data.json", "/data.json", "/missing.txt"):
            with self.subTest(path=path):
                status, _, _ = self.request("GET", path)
                self.assertEqual(status, 404)

    def test_unique_ids_and_initial_validation(self):
        state = self.state()
        for collection in ("purchases", "prints", "stages"):
            ids = [item["id"] for item in state[collection]]
            self.assertEqual(len(ids), len(set(ids)), collection)
        app.validate_state(copy.deepcopy(state))
        stages = {stage["id"]: stage for stage in state["stages"]}
        self.assertEqual(stages["procurement"]["depends_on"], [])
        for previous, current in zip(state["stages"], state["stages"][1:]):
            self.assertEqual(current["depends_on"], [previous["id"]])
        expected_stl = "../модели/мини/stl/chassis_PLA.stl"
        self.assertEqual(state["prints"][0]["stl"], expected_stl)


if __name__ == "__main__":
    unittest.main()
