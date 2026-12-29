"""Харви: фотоинструкция «Стенд первого запуска STS3032» — БП + FE-URT-2 + ПК.

Источники: код/стенд привода/README.md (режим «Компакт мини»: 6,0 В, предел 3 А,
только чтение), заметки/Журнал решений.md (FE-URT-2: чип CH343, COM6, 1 Мбод,
драйвер CH343SER). Фото — реальное железо: документы/images/bench/.
Дизайн-система общая с make_servo_guide.py (импорт хелперов оттуда).
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from PIL import Image

from make_servo_guide import (ACCENT, AMBER, AMBERBG, FAINT, GREENBG, GNDSLATE, INK, LINE,
                              MUTED, PANEL, RED, REDBG, RXGREEN, TXBLUE, WHITE,
                              card, legend_row, mark, photo, table, wrap)

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / "документы"
PDF_PATH = OUT / "Стенд первого запуска — БП + FE-URT-2 + STS3032.pdf"
PREVIEW_PATH = OUT / "Стенд первого запуска — превью.png"
IMAGES = ROOT / "документы" / "images" / "bench"
FEURT = IMAGES / "feurt2_board.jpg"
FEURT_CLOSE = IMAGES / "feurt2_closeup.jpg"
PSU_PANEL = IMAGES / "lab_psu_panel.jpg"
SERVO_KIT = IMAGES / "sts3032_kit.jpg"
CHAIN_ADP = IMAGES / "chain_connected.jpg"
CHAIN_SERVO = IMAGES / "chain_servo.jpg"

TOTAL_PAGES = 7


def new_page(number, kicker, title, subtitle):
    fig = plt.figure(figsize=(11.69, 8.27), facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 97.6), 100, 2.4, facecolor=INK, edgecolor="none"))
    ax.text(4, 98.8, "ХАРВИ · СТЕНД ПЕРВОГО ЗАПУСКА", fontsize=8, weight="bold", color=WHITE, va="center")
    ax.text(96, 98.8, kicker, fontsize=8, color="#C7D2FE", va="center", ha="right")
    ax.text(96, 93.4, f"{number} / {TOTAL_PAGES}", fontsize=9, color=FAINT, ha="right", va="top")
    ax.text(4, 93.4, title, fontsize=23, weight="bold", color=INK, va="top")
    ax.text(4, 86.8, subtitle, fontsize=10.5, color=MUTED, va="top")
    ax.plot([4, 96], [83.4, 83.4], color=LINE, linewidth=1)
    ax.text(4, 2.6, "Фото стенда (БП — карточка Ozon) · Источники: README стенда привода, журнал решений (FE-URT-2 · CH343)",
            fontsize=7, color=FAINT)
    return fig, ax


def cover():
    fig, ax = new_page(1, "ФОТОИНСТРУКЦИЯ", "Стенд первого запуска STS3032",
                       "Лабораторный БП + FE-URT-2 + ПК · только чтение, без движения")
    card(ax, 4, 55, 44, 25, face=PANEL)
    wrap(ax, 7, 76, "Задача: запитать один привод от лабораторного блока через FE-URT-2 "
                    "и прочитать ответы привода с компьютера.", 44, 11.5, INK, weight="bold")
    wrap(ax, 7, 66.5, "Никакого Pico и Waveshare в этой схеме нет — только БП, адаптер, привод и USB-кабель. "
                      "Сборка с Pico остаётся следующим этапом.", 46, 10, MUTED)
    card(ax, 4, 26, 44, 24, face=REDBG, edge=RED)
    ax.text(7, 45.5, "Три правила до включения", fontsize=13.5, weight="bold", color=RED)
    ax.text(7, 41, "1. БП строго 6,0 В и предел тока 3 А (у STS3032 защита выше 7,4 В).\n"
                   "2. БП включаем последним — после сверки всех проводов.\n"
                   "3. Только чтение (PING + MODEL): никаких WRITE, смены ID и движения.",
            fontsize=10, color=RED, va="top", linespacing=1.45)
    feurt = photo(fig, FEURT, (250, 50, 1800, 1150), (0.52, 0.40, 0.44, 0.44))
    ax.text(74, 39.5, "FE-URT-2 — твоя плата", fontsize=9, color=MUTED, ha="center")
    servo = photo(fig, SERVO_KIT, (780, 460, 620, 780), (0.74, 0.06, 0.20, 0.30))
    ax.text(84, 4.8, "STS3032 с кабелем", fontsize=9, color=MUTED, ha="center")
    card(ax, 4, 6, 44, 16)
    ax.text(7, 18.5, "Понадобится", fontsize=10.5, weight="bold", color=INK)
    wrap(ax, 7, 15, "лабораторный БП 30 В 10 А · провода «банан — крокодил» · FE-URT-2 и кабель USB-C · "
                    "переходник и кабель из коробки привода · сам привод", 46, 9.5, MUTED)
    return fig


def psu_page():
    fig, ax = new_page(2, "ШАГ 1 · БЛОК ПИТАНИЯ", "RDD-3010S: щупы и ручки",
                       "Сначала БП без нагрузки: воткни в розетку, выставь 6,0 В и 3,00 А, затем выключи.")
    panel = photo(fig, PSU_PANEL, (0, 0, 1180, 720), (0.05, 0.20, 0.52, 0.62))
    mark(panel, 600, 322, 1, RED)
    mark(panel, 390, 325, 2, GNDSLATE)
    mark(panel, 492, 322, 3, AMBER)
    mark(panel, 578, 72, 4, ACCENT)
    mark(panel, 402, 68, 5, TXBLUE)
    x = 60
    legend_row(ax, x, 78, 1, RED, "Красное гнездо «+»",
               "Сюда — красный банан щупа «банан — крокодил». Крокодил пойдёт в клеммник V1 на FE-URT-2.", 34)
    legend_row(ax, x, 64, 2, GNDSLATE, "Чёрное гнездо «−»",
               "Сюда — чёрный банан. Крокодил — в клеммник G. Винты клеммника затянуть.", 34)
    legend_row(ax, x, 51, 3, AMBER, "Жёлтое гнездо GND",
               "Заземление корпуса. Нам не нужно — ничего сюда не подключаем.", 34)
    legend_row(ax, x, 40.5, 4, ACCENT, "Правая колонка ручек — напряжение",
               "V-COARSE (верхняя) и V-FINE (нижняя). Выставить ровно 6,0 В по красному дисплею.", 34)
    legend_row(ax, x, 27, 5, TXBLUE, "Левая колонка ручек — ток",
               "A-COARSE (верхняя) и A-FINE (нижняя). Предел 3 А: обе против часовой до нуля, затем A-FINE "
               "до «3,00». Горит красный C.C — предел ещё на нуле.", 34)
    card(ax, 60, 4.5, 36, 9.5, face=PANEL)
    wrap(ax, 62.5, 11.8, "USB-порт — зарядка, не для схемы. Горит CV — норма: "
                         "стабилизация напряжения.", 32, 9, MUTED)
    return fig


def board_page():
    fig, ax = new_page(3, "ШАГ 2 · ПЛАТА АДАПТЕРА", "FE-URT-2: куда что втыкается",
                       "Три места на плате задействованы, остальное не трогаем. Питание на плате выключено.")
    feurt = photo(fig, FEURT, (250, 50, 1800, 1150), (0.05, 0.14, 0.55, 0.64))
    mark(feurt, 1810, 620, 1, RXGREEN)
    mark(feurt, 1250, 960, 2, TXBLUE)
    mark(feurt, 810, 290, 3, ACCENT)
    mark(feurt, 1400, 165, 4, GNDSLATE)
    mark(feurt, 450, 640, 5, AMBER)
    x = 63
    legend_row(ax, x, 76, 1, RXGREEN, "Синий клеммник: V1 и G",
               "Сюда приходит питание 6,0 В от БП: красный «+» → V1, чёрный «−» → G. Винт V2 не трогаем.", 32)
    legend_row(ax, x, 62, 2, TXBLUE, "Нижний разъём «G V1 S» (TTL-Bus)",
               "Сюда — кабель к приводу через переходник. Это единственный сигнальный разъём в нашей схеме.", 32)
    legend_row(ax, x, 50, 3, ACCENT, "USB-C",
               "К ПК. Драйвер CH343 уже стоит, плата видна как COM-порт. Питание шины с USB не идёт.", 32)
    legend_row(ax, x, 38, 4, GNDSLATE, "Верхний ряд «G V2 B A» (RS485)",
               "Не используется — это другой протокол (приводы SMS).", 32)
    legend_row(ax, x, 28.5, 5, AMBER, "Штыри «TXD RXD 5V GND»",
               "Для подключения внешнего контроллера. Нам не нужны.", 32)
    card(ax, 63, 3.5, 33, 11.5, face=AMBERBG, edge=AMBER)
    wrap(ax, 65.5, 11.4, "Питание V1: предварительно 4,8–25 В (как у FE-URT-1) — "
                         "достаточно для 6,0 В привода.", 30, 9, AMBER, weight="bold")
    return fig


def chain_page():
    fig, ax = new_page(4, "ШАГ 3 · ЦЕПОЧКА ПРИВОДА", "Переходник и кабели: как на твоём фото",
                       "В центре — твоя собранная цепочка. Два кабеля, третье гнездо пустое. Не дави с силой.")
    srv = photo(fig, CHAIN_SERVO, (0, 0, 870, 790), (0.05, 0.24, 0.27, 0.50))
    mark(srv, 700, 340, 4, RXGREEN)
    ax.text(18.5, 21.5, "Привод STS3032, качалка снята", fontsize=9, color=MUTED, ha="center")
    adp = photo(fig, CHAIN_ADP, (0, 0, 750, 1020), (0.34, 0.24, 0.31, 0.54))
    mark(adp, 200, 290, 1, ACCENT)
    mark(adp, 330, 650, 2, TXBLUE)
    mark(adp, 550, 440, 3, AMBER)
    x = 68
    legend_row(ax, x, 77, 1, ACCENT, "Кабель привода (чёрный/белый)",
               "Одно из двух соседних гнёзд зелёной платы — ровно как на фото.", 26)
    legend_row(ax, x, 62, 2, TXBLUE, "Кабель из коробки (разъём 5264)",
               "В одиночное гнездо на другой грани; второй конец — в «G V1 S» на FE-URT-2.", 26)
    legend_row(ax, x, 46, 3, AMBER, "Третье гнездо — пустое",
               "Для цепочки приводов. Гнёзда на плате одинаковые (C−/C+ — конденсаторы).", 26)
    legend_row(ax, x, 30, 4, RXGREEN, "Привод STS3032",
               "Качалка снята, вал свободен.", 26)
    card(ax, 5, 5.5, 42, 13.5, face=PANEL)
    ax.text(7.5, 16.5, "Цвета проводов (оба кабеля)", fontsize=10.5, weight="bold", color=INK)
    wrap(ax, 7.5, 13.2, "чёрный — GND · красный — +6 В · белый — DATA (сигнал).", 40, 9.5, MUTED)
    card(ax, 50, 5.5, 46, 13.5, face=REDBG, edge=RED)
    ax.text(52.5, 16.5, "Проверь перед включением", fontsize=10.5, weight="bold", color=RED)
    wrap(ax, 52.5, 13.2, "разъёмы сидят до щелчка, без силы; красный → V1, чёрный → G; "
                         "USB-C воткнут в ПК.", 44, 9.5, RED)
    return fig


def wiring_page():
    fig, ax = new_page(5, "ШАГ 4 · ВСЯ СХЕМА", "Соединяем: БП → FE-URT-2 → привод + ПК",
                       "Блок питания на этом этапе выключен. Коммутируем всё, потом сверяем, потом включаем.")
    rows = [
        ("1", "Блок питания", "выставить 6,0 В и предел тока 3 А; выключить", "красный дисплей БП"),
        ("2", "БП «+» → клеммник V1", "банан «+» (красный) → V1, банан «−» (чёрный) → G", "провода банан—крокодил"),
        ("3", "Привод → FE-URT-2", "одиночное гнездо переходника (разъём 5264) → нижний разъём «G V1 S»", "разъём до щелчка"),
        ("4", "FE-URT-2 → ПК", "USB-C кабель; в системе плата уже видна как COM6", "драйвер CH343SER стоит"),
        ("5", "Сверка", "красный на «+», чёрный на G; винты клеммника подтянуты; V2 пуст", "фото для отчёта"),
        ("6", "Включение", "включить БП; красный C.C гаснет, горит C.V", "0.000 А на дисплее — норма"),
        ("7", "Чтение", "run_bench_mini_windows.bat → COM6 → пункт 1 (PING+MODEL)", "только чтение"),
    ]
    table(ax, 4, 74, rows, (6, 26, 42, 22), ("№", "Узел", "Что делаем", "Проверка"), row_h=7.4, size=9.2)
    card(ax, 4, 4.5, 60, 16, face=AMBERBG, edge=AMBER)
    ax.text(6.5, 17.5, "Про крокодилы", fontsize=10.5, weight="bold", color=AMBER)
    wrap(ax, 6.5, 14, "Крокодилы — только на клеммник FE-URT-2, не на сам привод. Зубья крокодила цепляются "
                      "за винтовую клемму целиком, не за один провод. Бананы в гнёзда БП — до упора.", 56, 9.5, AMBER)
    card(ax, 67, 4.5, 29, 16, face=PANEL)
    wrap(ax, 69.5, 17, "Схема листа — схемы/bench_first_run.svg. Панель БП — стр. 2, общий план — стр. 6.", 26, 9, MUTED)
    return fig


def plan_page():
    fig, ax = new_page(6, "ШАГ 5 · ОБЩИЙ ПЛАН", "Вся схема одним взглядом",
                       "Четыре устройства и три кабеля. Стрелки подписаны — сверься с ними перед включением БП.")
    photo(fig, PSU_PANEL, (150, 30, 880, 690), (0.03, 0.30, 0.24, 0.38))
    ax.text(15, 70.5, "Блок питания RDD-3010S (стр. 2)", fontsize=9.5, color=MUTED, ha="center")
    urt = photo(fig, FEURT, (250, 50, 1800, 1150), (0.39, 0.30, 0.26, 0.28))
    mark(urt, 1810, 620, 1, RXGREEN, size=95)
    mark(urt, 1250, 960, 2, TXBLUE, size=95)
    ax.text(52, 27.5, "FE-URT-2 (стр. 3)", fontsize=9.5, color=MUTED, ha="center")
    photo(fig, CHAIN_ADP, (0, 0, 750, 1020), (0.78, 0.24, 0.20, 0.42))
    ax.text(88, 67.5, "Переходник → привод (стр. 4)", fontsize=9.5, color=MUTED, ha="center")
    card(ax, 40, 73.5, 28, 9, face=INK, edge=INK)
    ax.text(54, 78, "НОУТБУК · COM6 · 1 Мбод", color=WHITE, ha="center",
            fontsize=10.5, weight="bold", va="center")
    ax.annotate("", xy=(0.385, 0.565), xytext=(0.275, 0.565), xycoords="figure fraction",
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=3.5))
    ax.text(33, 62.5, "красный «+»\n→ V1", fontsize=9.5, weight="bold", color=RED, ha="center", va="top")
    ax.annotate("", xy=(0.385, 0.47), xytext=(0.275, 0.47), xycoords="figure fraction",
                arrowprops=dict(arrowstyle="-|>", color=GNDSLATE, lw=3.5))
    ax.text(33, 43.5, "чёрный «−»\n→ G", fontsize=9.5, weight="bold", color=GNDSLATE, ha="center", va="top")
    ax.annotate("", xy=(0.775, 0.50), xytext=(0.665, 0.50), xycoords="figure fraction",
                arrowprops=dict(arrowstyle="<->", color=TXBLUE, lw=3.5))
    ax.text(72, 55.5, "кабель 5264\nк «G V1 S»", fontsize=9.5, weight="bold", color=TXBLUE,
            ha="center", va="top")
    ax.annotate("", xy=(0.471, 0.585), xytext=(0.471, 0.73), xycoords="figure fraction",
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=3.5))
    ax.text(48.8, 65.5, "USB-C", fontsize=10, weight="bold", color=ACCENT)
    steps = [
        ("1", "Выставил 6,0 В / 3 А", "стр. 2"),
        ("2", "Клеммники и USB", "стр. 3, 5"),
        ("3", "Цепочка привода", "стр. 4"),
        ("4", "Сверил по плану", "стр. 5"),
        ("5", "Включил: пункт 1\n(PING · MODEL)", "стр. 7"),
    ]
    for i, (num, text, ref) in enumerate(steps):
        x = 4 + i * 18.6
        card(ax, x, 5.5, 17.6, 15, face=WHITE if i != 4 else GREENBG, edge=LINE if i != 4 else RXGREEN)
        ax.text(x + 2, 17, num, fontsize=15, weight="bold", color=ACCENT, va="top")
        ax.text(x + 5.8, 17, text, fontsize=9, weight="bold", color=INK, va="top", linespacing=1.35)
        ax.text(x + 2, 8, ref, fontsize=8, color=FAINT)
    return fig


def run_page():
    fig, ax = new_page(7, "ФИНИШ · ПЕРВОЕ ЧТЕНИЕ", "Читаем привод и останавливаемся",
                       "Пункт 1 программы стенда — и пауза до следующего этапа. Результат пришли мне.")
    card(ax, 4, 46, 44, 32)
    ax.text(7, 74, "Порядок после включения БП", fontsize=13, weight="bold", color=INK)
    checks = [
        "На БП: 6,0 В, горит только C.V (C.C — погас).",
        "код/стенд привода/run_bench_mini_windows.bat → COM6.",
        "Пункт 1: PING + MODEL → «привод №1: STS3032».",
        "Записать модель и напряжение с дисплея БП.",
        "Пункты 2, 3, 5–14 не трогать (смена ID/движение).",
        "Пункт 0: выход и отчёт. Выключить БП.",
    ]
    for i, text in enumerate(checks):
        y = 69.5 - i * 4.2
        ax.add_patch(Rectangle((6.8, y - 0.4), 2.4, 2.4, facecolor=RXGREEN, edgecolor="none"))
        ax.text(10.5, y, text, fontsize=9.0, color=INK, va="center")
    card(ax, 52, 46, 44, 32, face=INK, edge=INK)
    ax.text(55, 74, "Стоп-правила", fontsize=13, weight="bold", color=WHITE)
    ax.text(55, 68.5, "Стоп-сигналы — выключить БП:\n"
                      "• дым или запах;\n"
                      "• напряжение БП выше 6,6 В;\n"
                      "• вал привода сам двигается или греется.",
            fontsize=10, color="#CBD5E1", va="top", linespacing=1.5)
    ax.text(55, 51, "Температура и позиция читаются позже —\nв тестах движения по программе стенда.",
            fontsize=9.5, color="#93C5FD", va="top")
    problems = [
        ("Молчит на PING", "Сначала выключи БП. Проверить: кабель 5264 до щелчка; красный на V1; общий GND; COM6; клеммник подтянут.", PANEL, LINE, INK),
        ("Отвечает мусором", "Скорость порта 1 Мбод (8N1); кабель не переломлен; клеммники не барахлят.", AMBERBG, AMBER, AMBER),
        ("Греется или дымит", "БП выключен. Больше ничего не включаем, присылаешь фото — разбираем.", REDBG, RED, RED),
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
    pages = [cover(), psu_page(), board_page(), chain_page(), wiring_page(), plan_page(), run_page()]
    with PdfPages(PDF_PATH, metadata={"Title": "Харви — стенд первого запуска STS3032",
                                      "Author": "Проект Харви",
                                      "Subject": "БП + FE-URT-2 + ПК, только чтение"}) as pdf:
        for fig in pages:
            pdf.savefig(fig, facecolor=fig.get_facecolor())
    make_preview(pages)
    for fig in pages:
        plt.close(fig)
    print(PDF_PATH)
    print(PREVIEW_PATH)


if __name__ == "__main__":
    main()
