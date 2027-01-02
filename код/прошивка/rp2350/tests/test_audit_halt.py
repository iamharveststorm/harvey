"""Аудит 2027-01-01: после падения или опрокидывания приводы не должны включаться следующей же командой `j`."""
from spine import GOAL_POS
from test_spine import make, step


def test_fall_keeps_servos_relaxed_until_upright_for_a_while():
    sp, p, _, clock = make()
    p["imu"].acc = (0.0, 0.0, 0.05)                                   # свободное падение
    step(sp, clock, ms=20, n=3)
    assert p["buses"]["A"].released == 1
    p["imu"].acc = (0.0, 0.9, 0.3)                                    # упал и лежит на боку
    p["port"].push({"t": "j", "v": [0, 0, 0], "q": {"11": 2100}})
    step(sp, clock, ms=20)
    assert p["buses"]["A"].sync == []                                 # не дёргаем ногами на боку
    assert p["port"].of("tel")[-1]["halted"] == 1
    p["imu"].acc = (0.0, 0.0, 1.0)                                    # подняли и поставили ровно
    step(sp, clock, ms=20, n=10)                                      # 0,2 с — ещё рано
    p["port"].push({"t": "j", "v": [0, 0, 0], "q": {"11": 2100}})
    step(sp, clock, ms=20)
    assert p["buses"]["A"].sync == []
    step(sp, clock, ms=20, n=80)                                      # ровно стоит дольше 1,5 с
    p["port"].push({"t": "j", "v": [0, 0, 0], "q": {"11": 2100}})
    step(sp, clock, ms=20)
    assert p["buses"]["A"].sync == [(GOAL_POS, {11: 2100})]
    assert p["port"].of("tel")[-1]["halted"] == 0


def test_tip_over_relaxes_and_halts():
    sp, p, _, clock = make()
    p["imu"].acc = (0.0, 0.8, 0.6)                                    # крен 53°
    step(sp, clock, ms=20)
    assert p["port"].of("ev", "tip") and all(b.released == 0 for b in p["buses"].values())   # один замер — ещё не вывод
    step(sp, clock, ms=20, n=20)                                      # лежит на боку дольше 0,3 с
    assert all(b.released == 1 for b in p["buses"].values())
    p["port"].push({"t": "j", "v": [40, 0, 0], "q": {"11": 2100}})
    step(sp, clock, ms=20)
    assert p["buses"]["A"].sync == []


def test_hold_message_is_accepted_and_keeps_pose():
    sp, p, _, clock = make()
    p["port"].push({"t": "hold"})
    step(sp, clock)
    assert not p["port"].of("err") and p["buses"]["A"].released == 0


def test_silent_head_relaxes_servos_after_3_s():
    sp, p, _, clock = make()
    p["port"].push({"t": "j", "v": [0, 0, 0], "q": {"11": 2100}})
    step(sp, clock, ms=20)
    assert p["buses"]["A"].released == 0
    step(sp, clock, ms=20, n=100)                                     # 2 с тишины — ещё держим
    assert p["buses"]["A"].released == 0
    step(sp, clock, ms=20, n=60)                                      # больше 3 с
    assert all(b.released == 1 for b in p["buses"].values()) and p["port"].of("ev", "link_lost")
    step(sp, clock, ms=20, n=200)                                     # и не повторяем каждую секунду
    assert p["buses"]["A"].released == 1
    p["port"].push({"t": "j", "v": [0, 0, 0], "q": {"11": 2100}})     # голова вернулась
    step(sp, clock, ms=20)
    assert p["buses"]["A"].sync[-1] == (GOAL_POS, {11: 2100})


def test_jolt_that_looks_like_a_tilt_does_not_relax():
    sp, p, _, clock = make()
    for _ in range(30):                                              # рывки шага: направление ускорения скачет, величина не 1 g
        p["imu"].acc = (0.45, 0.12, 0.41)
        step(sp, clock, ms=20)
        p["imu"].acc = (0.0, 0.0, 1.0)
        step(sp, clock, ms=20, n=3)
    assert all(b.released == 0 for b in p["buses"].values())
    assert p["port"].of("tel")[-1]["halted"] == 0
