"""Харви: фотоинструкция «Первый привод STS3032» — Pico 2 H + Waveshare Bus Servo Adapter (A).

Карта разъёмов (источники: фото железа пользователя 04.12.2026, документы/Waveshare
Bus Servo Adapter (A) — подключение.md, код/стенд привода/README.md):
- Waveshare (фото 2560x1440): белые разъёмы SERVO с шелкографией «D V G»; пады
  «TX RX GND» (не распаяны); перемычки A (UART–SERVO) / B (USB–SERVO); DC 9~12.6V;
  зелёный клеммник DC+/DC-; USB-C; PWR.
- Pico 2 H (фото 1440x2560, тыльная сторона, USB вверху): гребёнка с шелкографией
  GP0, GP1, GND — первые три пина от края USB (пин 1 = GP0).
- STS3032 (фото 1440x2560): привод с кабелем, плата-переходник из комплекта,
  белый 3-контактный разъём кабеля.
Сигнал: GP0(TX) -> TX, GP1(RX) -> RX, GND -> GND (RX-RX / TX-TX по Waveshare Wiki).
Питание привода НЕ подаём: адаптер 9-12,6 В, приводу 6 В (защита > 7,4 В).
"""
from pathlib import Path
import textwrap

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / "документы"
PDF_PATH = OUT / "Первый привод — Pico 2 H + Waveshare + STS3032 — v3.pdf"
PREVIEW_PATH = OUT / "Первый привод — превью v3.png"
IMAGES = ROOT / "документы" / "images" / "bench"
PICO_PHOTO = IMAGES / "pico2h_back.jpg"
WAVE_PHOTO = IMAGES / "waveshare_board.jpg"
SERVO_PHOTO = IMAGES / "sts3032_kit.jpg"
OFFICIAL_JUMPER = ROOT / "документы" / "images" / "waveshare" / "uart-jumper-a.jpg"

for name in ("segoeui.ttf", "segoeuib.ttf", "segoeuisb.ttf", "segoeuii.ttf"):
    path = Path("C:/Windows/Fonts") / name
    if path.exists():
        font_manager.fontManager.addfont(str(path))
matplotlib.rcParams["font.family"] = "Segoe UI"
matplotlib.rcParams["pdf.fonttype"] = 42

INK = "#0F172A"
MUTED = "#64748B"
FAINT = "#94A3B8"
LINE = "#E2E8F0"
PANEL = "#F8FAFC"
ACCENT = "#4F46E5"
TXBLUE = "#2563EB"
RXGREEN = "#059669"
GNDSLATE = "#475569"
RED = "#DC2626"
REDBG = "#FEF2F2"
AMBER = "#B45309"
AMBERBG = "#FFFBEB"
GREENBG = "#ECFDF5"
WHITE = "#FFFFFF"

TOTAL_PAGES = 7


def wrap(ax, x, y, text, width=45, size=10.5, color=INK, weight="normal", **kw):
    return ax.text(x, y, textwrap.fill(text, width), fontsize=size, color=color,
                   weight=weight, va="top", linespacing=1.4, **kw)


def card(ax, x, y, w, h, face=WHITE, edge=LINE, lw=1.1):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                           facecolor=face, edgecolor=edge, linewidth=lw, mutation_aspect=0.5)
    ax.add_patch(patch)
    return patch


def new_page(number, kicker, title, subtitle):
    fig = plt.figure(figsize=(11.69, 8.27), facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 97.6), 100, 2.4, facecolor=INK, edgecolor="none"))
    ax.text(4, 98.8, "ХАРВИ · СТЕНД ПРИВОДА", fontsize=8, weight="bold", color=WHITE, va="center")
    ax.text(96, 98.8, kicker, fontsize=8, color="#C7D2FE", va="center", ha="right")
    ax.text(96, 93.4, f"{number} / {TOTAL_PAGES}", fontsize=9, color=FAINT, ha="right", va="top")
    ax.text(4, 93.4, title, fontsize=23, weight="bold", color=INK, va="top")
    ax.text(4, 86.8, subtitle, fontsize=10.5, color=MUTED, va="top")
    ax.plot([4, 96], [83.4, 83.4], color=LINE, linewidth=1)
    ax.text(4, 2.6, "Фото — реальное железо стенда · Источники: Waveshare Wiki, даташит STS3032-C036, Pico 2",
            fontsize=7, color=FAINT)
    return fig, ax


def photo(fig, path, crop, rect):
    """crop — (x, y, w, h) в пикселях исходника; rect — (x, y, w, h) в долях фигуры."""
    image = Image.open(path).crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
    ax = fig.add_axes(rect)
    ax.imshow(image)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color(LINE)
        spine.set_linewidth(1.2)
    ax.crop = crop
    return ax


def mark(pax, px, py, number, color=ACCENT, size=120, dx=0.0, dy=0.0):
    """Номерная выноска в точке (px, py) исходного фото; dx/dy — сдвиг кружка в долях оси."""
    crop = pax.crop
    fx = (px - crop[0]) / crop[2] + dx
    fy = 1 - (py - crop[1]) / crop[3] + dy
    if dx or dy:
        pax.plot([(px - crop[0]) / crop[2], fx], [1 - (py - crop[1]) / crop[3], fy],
                 transform=pax.transAxes, color=color, linewidth=1.4, zorder=9)
    pax.scatter([fx], [fy], s=size, c=color, edgecolors=WHITE, linewidths=1.4,
                transform=pax.transAxes, zorder=10)
    pax.text(fx, fy, str(number), transform=pax.transAxes, fontsize=8.5, weight="bold",
             color=WHITE, ha="center", va="center", zorder=11)


def legend_row(ax, x, y, number, color, title, text, width=44):
    ax.scatter([x + 1.2], [y - 1.1], s=105, c=color, edgecolors=WHITE, linewidths=1.2, zorder=10)
    ax.text(x + 1.2, y - 1.1, str(number), fontsize=8, weight="bold", color=WHITE,
            ha="center", va="center", zorder=11)
    ax.text(x + 3.4, y, title, fontsize=10, weight="bold", color=INK, va="top")
    wrap(ax, x + 3.4, y - 3.0, text, width, 9, MUTED)


def table(ax, x, y, rows, widths, headers, row_h=6.4, size=9):
    cx = x
    for header, w in zip(headers, widths):
        ax.add_patch(Rectangle((cx, y), w, 4.6, facecolor=INK, edgecolor=WHITE, linewidth=0.6))
        ax.text(cx + 1.1, y + 2.3, header, fontsize=8.5, weight="bold", color=WHITE, va="center")
        cx += w
    for r, row in enumerate(rows):
        ry = y - (r + 1) * row_h
        cx = x
        for cell, w in zip(row, widths):
            ax.add_patch(Rectangle((cx, ry), w, row_h, facecolor=WHITE if r % 2 == 0 else PANEL,
                                   edgecolor=LINE, linewidth=0.6))
            weight = "bold" if cx == x and str(cell)[:1].isdigit() else "normal"
            ax.text(cx + 1.1, ry + row_h / 2, str(cell), fontsize=size, color=INK, va="center", weight=weight)
            cx += w


def cover():
    fig, ax = new_page(1, "ФОТОИНСТРУКЦИЯ", "Первый привод STS3032",
                       "Pico 2 H + Waveshare Bus Servo Adapter (A) · сигнальная часть, без питания привода")
    card(ax, 4, 55, 44, 25, face=PANEL)
    wrap(ax, 7, 76, "Собираем только сигнал: три провода от Pico к плате адаптера. "
                    "Перемычки — в положение A (UART–SERVO).", 44, 11.5, INK, weight="bold")
    wrap(ax, 7, 66.5, "Соединения по официальной Waveshare Wiki: TX–TX, RX–RX, общий GND. "
                      "Привод остаётся обесточенным и не двигается.", 46, 10, MUTED)
    card(ax, 4, 26, 44, 24, face=REDBG, edge=RED)
    ax.text(7, 45.5, "Питание привода не подаём", fontsize=13.5, weight="bold", color=RED)
    wrap(ax, 7, 41, "На плате напечатано DC 9–12,6 В, а приводу STS3032 нужно 6 В "
                    "(защита выше 7,4 В по даташиту). Пока совместимость платы с 6 В "
                    "не подтверждена, блок питания не подключаем вообще.", 50, 10, RED)
    wrap(ax, 7, 30.5, "Для питания первого стенда заказан FE-URT-1 (вход 4,8–25 В) — отдельный шаг.",
         46, 9.5, MUTED)
    wave = photo(fig, WAVE_PHOTO, (1200, 420, 800, 700), (0.52, 0.42, 0.44, 0.42))
    ax.text(74, 40.5, "Waveshare Bus Servo Adapter (A) — ваша плата", fontsize=9, color=MUTED, ha="center")
    pico = photo(fig, PICO_PHOTO, (300, 720, 760, 1040), (0.52, 0.06, 0.17, 0.30))
    ax.text(60.5, 4.8, "Pico 2 H", fontsize=9, color=MUTED, ha="center")
    servo = photo(fig, SERVO_PHOTO, (780, 460, 620, 780), (0.74, 0.06, 0.20, 0.30))
    ax.text(84, 4.8, "STS3032 с кабелем", fontsize=9, color=MUTED, ha="center")
    card(ax, 4, 6, 44, 16)
    ax.text(7, 18.5, "Понадобится", fontsize=10.5, weight="bold", color=INK)
    wrap(ax, 7, 15, "3 провода Dupont «мама–мама» · штыревая планка 3-pin 2,54 мм "
                    "(запаять в пады TX RX GND) · паяльник · переходник из коробки привода", 46, 9.5, MUTED)
    return fig


def board_page():
    fig, ax = new_page(2, "ШАГ 0 · ЗНАКОМИМСЯ С ПЛАТОЙ", "Плата Waveshare: что где находится",
                       "Найди все шесть мест на своей плате до того, как брать провода. Питание везде выключено.")
    wave = photo(fig, WAVE_PHOTO, (1200, 420, 800, 700), (0.05, 0.16, 0.55, 0.62))
    mark(wave, 1400, 600, 1, ACCENT)
    mark(wave, 1738, 515, 2, TXBLUE)
    mark(wave, 1805, 730, 3, AMBER)
    mark(wave, 1455, 920, 4, RED)
    mark(wave, 1630, 980, 5, RXGREEN)
    mark(wave, 1780, 950, 6, GNDSLATE)
    x = 63
    legend_row(ax, x, 76, 1, ACCENT, "Белые разъёмы SERVO, «D V G»",
               "Сюда встанет кабель привода через переходник. Data, питание, земля.", 32)
    legend_row(ax, x, 64.5, 2, TXBLUE, "Пады TX · RX · GND (UART)",
               "Отверстия без штырей — сначала запаяй планку 3-pin. Сюда пойдут 3 провода от Pico.", 32)
    legend_row(ax, x, 53, 3, AMBER, "Перемычки A / B",
               "Режим платы. Нам нужно A: UART–SERVO. Подробно — следующая страница.", 32)
    legend_row(ax, x, 41.5, 4, RED, "Питание DC 9–12,6 В — не трогаем",
               "Ни блок питания, ни клеммник DC+/DC- не подключаем: приводу нужно 6 В.", 32)
    legend_row(ax, x, 30, 5, RXGREEN, "Клеммник DC+ / DC−",
               "Второй вход питания. В этом запуске не используется.", 32)
    legend_row(ax, x, 21.5, 6, GNDSLATE, "USB-C и PWR",
               "Нужен только в режиме B. У нас режим A — порт пустой.", 32)
    card(ax, 63, 4.5, 33, 8.5, face=AMBERBG, edge=AMBER)
    wrap(ax, 65.5, 10.6, "Пады TX RX GND на фото не распаяны — без планки провода держаться не будут.",
         30, 9, AMBER, weight="bold")
    return fig


def jumpers_page():
    fig, ax = new_page(3, "ШАГ 1 · РЕЖИМ ПЛАТЫ", "Перемычки — обе в положение A",
                       "A — это UART–SERVO: команды пойдут от Pico. B (USB–SERVO) нам не нужен.")
    wave = photo(fig, WAVE_PHOTO, (1600, 560, 340, 320), (0.05, 0.30, 0.40, 0.50))
    mark(wave, 1800, 730, 1, AMBER)
    mark(wave, 1722, 725, 2, GNDSLATE)
    mark(wave, 1735, 648, 3, ACCENT)
    official = photo(fig, OFFICIAL_JUMPER, (150, 60, 190, 180), (0.50, 0.42, 0.28, 0.38))
    ax.text(65, 40, "Официальное фото Waveshare: перемычки в A — сравни со своими", fontsize=9,
            color=MUTED, ha="center")
    x = 5
    legend_row(ax, x, 26, 1, AMBER, "Обе жёлтые перемычки — в положении A",
               "Как на официальном фото справа: колпачки стоят у строки «A UART–SERVO». "
               "Так команда идёт: Pico → UART → привод.", 42)
    legend_row(ax, x, 12.5, 2, GNDSLATE, "Буквы A и B на плате",
               "A — ближе к табличке, B — дальше. В режиме B Pico не увидит привод.", 42)
    legend_row(ax, 48, 26, 3, ACCENT, "Табличка-подсказка на плате",
               "«A UART–SERVO / B USB–SERVO» напечатана прямо над перемычками — сверься с ней "
               "перед включением.", 42)
    card(ax, 48, 6.5, 48, 9, face=PANEL)
    wrap(ax, 50.5, 13, "Проверка пальцем: каждая перемычка сидит плотно и обе стоят одинаково, "
                       "как на официальном фото.", 44, 9.5, MUTED)
    return fig


def pico_page():
    fig, ax = new_page(4, "ШАГ 2 · НАХОДИМ ПИНЫ PICO", "Pico 2 H: пины GP0, GP1, GND",
                       "Плата тыльной стороной к тебе, USB вверху. Считай пины гребёнки от края USB.")
    pico = photo(fig, PICO_PHOTO, (560, 740, 440, 510), (0.05, 0.14, 0.42, 0.64))
    mark(pico, 668, 874, 1, TXBLUE)
    mark(pico, 672, 907, 2, RXGREEN)
    mark(pico, 676, 941, 3, GNDSLATE)
    pico.annotate("", xy=(0.90, 0.97), xytext=(0.90, 0.82), xycoords="axes fraction",
                  arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.6))
    pico.text(0.84, 0.92, "к USB", transform=pico.transAxes, fontsize=9, color=MUTED,
              ha="right", va="center")
    x = 52
    legend_row(ax, x, 76, 1, TXBLUE, "Пин 1 от USB — GP0 (передатчик TX)",
               "Первый пин гребёнки. Шелкография «GP0» напечатана рядом — сверь на своей плате.", 40)
    legend_row(ax, x, 64.5, 2, RXGREEN, "Пин 2 — GP1 (приёмник RX)",
               "Следующий пин вниз, шелкография «GP1».", 40)
    legend_row(ax, x, 55, 3, GNDSLATE, "Пин 3 — GND (общая земля)",
               "Шелкография «GND». Без этого провода привод не ответит.", 40)
    card(ax, x, 33.5, 44, 14.5, face=PANEL)
    ax.text(x + 2.5, 44.5, "Почему TX–TX, а не накрест", fontsize=10.5, weight="bold", color=INK)
    wrap(ax, x + 2.5, 41, "Официальная инструкция Waveshare для этой платы требует RX–RX и TX–TX. "
                          "Не применяй привычное правило «TX в RX» — здесь оно не работает.", 40, 9.5, MUTED)
    card(ax, x, 19, 44, 12, face=GREENBG, edge=RXGREEN)
    ax.text(x + 2.5, 27.5, "У тебя Pico 2 H — гребёнки уже запаяны", fontsize=10, weight="bold", color=INK)
    wrap(ax, x + 2.5, 24.5, "Буква H означает пины с штырями: провода «мама–мама» надеваются прямо на них.",
         40, 9.5, MUTED)
    wrap(ax, x, 14, "USB-кабель на время сборки отключи от компьютера.", 44, 9.5, RED, weight="bold")
    return fig


def wires_page():
    fig, ax = new_page(5, "ШАГ 3 · ТРИ ПРОВОДА", "Соединяем Pico и Waveshare",
                       "Провода Dupont «мама–мама». Цвета на схеме — цвета линий, не обязательно цвета твоих проводов.")
    pico = photo(fig, PICO_PHOTO, (600, 780, 380, 300), (0.05, 0.50, 0.24, 0.28))
    mark(pico, 668, 874, 1, TXBLUE, size=95)
    mark(pico, 672, 907, 2, RXGREEN, size=95)
    mark(pico, 676, 941, 3, GNDSLATE, size=95)
    ax.text(17, 47.5, "Pico 2 H · GP0 / GP1 / GND", fontsize=9, color=MUTED, ha="center")
    wave = photo(fig, WAVE_PHOTO, (1580, 470, 400, 260), (0.71, 0.50, 0.25, 0.28))
    mark(wave, 1703, 526, 1, TXBLUE, size=95)
    mark(wave, 1738, 515, 2, RXGREEN, size=95)
    mark(wave, 1768, 504, 3, GNDSLATE, size=95)
    ax.text(83.5, 47.5, "Waveshare · пады TX / RX / GND", fontsize=9, color=MUTED, ha="center")
    for y, color, label in ((72, TXBLUE, "провод 1 · TX–TX"), (64, RXGREEN, "провод 2 · RX–RX"),
                            (56, GNDSLATE, "провод 3 · GND–GND")):
        ax.annotate("", xy=(0.70, y / 100), xytext=(0.30, y / 100), xycoords="figure fraction",
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=3))
        ax.text(50, y + 1.6, label, fontsize=10, weight="bold", color=color, ha="center")
    rows = [
        ("1", "GP0 (пин 1 от USB)", "TX", "передатчик Pico → вход платы"),
        ("2", "GP1 (пин 2)", "RX", "приёмник Pico ← ответы привода"),
        ("3", "GND (пин 3)", "GND", "общая земля — обязательна"),
    ]
    table(ax, 4, 34, rows, (7, 26, 12, 40), ("№", "Откуда (Pico)", "Куда (Waveshare)", "Зачем"), size=9.5)
    card(ax, 4, 3.5, 60, 9, face=PANEL)
    wrap(ax, 6.5, 10, "USB-C платы Waveshare остаётся пустым. Питание не подключено. "
                      "После сборки сфотографируй результат — сверим перед первым запуском.", 56, 9.5, MUTED)
    card(ax, 67, 3.5, 29, 9, face=REDBG, edge=RED)
    wrap(ax, 69.5, 10, "Если TX/RX перепутаны, привод не ответит. Питание не подключай.", 26, 9, RED)
    return fig


def servo_page():
    fig, ax = new_page(6, "ШАГ 4 · ПРИВОД", "Подключаем STS3032 — без питания",
                       "Привод встаёт в белый разъём SERVO через плату-переходник из его коробки.")
    kit = photo(fig, SERVO_PHOTO, (100, 400, 1300, 1250), (0.05, 0.30, 0.42, 0.50))
    mark(kit, 1080, 850, 1, ACCENT)
    mark(kit, 270, 1450, 2, TXBLUE)
    kit2 = photo(fig, SERVO_PHOTO, (480, 1720, 400, 400), (0.50, 0.30, 0.20, 0.30))
    mark(kit2, 620, 1840, 3, RXGREEN)
    mark(kit2, 660, 2010, 4, AMBER)
    ax.text(60, 27.5, "Плата-переходник из коробки привода", fontsize=9, color=MUTED, ha="center")
    x = 73
    legend_row(ax, x, 76, 1, ACCENT, "Привод STS3032",
               "Качалку не надеваем, вал должен вращаться свободно.", 22)
    legend_row(ax, x, 64, 2, TXBLUE, "Кабель привода",
               "Белый 3-контактный разъём на конце кабеля.", 22)
    legend_row(ax, x, 52, 3, RXGREEN, "Переходник: сторона привода",
               "Мелкие разъёмы 1,25 мм — сюда кабель привода (предварительно).", 22)
    legend_row(ax, x, 40, 4, AMBER, "Переходник: сторона платы",
               "Разъём 5264 — в белый SERVO («D V G») на Waveshare.", 22)
    card(ax, 5, 11, 42, 13, face=PANEL)
    ax.text(7.5, 20.5, "Как соединить", fontsize=10.5, weight="bold", color=INK)
    wrap(ax, 7.5, 17, "Привод → переходник → белый SERVO на плате. Разъёмы входят только "
                      "одной стороной — не дави, проверь ключ.", 40, 9.5, MUTED)
    card(ax, 50, 11, 46, 13, face=REDBG, edge=RED)
    ax.text(52.5, 20.5, "Питание по-прежнему не подаём", fontsize=10.5, weight="bold", color=RED)
    wrap(ax, 52.5, 17, "Блок питания и клеммник DC не подключаем. Привод подключён «всухую» — "
                       "проверяем только разъёмы.", 44, 9.5, RED)
    return fig


def final_page():
    fig, ax = new_page(7, "ФИНИШ · ПРОВЕРКА", "Проверка сборки без питания",
                       "Только визуальная сверка: привод обесточен и не ответит. Чтение и запись — отдельным этапом.")
    card(ax, 4, 46, 44, 32)
    ax.text(7, 74, "Чек-лист после сборки", fontsize=13, weight="bold", color=INK)
    checks = [
        "Обе перемычки — в A (UART–SERVO), не в B.",
        "Провод 1: GP0 (пин 1 от USB) → TX.",
        "Провод 2: GP1 → RX. Провод 3: GND → GND.",
        "Привод через переходник — в белый SERVO.",
        "USB-C Waveshare пуст, блок питания не подключён.",
        "Фото сборки сохранено.",
    ]
    for i, text in enumerate(checks):
        y = 68.5 - i * 4.2
        ax.add_patch(Rectangle((6.8, y - 0.4), 2.4, 2.4, facecolor=RXGREEN, edgecolor="none"))
        ax.plot([7.3, 7.85, 8.75], [y + 0.75, y + 0.15, y + 1.45], color=WHITE, linewidth=1.4,
                solid_capstyle="round")
        ax.text(10.5, y, text, fontsize=9.8, color=INK, va="center")
    card(ax, 52, 46, 44, 32, face=INK, edge=INK)
    ax.text(55, 74, "Первый запуск — отдельный этап", fontsize=13, weight="bold", color=WHITE)
    ax.text(55, 68.5, "PING   → отвечает ли привод (ID 1)\nMODEL → код модели\nSTATE  → позиция · напряжение · °C",
            fontsize=11.5, color="#A7F3D0", family="Consolas", va="top", linespacing=1.7)
    wrap(ax, 55, 56, "Привод обесточен: никаких команд, WRITE, смены ID, момента и движения.",
         38, 9.5, "#CBD5E1")
    ax.text(55, 49.3, "Питание привода появится только с FE-URT-1 (4,8–25 В).", fontsize=9, color="#93C5FD")
    problems = [
        ("Нет ответа на следующем этапе", "По одному пункту: перемычки A, TX–TX/RX–RX, общий GND, планка TX/RX/GND пропаяна.", PANEL, LINE, INK),
        ("Странный ответ", "На следующем этапе перепроверь, что провода не сдвинуты на пин вверх/вниз на гребёнке Pico.", AMBERBG, AMBER, AMBER),
        ("Что-то греется или пахнет", "Сразу отключи USB Pico. Ничего не включай, пришли фото — разберём.", REDBG, RED, RED),
    ]
    for i, (title, text, face, edge, tcolor) in enumerate(problems):
        x = 4 + i * 31.3
        card(ax, x, 12, 29, 26, face=face, edge=edge)
        ax.text(x + 2.5, 33, title, fontsize=10.5, weight="bold", color=tcolor)
        wrap(ax, x + 2.5, 28.5, text, 27, 9.2, MUTED if i == 0 else tcolor)
    return fig


def make_preview(figs):
    renders = []
    for fig in figs:
        fig.canvas.draw()
        buf = fig.canvas.buffer_rgba()
        image = Image.frombuffer("RGBA", fig.canvas.get_width_height(), buf).convert("RGB")
        renders.append(image)
    thumb_w = 900
    thumb_h = round(renders[0].height * thumb_w / renders[0].width)
    margin = 30
    cols = 2
    rows = (len(renders) + cols - 1) // cols
    canvas = Image.new("RGB", (thumb_w * cols + margin * (cols + 1),
                               thumb_h * rows + margin * (rows + 1)), "#E2E8F0")
    for i, image in enumerate(renders):
        image.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = margin + (i % cols) * (thumb_w + margin)
        y = margin + (i // cols) * (thumb_h + margin)
        canvas.paste(image, (x, y))
    canvas.save(PREVIEW_PATH)


def main():
    OUT.mkdir(exist_ok=True)
    pages = [cover(), board_page(), jumpers_page(), pico_page(), wires_page(), servo_page(), final_page()]
    with PdfPages(PDF_PATH, metadata={"Title": "Харви — первый привод STS3032 (v3)",
                                      "Author": "Проект Харви",
                                      "Subject": "Pico 2 H + Waveshare Bus Servo Adapter (A)"}) as pdf:
        for fig in pages:
            pdf.savefig(fig, facecolor=fig.get_facecolor())
    make_preview(pages)
    for fig in pages:
        plt.close(fig)
    print(PDF_PATH)
    print(PREVIEW_PATH)


if __name__ == "__main__":
    main()
