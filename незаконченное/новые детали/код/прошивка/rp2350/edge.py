# Харви — 8 датчиков края VL53L4CD на одной шине I2C.
# У всех датчиков при включении один адрес (0x29), поэтому их будят по одному выводом XSHUT и каждому дают свой
# (VL53L4CD — даташит, разд. 2 «XSHUT», рис. 6: загрузка ≤ 1,2 мс после подъёма XSHUT).
# Один датчик может быть без XSHUT (None): пока остальные выключены, он один на 0x29 — его переадресуем первым.
# После перезапуска программы без снятия питания он уже на новом адресе — тогда ищем его там.
# Край: стол «пропал» — датчик не видит цель или видит её заметно дальше, чем стол при калибровке.

from compat import sleep_ms
from vl53l4cd import SIGNAL_TOO_WEAK, VALID, VL53L4CD

FAR_STATUS = (SIGNAL_TOO_WEAK, 255)             # цели нет или замер не удался — считаем, что под датчиком пусто


def is_edge(dist_mm, status, base_mm, margin_mm):
    """Край под одним датчиком: цели нет или она дальше стола больше чем на margin_mm. До калибровки края нет."""
    if base_mm is None:
        return False
    if status in FAR_STATUS:
        return True
    return status == VALID and dist_mm > base_mm + margin_mm


def baseline(samples, nominal=None, tol=15):
    """Опорное расстояние до стола: медиана верных замеров (или None, если верных нет). С расчётным nominal берутся
    только замеры в ±tol мм от него, а если таких нет — сам nominal: робот, включённый носом к предмету, не примет
    предмет за стол (иначе потом обычный стол покажется ему краем)."""
    good = sorted(d for d, st in samples if st == VALID and (nominal is None or abs(d - nominal) <= tol))
    if not good:
        return nominal
    return good[len(good) // 2]


class EdgeArray:
    def __init__(self, i2c, xshut_pins, names, addr0=0x30, budget_ms=20, margin_mm=25, make=VL53L4CD, nominal=None):
        self.names, self.margin = names, margin_mm
        self.nominal = nominal or [None] * len(names)
        if sum(p is None for p in xshut_pins) > 1:
            raise ValueError("без XSHUT может быть только один датчик")
        for pin in xshut_pins:
            if pin is not None:
                pin.value(0)
        sleep_ms(2)
        self.sensors = [None] * len(names)
        for i in sorted(range(len(names)), key=lambda k: xshut_pins[k] is not None):      # датчик без XSHUT — первым
            pin = xshut_pins[i]
            if pin is not None:
                pin.value(1)
                sleep_ms(2)                               # загрузка ≤ 1,2 мс
            try:
                self.sensors[i] = self._wake(i2c, make, addr0 + i, budget_ms, pin is None)
            except OSError:
                if pin is not None:
                    pin.value(0)                          # молчащий датчик держим выключенным: он не мешает шине
        self.missing = [n for n, s in zip(names, self.sensors) if s is None]
        self.base = [None] * len(names)
        self.last = [(0, 255)] * len(names)

    @staticmethod
    def _wake(i2c, make, addr, budget_ms, always_on):
        try:
            s = make(i2c)
            s.set_address(addr)
        except OSError:
            if not always_on:
                raise
            s = make(i2c, addr)                           # уже переадресован до перезапуска программы
        s.init(budget_ms)
        s.start()
        return s

    def read(self):
        """Свежие замеры (мм, статус) всех датчиков; у кого замер ещё не готов — прежний."""
        for i, s in enumerate(self.sensors):
            if s is not None and s.ready():
                self.last[i] = s.measure()
        return self.last

    def calibrate(self, rounds=10, wait_ms=25):
        """Запомнить расстояние до стола: робот стоит на столе, все датчики над ним."""
        samples = [[] for _ in self.names]
        for _ in range(rounds):
            sleep_ms(wait_ms)
            for i, m in enumerate(self.read()):
                samples[i].append(m)
        self.base = [baseline(s, n) for s, n in zip(samples, self.nominal)]
        return self.base

    def flags(self):
        return [is_edge(d, st, b, self.margin) for (d, st), b in zip(self.last, self.base)]
