import http.client
import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path

import app


class Rework2Test(unittest.TestCase):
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

    def request(self, method, path, payload=None, revision=None, headers=None, with_revision=True):
        headers = dict(headers or {})
        body = None
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if method == "PATCH" and with_revision:
            collection, item_id = path.split("/")[2:4]
            state = json.loads(self.data_path.read_text(encoding="utf-8"))
            item = next((entry for entry in state[collection] if entry["id"] == item_id), None)
            headers["If-Match"] = str(revision if revision is not None else item.get("revision", 1))
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        response_body = response.read()
        content_type = response.getheader("Content-Type", "")
        parsed = json.loads(response_body) if "application/json" in content_type else response_body
        status = response.status
        connection.close()
        return status, parsed

    def test_initial_data_has_bench_split_and_revisions(self):
        state = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.assertEqual(state["version"], 3)
        self.assertEqual(len(state["purchases"]), 64)
        purchases = {item["id"]: item for item in state["purchases"]}
        bench = purchases["sts3032_bench"]
        self.assertEqual((bench["required"], bench["bench_required"], bench["received_qty"]), (4, 4, 2))
        self.assertEqual(purchases["sts3032_full"]["required"], 26)
        self.assertEqual(purchases["fe_urt_1"]["status"], "received")
        self.assertEqual(purchases["fe_urt_1"]["received_qty"], 1)
        self.assertEqual(purchases["bus_buffers"]["required"], 3)
        for collection in ("purchases", "prints", "stages"):
            self.assertTrue(all(app.valid_revision(item["revision"]) for item in state[collection]), collection)

    def test_actual_orders_have_distinct_link_kind(self):
        state = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.assertEqual(state["version"], 3)
        self.assertEqual(len(state["purchases"]), 64)
        purchases = {item["id"]: item for item in state["purchases"]}
        self.assertEqual(purchases["pico2h"]["link_kind"], "actual_order")
        self.assertEqual(purchases["bus_126"]["link_kind"], "purchase_option")
        self.assertEqual(purchases["bus_857"]["link_kind"], "purchase_option")
        self.assertEqual(purchases["microsd"]["link_kind"], "actual_order")
        self.assertEqual(purchases["microsd"]["status"], "ordered")
        self.assertEqual(purchases["jst_1_25_3pin_adapter"]["link_kind"], "actual_order")
        self.assertEqual(purchases["jst_1_25_3pin_set"]["link_kind"], "actual_order")
        self.assertIn("3-pin", purchases["jst_1_25_3pin_adapter"]["name"])
        self.assertEqual(purchases["solder_mat"]["link_kind"], "actual_order")
        self.assertIn(purchases["solder_mat"]["status"], {"ordered", "in_transit", "received", "verified"})
        self.assertIn("FE-URT-2", purchases["fe_urt_1"]["name"])
        self.assertIn("2-pin", purchases["dc_1_25_cables"]["notes"])

    def test_stale_purchase_update_is_rejected_without_overwrite(self):
        first_status, first = self.request("PATCH", "/api/purchases/microsd", {"notes": "from tab A"})
        self.assertEqual(first_status, 200, first)
        item = next(item for item in first["purchases"] if item["id"] == "microsd")
        self.assertEqual(item["revision"], 3)
        second_status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "stale overwrite"}, revision=2,
        )
        self.assertEqual(second_status, 409)
        stored = json.loads(self.data_path.read_text(encoding="utf-8"))
        item = next(item for item in stored["purchases"] if item["id"] == "microsd")
        self.assertEqual(item["notes"], "from tab A")
        self.assertEqual(item["revision"], 3)

    def test_purchase_skip_and_missing_revision_are_rejected(self):
        status, _ = self.request("PATCH", "/api/purchases/pi_zero_2w", {"status": "received", "received_qty": 1})
        self.assertEqual(status, 409)
        status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "no revision"}, with_revision=False,
        )
        self.assertEqual(status, 400)

    def test_procurement_requires_only_verified_bench_items(self):
        status, _ = self.request("PATCH", "/api/stages/procurement", {"done": True})
        self.assertEqual(status, 409)
        status, body = self.request(
            "PATCH", "/api/purchases/fe_urt_1", {"status": "verified", "received_qty": 1},
        )
        self.assertEqual(status, 200, body)
        status, body = self.request(
            "PATCH", "/api/purchases/sts3032_bench", {"status": "verified", "received_qty": 4},
        )
        self.assertEqual(status, 200, body)
        status, body = self.request("PATCH", "/api/stages/procurement", {"done": True})
        self.assertEqual(status, 200, body)
        self.assertTrue(next(stage for stage in body["stages"] if stage["id"] == "procurement")["done"])

    def test_reopened_models_block_further_print_production(self):
        for purchase_id, quantity in (("fe_urt_1", 1), ("sts3032_bench", 4)):
            status, body = self.request(
                "PATCH", f"/api/purchases/{purchase_id}",
                {"status": "verified", "received_qty": quantity},
            )
            self.assertEqual(status, 200, body)
        for stage_id in ("procurement", "measurements", "models"):
            status, body = self.request("PATCH", f"/api/stages/{stage_id}", {"done": True})
            self.assertEqual(status, 200, body)
        status, body = self.request("PATCH", "/api/prints/chassis", {"status": "ready"})
        self.assertEqual(status, 200, body)
        status, body = self.request("PATCH", "/api/stages/models", {"done": False})
        self.assertEqual(status, 200, body)
        status, _ = self.request("PATCH", "/api/prints/chassis", {"status": "sent"})
        self.assertEqual(status, 409)
        stored = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.assertEqual(stored["prints"][0]["status"], "ready")

    def test_lan_auth_host_and_origin_guards(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.server = app.create_server("127.0.0.1", 0, self.data_path, auth_token="test-token")
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        status, _ = self.request("GET", "/api/state")
        self.assertEqual(status, 401)
        status, _ = self.request("GET", "/api/state", headers={"Authorization": "Bearer wrong"})
        self.assertEqual(status, 401)
        status, _ = self.request("GET", "/api/state", headers={"Authorization": "Bearer test-token"})
        self.assertEqual(status, 200)
        status, _ = self.request(
            "GET", "/api/state",
            headers={"Authorization": "Bearer test-token", "Host": "attacker.example"},
        )
        self.assertEqual(status, 403)
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.server = app.create_server("127.0.0.1", 0, self.data_path)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        status, _ = self.request(
            "PATCH", "/api/purchases/microsd", {"notes": "cross origin"},
            headers={"Origin": "https://attacker.example"},
        )
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main()
