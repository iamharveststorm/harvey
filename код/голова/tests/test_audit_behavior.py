"""Аудит 2027-01-01: падение, опрокидывание и пустая батарея должны менять поведение, а не только глаза."""
import math

from harvey_head import body, gait, servos
from harvey_head.behavior import Behavior

TEL = {"far": [0] * 6, "gyr": [0, 0, 0], "bat": [7.6, 0.5]}


def test_fall_and_tip_stop_the_current_goal():
    for ev in ("fall", "tip"):
        b = Behavior()
        b.request("hand", 0.0)
        cmd = b.update(dict(TEL, halted=1), [ev], {"hand": {"bearing_deg": 0, "dist_mm": 300}}, 0.02)
        assert cmd["v"] == (0, 0, 0) and cmd["state"] == "lifted"
        cmd = b.update(dict(TEL, halted=1), [], {"hand": {"bearing_deg": 0, "dist_mm": 300}}, 5.0)
        assert cmd["state"] == "lifted"                               # пока RP2350 держит запрет — стоим


def test_critical_battery_lies_down_then_relaxes():
    b = Behavior()
    b.request("look", 0.0)
    cmd = b.update(TEL, ["bat_critical"], {}, 0.02)
    assert cmd["pose"] == "lie" and cmd["v"] == (0, 0, 0) and not cmd.get("relax")
    cmd = b.update(TEL, [], {}, 4.0)
    assert cmd["pose"] == "lie" and cmd.get("relax") is True
    b.request("look", 5.0)                                            # просьба с ПК не поднимает севшего робота
    assert b.update(TEL, [], {}, 5.1)["state"] == "flat"
    cmd = b.update(dict(TEL, bat=[8.0, -0.4]), ["docked"], {}, 6.0)   # поставили на зарядку — можно снова
    b.request("look", 7.0)
    assert b.update(TEL, [], {}, 7.1)["state"] == "look"


class Spine:
    def __init__(self):
        self.sent = []

    def send(self, msg):
        self.sent.append(msg)


def test_body_sends_relax_instead_of_joint_targets():
    class Flat:
        def update(self, tel, events, seen, now):
            return {"v": (0, 0, 0), "pose": "lie", "state": "flat", "relax": True}
    sp = Spine()
    bd = body.Body(sp, Flat(), gait.Gait(), now=0.0)
    bd.on_spine({"t": "tel"}, 0.0)
    bd.tick(0.02)
    assert [m["t"] for m in sp.sent] == ["relax"]


def test_default_gait_keeps_knee_inside_its_range():
    g = gait.Gait()
    lo, hi = servos.JOINT_RANGES_DEG["k"]
    for v in ((62, 0, 0), (0, 30, 0), (40, 0, 12)):
        g.vel = [v[0], v[1], math.radians(v[2])]
        for _ in range(200):
            for name, q in g.legs(0.006).items():
                if name.endswith("_k"):
                    assert lo - 0.05 <= math.degrees(q) <= hi + 0.05, (name, math.degrees(q), v)


def test_lone_tip_event_without_halt_does_not_interrupt():
    b = Behavior()                                                    # событие tip на рывке шага ложное: решает RP2350 (halted)
    b.request("hand", 0.0)
    cmd = b.update(TEL, ["tip"], {"hand": {"bearing_deg": 0, "dist_mm": 300}}, 0.02)
    assert cmd["state"] != "lifted"
