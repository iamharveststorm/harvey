# Харви — «спинной мозг» на RP2350: опрос датчиков, рефлексы, цели суставов на три шины, телеметрия для Pi.
# Устройства передаются снаружи (main.py собирает настоящие, тесты — имитацию), любого может не быть (None):
# робот работает с тем, что есть, а в телеметрии видно, чего не хватает.

import link
import pins
import reflex
from compat import ticks_diff, ticks_ms
from imu_events import TIP_DEG, ImuEvents, magnitude

GOAL_POS = (42, 2)                                       # регистр цели STS (код/прошивка/pico/sts_bus.py)
PRESENT_POS = (56, 2)                                    # текущая позиция STS (там же, STATE: 56–57 — позиция)
UPRIGHT_DEG, UPRIGHT_MS = 20.0, 1500                     # после падения: снова можно, когда наклон меньше 20° дольше 1,5 с
TIP_HOLD_MS, STEADY_G = 300, (0.7, 1.3)                  # опрокинулся — наклон > 35° дольше 0,3 с при ускорении около 1 g:
                                                         # событие `tip` считается по одному замеру и на рывках шага ложно
LINK_TIMEOUT_MS = 3000                                   # голова молчит дольше 3 с при включённых приводах — отпустить их
CHARGE_A = -0.05                                         # ток через шунт ниже −50 мА — идёт заряд (знак проверить на стенде)


class Spine:
    def __init__(self, port, buses, edge=None, imu=None, ina=None, beacon=None, cfg=None, clock=ticks_ms):
        self.port, self.buses = port, buses               # buses: {"A": Bus, "B": Bus, "C": Bus}
        self.edge, self.imu, self.ina, self.beacon = edge, imu, ina, beacon
        self.cfg = cfg or {}
        self.clock = clock
        self.reader = link.LineReader()
        self.events = ImuEvents()
        self.far = [False] * 6
        self.dist = [0] * 6
        self.acc, self.gyr, self.tilt = (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (0.0, 0.0)
        self.bat, self.bat_mean = (0.0, 0.0), reflex.BatteryMean(pins.BAT_SAMPLES)
        self.bat_level, self.docked, self.relaxed, self.was_blocked, self.was_lifted = "unknown", False, False, False, False
        self.t_cmd, self.link_lost = clock(), False       # когда голова последний раз прислала `j`
        self.halted, self.t_upright, self.tip_ms = False, None, 0          # упал или опрокинулся: приводы отпущены, команды `j` не идут
        self.ir, self.beacon_dir, self.axis = ((0, 0), (0, 0), (0, 0)), "none", "none"
        now = clock()
        self.t_imu = self.t_slow = self.t_tel = now

    # ---------- связь ----------
    def send(self, msg):
        self.port.write(link.encode(msg))

    def event(self, name, info=None):
        self.send({"t": "ev", "ev": name, "info": info})

    # ---------- датчики ----------
    def _read_edge(self):
        if self.edge is None:
            return
        self.dist = [d for d, _ in self.edge.read()]
        self.far = self.edge.flags()
        lifted = reflex.lifted(self.far)
        if lifted and not self.was_lifted:
            self.event("lifted")
            self.relax_all()
        self.was_lifted = lifted

    def _read_imu(self, now):
        if self.imu is None:
            return []
        acc, gyr = self.imu.read()
        dt = ticks_diff(now, self.t_imu)
        new, self.tilt = self.events.update(acc, gyr, dt)
        self.acc, self.gyr, self.t_imu = acc, gyr, now
        for name in new:
            self.event(name)
        lean = max(abs(self.tilt[0]), abs(self.tilt[1]))
        steady = STEADY_G[0] < magnitude(acc) < STEADY_G[1]  # наклону по акселерометру можно верить только в покое
        self.tip_ms = self.tip_ms + dt if steady and lean > TIP_DEG else 0
        if "fall" in new or self.tip_ms >= TIP_HOLD_MS:   # следующая же команда `j` иначе снова включила бы приводы
            if not self.halted:
                self.relax_all()
            self.halted, self.t_upright = True, None
        elif self.halted:
            upright = steady and lean < UPRIGHT_DEG and "fall" not in self.events.active
            if not upright:
                self.t_upright = None
            elif self.t_upright is None:
                self.t_upright = now
            elif ticks_diff(now, self.t_upright) >= UPRIGHT_MS:
                self.halted = False
        return new

    def _read_slow(self):
        """10 раз в секунду: батарея и маяк."""
        if self.ina is not None:
            self.bat = (self.ina.volts(), self.ina.amps())
            volts = self.bat_mean.add(self.bat[0])
            docked = self.bat[1] < CHARGE_A
            hold = pins.BAT_RECOVER_V if self.bat_level == "critical" and not docked else 0.0
            level = reflex.battery_level(volts, self.cfg.get("bat_low", pins.BAT_LOW_V), self.cfg.get("bat_critical", pins.BAT_CRITICAL_V), hold)
            if level != self.bat_level and level in ("low", "critical"):
                self.event("bat_" + level, round(volts, 2))
            self.bat_level = level
            if docked and not self.docked:
                self.event("docked", round(self.bat[1], 2))
            self.docked = docked
        if self.beacon is not None:
            from beacon import axis_side, bearing
            self.ir = self.beacon.take()
            self.beacon_dir = bearing(max(self.ir[0]), max(self.ir[2]))     # по самому заметному светодиоду
            self.axis = axis_side(*self.ir[1])

    # ---------- приводы ----------
    def relax_all(self):
        for bus in self.buses.values():
            try:
                bus.release_all()
            except Exception as e:                       # обрыв одной шины не должен останавливать остальные
                self.send({"t": "err", "msg": "relax: %s" % e})
        self.relaxed = True

    def _forward(self, q):
        per_bus = {}
        for sid, pos in q.items():
            name = reflex.bus_of(int(sid))
            if name in self.buses:
                per_bus.setdefault(name, {})[int(sid)] = max(0, min(4095, int(pos)))
        for name, values in per_bus.items():
            self.buses[name].sync_write(GOAL_POS, values)
        self.relaxed = False

    def _joints(self, msg, imu_new):
        self.t_cmd, self.link_lost = self.clock(), False
        if self.halted:
            return "relax"
        v = tuple(msg.get("v", (0.0, 0.0, 0.0)))
        action = reflex.decide(v, self.far, imu_new, self.bat_level)
        stationary = all(abs(x) <= reflex.DEADBAND for x in v)
        if action == "go" or (action == "sit" and stationary):
            self._forward(msg.get("q", {}))
            self.was_blocked = False
        elif action == "stop" and not self.was_blocked:
            self.event("edge", [n for n, f in zip(self.cfg.get("edge_names", ()), self.far) if f])
            self.was_blocked = True
        return action

    def handle(self, msg, imu_new=()):
        t = msg.get("t")
        if t == "j":
            return self._joints(msg, imu_new)
        if t == "relax":
            self.relax_all()
        elif t == "cal" and self.edge is not None:
            self.send({"t": "cal", "base": self.edge.calibrate()})
        elif t == "pos?":
            self.send(self.positions(msg.get("ids", ())))
        elif t == "hello":
            self.send({"t": "hello", "v": link.VERSION, "missing": self.missing()})
        return t

    def positions(self, ids):
        """Где сейчас приводы (для калибровки нулей): {"t": "pos", "q": {id: позиция}, "missing": [молчащие]}."""
        q, missing = {}, []
        for sid in ids:
            bus = self.buses.get(reflex.bus_of(int(sid)))
            try:
                data = bus.read(int(sid), PRESENT_POS)
                q[str(sid)] = data[0] | (data[1] << 8)
            except Exception:                            # нет шины, привод молчит или битый ответ
                missing.append(sid)
        return {"t": "pos", "q": q, "missing": missing}

    def missing(self):
        out = [name for name, dev in (("edge", self.edge), ("imu", self.imu), ("ina", self.ina), ("beacon", self.beacon))
               if dev is None]
        if self.edge is not None:
            out += ["edge_" + n for n in self.edge.missing]
        return out

    # ---------- один проход цикла ----------
    def step(self):
        now = self.clock()
        self._read_edge()
        imu_new = self._read_imu(now)
        if ticks_diff(now, self.t_slow) >= 100:
            self._read_slow()
            self.t_slow = now
        for msg in self.reader.feed(self.port.read()):
            self.handle(msg, imu_new)
        if not self.relaxed and not self.link_lost and ticks_diff(now, self.t_cmd) >= LINK_TIMEOUT_MS:
            self.relax_all()                             # Pi завис или кабель выпал: не держим позу, пока не сядет батарея
            self.link_lost = True
            self.event("link_lost")
        if ticks_diff(now, self.t_tel) >= self.cfg.get("telemetry_ms", 50):
            self.send(self.telemetry(now))
            self.t_tel = now

    def telemetry(self, now):
        return {"t": "tel", "ms": now, "edge": self.dist, "far": [int(f) for f in self.far],
                "tilt": [round(a, 1) for a in self.tilt], "acc": [round(a, 3) for a in self.acc],
                "gyr": [round(g, 1) for g in self.gyr],
                "bat": [round(self.bat[0], 2), round(self.bat[1], 3)], "ir": [list(c) for c in self.ir], "beacon": self.beacon_dir,
                "axis": self.axis,
                "relaxed": int(self.relaxed), "halted": int(self.halted)}
