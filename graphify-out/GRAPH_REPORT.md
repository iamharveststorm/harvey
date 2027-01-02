# Graph Report - Harvey  (2026-12-29)

## Corpus Check
- 240 files · ~3,180,004 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 265 file(s) not represented in the graph (top: .stl 236, .bat 11, (none) 4)

## Summary
- 4600 nodes · 10616 edges · 173 communities (144 shown, 29 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1156 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d1527fe`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Teleop
- run_gui
- test_main.py
- boxr
- harvey_drawings.py
- harvey_mini.py
- harvey_body_parts.py
- Журнал решений
- test_speech.py
- Харви — главная заметка
- test_spine.py
- harvey_layout.py
- harvey_leg_parts.py
- math
- PioUart
- harvey_mini_parts.py
- Харви 1.0 — питание и проводка
- sts_bus.py
- Leg
- json
- test_body.py
- test_calibrate.py
- Bench
- MicStream
- claw_assembly
- Behavior
- test_head_parts.py
- mujoco
- test_bench_pc.py
- test_report.py
- RemoteMicListener
- numbers.py
- Харви — этап 1: покупки и стенд одной ноги
- test_head.py
- get_models.py
- harvey_scenarios.py
- Assistant
- Animator
- Харви «Компакт мини»
- render_desk.py
- test_station.py
- test_bench.py
- quick_reply
- Terrain
- Dialog
- test_logic.py
- test_media_server.py
- bench.py
- pytest
- test_sensors.py
- test_eyes.py
- PhotoView
- struct
- test_selftest.py
- mini_behave.py
- test_brain_link.py
- test_check.py
- LegGeometry
- test_behavior.py
- TouchDetector
- time
- test_gait.py
- MediaServer
- test_drivers.py
- MediaLink
- test_leg.py
- MiniTeleop
- test_media_link.py
- FakeServer
- mini_robot.py
- VideoPump
- Документы — даташиты и PDF
- test_deploy.py
- Компакт мини — симуляция (README)
- test_provision.py
- .until
- make_servo_guide.py
- run_bench_linux.sh
- FakeI2C
- vision.py
- Audio
- Head
- OllamaChat
- BrainLink
- leg_assembly
- Spine
- Calibration
- SimRobot
- ._macro_pick
- harvey_claw_parts.py
- RP2350-Zero — «спинной мозг» «Компакт мини»
- main
- harvey_grasp.py
- run_test
- LineReader
- HalfDuplexSpeaker
- make_wiring.py
- ring
- numpy
- app.js
- test_exact.py
- VL53L4CD
- harvey_pybullet.py
- pathlib
- export_robot.py
- run_grip_test
- harvey_eye_parts.py
- harvey_tail_parts.py
- AdaptiveGait
- mini_brain.py
- First Make it Work
- HeadFrames
- harvey_tail.py
- RemoteSpeaker
- mini_objects.py
- Clock
- sys
- harvey_brain/protocol.py
- стенд привода/tests/conftest.py
- Memory
- test_server.py
- parametrize
- scenario
- Харви — детали стенда одной ноги (PDF)
- «Большой мозг» Харви на ПК
- MicListener
- Spk
- PanelAPITest
- test_brain_sim.py
- RemoteTeleop
- Мозг ведёт Харви в симуляции — план реализации
- FakePC
- compat.py
- test_assistant.py
- FakeMicSD
- leg_check.py
- Сборка кисти (рендер, 4 вида)
- harvey_mini_teleop.py
- FE-URT-1 — адаптер шины (таблица, конвертирована)
- BoundaryTest
- Review Focus
- APIError
- sts.py
- split_wake
- __main__.py
- WebcamFrames
- cv2
- Sight
- Port
- test_vision.py
- check.py
- Rework2Test
- check_dock
- GC9D01
- Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)
- StateStore
- from_env
- NoCamera
- голова/tests/conftest.py
- ImuEvents
- Печать: этап 1 — одна нога на стенд
- test_dock_tag.py
- Waveshare Bus Servo Adapter (A) — проверенные сведения

## God Nodes (most connected - your core abstractions)
1. `Журнал решений` - 61 edges
2. `Reply` - 57 edges
3. `boxr()` - 57 edges
4. `result()` - 50 edges
5. `Behavior` - 49 edges
6. `Run` - 48 edges
7. `Bench` - 44 edges
8. `Dialog` - 41 edges
9. `Leg` - 39 edges
10. `MiniTeleop` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Встроенная защита STS3215 (70 °C, 2 А / 2 с, 4–14 В)` --semantically_similar_to--> `Защиты STS3215: перегрузка, ток >2 А, напряжение 4–14 В, 70 °C`  [INFERRED] [semantically similar]
  заметки/Питание и проводка.md → документы/STS3215-C018 — даташит Feetech (12 В).pdf
- `Регистр ID (адрес 5; 254 — широковещательный)` --semantically_similar_to--> `Регистр ID (адрес 5) и блокировка EPROM`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `Цель: позиция, время, скорость (адреса 42–46)` --semantically_similar_to--> `Регистр цели 0x2A: позиция, время, скорость (6 байт)`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `Task 1: ThreadedBrain` --references--> `HeadServer`  [INFERRED]
  docs/superpowers/plans/2026-11-05-brain-sim.md → код/мозг/harvey_brain/server.py
- `Global Constraints` --references--> `Dialog`  [INFERRED]
  docs/superpowers/plans/2026-11-05-brain-assistant.md → код/мозг/harvey_brain/dialog.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Детали стенда одной ноги этапа 1** — документы_harvey_stage1_parts_cradle_servo, документы_harvey_stage1_parts_coxa_bracket, документы_harvey_stage1_parts_coxa_strap, документы_harvey_stage1_parts_femur_plate, документы_harvey_stage1_parts_knee_sleeve, документы_harvey_stage1_parts_tibia_fork, документы_harvey_stage1_parts_foot_tpu, документы_harvey_stage1_parts_lever_100mm [EXTRACTED 1.00]
- **Защита питания Харви** — заметки_питание_и_проводка_аварийная_отсечка_приводов, заметки_питание_и_проводка_мёртвые_контакты_идеальный_диод, заметки_питание_и_проводка_порядок_включения, заметки_питание_и_проводка_пороги_напряжения_pico, заметки_питание_и_проводка_отдельные_dc_dc_и_звезда_земли [EXTRACTED 1.00]
- **Кинематическая цепь кисти: стойка → запястье #21 → ладонь → захват #22 → челюсть против пальца** — модели_стенд_кисти_сборка_кисти_стойка_запястья, модели_стенд_кисти_сборка_кисти_привод_запястья_21, модели_стенд_кисти_сборка_кисти_ладонь, модели_стенд_кисти_сборка_кисти_привод_захвата_22, модели_стенд_кисти_сборка_кисти_верхняя_челюсть, модели_стенд_кисти_сборка_кисти_нижний_палец [EXTRACTED 1.00]
- **Blender-рендеры «Компакт мини» на столе (render_desk.py, HARVEY_ROBOT=mini)** — модели_рендер_мини_1, модели_рендер_мини_2, модели_рендер_мини_3, модели_рендер_render_desk, модели_мини_export_render [EXTRACTED 1.00]
- **Параметрический скрипт → STL → чертёж ГОСТ** — модели_стенд_ноги_harvey_leg_parts, модели_стенд_кисти_harvey_hand_parts, модели_чертежи_readme_чертежи_гост_freecad, модели_чертежи_харви_01_001_рычаг_100_мм, модели_чертежи_харви_02_002_ладонь_кисти [EXTRACTED 1.00]
- **Правила движения v2: CAD-проверка, симуляция и прошивка** — модели_корпус_readme_правила_движения, модели_корпус_harvey_layout, код_симуляция_управление_с_клавиатуры_readme_mujoco_simulation, код_прошивка_прошивка, модели_клешни_readme_клешня_5_суставов, модели_хвост_readme_хвост_с_присоской, модели_глаза_readme_глаз_стебелёк_gc9a01 [EXTRACTED 1.00]
- **Оснастка стенда: стойка запястья, люлька STS3032, рычаг 25 мм** — модели_стенд_кисти_детали_кисти_wrist_stand, модели_стенд_кисти_детали_кисти_cradle_sts3032, модели_стенд_кисти_детали_кисти_grip_lever [INFERRED 0.75]
- **Сборка клешни: ладонь + челюсть + накладки TPU** — модели_стенд_кисти_детали_кисти_palm, модели_стенд_кисти_детали_кисти_jaw, модели_стенд_кисти_детали_кисти_pad_tpu [INFERRED 0.85]
- **Узнаваемые части «Компакт» v2 на рендере: глаза-стебельки, клешни, шесть ног, хвост** — модели_рендер_харви_открытый_1_глаза_стебельки, модели_рендер_харви_открытый_1_клешни, модели_рендер_харви_открытый_1_шесть_ног, модели_рендер_харви_открытый_3_хвост [INFERRED 0.85]
- **Рендеры стендов этапа 1: кисть клешни и одна нога** — модели_стенд_кисти_рендер_кисти, модели_стенд_ноги_рендер_ног, модели_стенд_кисти_harvey_hand_parts, модели_стенд_ноги_harvey_leg_parts [INFERRED 0.85]
- **Обзор камеры мини: вид V, поза «поджато», телеуправление** — код_симуляция_мини_mini_глазами_харви_camera_view, код_симуляция_мини_mini_глазами_харви_tucked_pose, код_симуляция_мини_harvey_mini_teleop [INFERRED 0.85]
- **Неподвижная камера мини и поза «поджато» ради обзора** — заметки_журнал_решений_мини_камера_неподвижна, код_симуляция_мини_readme_поза_поджато_для_камеры, код_симуляция_мини_readme_вид_глазами_харви [INFERRED 0.85]
- **Полоса препятствий на полу (harvey_world)** — код_симуляция_управление_с_клавиатуры_harvey_world, код_симуляция_управление_с_клавиатуры_мир_полоса_ramp_board, код_симуляция_управление_с_клавиатуры_мир_полоса_surface_zones, код_симуляция_управление_с_клавиатуры_мир_склоны_slopes_zone [INFERRED 0.85]
- **Режим «фото»: Харви на поверхностях физики веществ (песок, галька, трава, склон)** — код_симуляция_управление_с_клавиатуры_фото_песок_следы, код_симуляция_управление_с_клавиатуры_фото_галька, код_симуляция_управление_с_клавиатуры_фото_трава, код_симуляция_управление_с_клавиатуры_фото_склон, код_симуляция_управление_с_клавиатуры_harvey_terrain, код_симуляция_управление_с_клавиатуры_harvey_photo [INFERRED 0.85]
- **Варианты полудуплексной шины от Pico 2: Waveshare адаптер или буферы LVC** — заметки_комплектация_мини_waveshare_bus_servo_adapter, заметки_комплектация_мини_буферы_lvc_5в, заметки_чек_лист_стенда_мини_pico_2_h, код_прошивка_pico_readme [INFERRED 0.85]
- **Стенд ноги «Компакт мини»: закупка → замер размеров → печать → замеры Н1–Н5** — заметки_чек_лист_стенда_мини, заметки_комплектация_мини_horn_top_shaft_from_end, заметки_журнал_решений_печать_после_замера_horn_top, код_стенд_привода_readme_режим_компакт_мини, код_стенд_привода_readme_нога_замеры_н1_н5, документы_sts3032_c036_даташит_feetech_6_в [INFERRED 0.85]
- **Подвижные узлы компоновки v2 и их зоны движения** — модели_корпус_компоновка_вид_сверху_зоны_движения, модели_корпус_компоновка_вид_сверху_глаза_на_углах, модели_корпус_компоновка_вид_сверху_плечи_клешней, модели_корпус_компоновка_вид_сверху_хвост_за_подносом [INFERRED 0.85]
- **Шина Feetech: драйвер стенда, драйвер Pico, имитации** — код_стенд_привода_harvey_bench_sts, код_прошивка_pico_sts_bus, код_прошивка_pico_readme_замер_12_шина_от_pico, код_стенд_привода_readme_sim_mode, код_прошивка_pico_readme_проверка_на_пк_без_железа [INFERRED 0.85]
- **Рендеры «Компакта» на столе: 2 варианта корпуса (открытый/мягкий) × ракурсы из render_desk.py** — модели_рендер_харви_мягкий_2, модели_рендер_харви_мягкий_3, модели_рендер_харви_открытый_1, модели_рендер_харви_открытый_2, модели_рендер_харви_открытый_3, модели_рендер_render_desk [INFERRED 0.95]
- **Кадры mini_photo.py: стол, предметы, салфетка, привет** — код_симуляция_мини_mini_photo, код_симуляция_мини_mini_стол, код_симуляция_мини_mini_и_предметы, код_симуляция_мини_mini_салфетка, код_симуляция_мини_mini_привет [INFERRED 0.95]
- **Функции harvey_hand_parts.py, порождающие сборку на рендере** — модели_стенд_кисти_harvey_hand_parts_wrist_stand, модели_стенд_кисти_harvey_hand_parts_palm, модели_стенд_кисти_harvey_hand_parts_jaw, модели_стенд_кисти_harvey_hand_parts_assembly, модели_стенд_кисти_сборка_кисти [INFERRED 0.95]

## Communities (173 total, 29 thin omitted)

### Community 0 - "Teleop"
Cohesion: 0.07
Nodes (17): run(), KeyReader, run_gui(), act(), close(), keyname(), norm(), on_press_track() (+9 more)

### Community 1 - "run_gui"
Cohesion: 0.16
Nodes (8): keyname(), RemoteMini, run_gui(), close(), press(), release(), tick(), toggle_view()

### Community 2 - "test_main.py"
Cohesion: 0.19
Nodes (17): build_parser(), build_voice(), wants_models(), run(), test_build_voice_head_audio_uses_remote_listener_and_speaker(), test_build_voice_mic_wraps_speaker_half_duplex(), test_build_voice_text_only_loads_nothing(), test_build_voice_voice_only_has_plain_speaker() (+9 more)

### Community 3 - "boxr"
Cohesion: 0.09
Nodes (27): pads(), assembly(), box(), boxr(), check(), cyl(), finger_bar(), grip_lever() (+19 more)

### Community 4 - "harvey_drawings.py"
Cohesion: 0.09
Nodes (29): box(), build(), cut(), cylx(), cyly(), cylz(), dim_circle(), dim_pts() (+21 more)

### Community 5 - "harvey_mini.py"
Cohesion: 0.06
Nodes (53): Task 1: общая походка по команде скорости и стол с краями, arm_fk(), arm_ik(), build_xml(), claw_ok(), contact_force(), dock_xml(), feet_q() (+45 more)

### Community 6 - "harvey_body_parts.py"
Cohesion: 0.09
Nodes (15): run(), camera_assembly(), camera_mount(), check(), test(), claw_base_world(), deck(), edge_sensors() (+7 more)

### Community 7 - "Журнал решений"
Cohesion: 0.05
Nodes (20): Ветки kompakt (v2-kompakt) и kompakt-mini, README папки проекта Харви, Obsidian-хранилище на всю папку harvey, Окружения Python в C:\venvs (harvey, harvey-bench, harvey-cad), Онлайн-версии документов (артефакты claude.ai), Версии: kompakt «Компакт» и kompakt-mini «Компакт мини», Сейчас: этап 1 — для мини всё заказано, детали 19–31 октября 2026, Планка-фиксатор привода бедра (harvey_coxa_strap.stl) (+12 more)

### Community 8 - "test_speech.py"
Cohesion: 0.08
Nodes (27): input_rate(), make_vad(), model_paths(), ModelPaths, ModelsPathError, PiperSpeaker, queue_blocks(), rechunk() (+19 more)

### Community 9 - "Харви — главная заметка"
Cohesion: 0.09
Nodes (38): Харви — галерея, Компоновка v2 — вид сверху (цвета по узлам), Режим «фото» (Filament PBR): песок со следами, галька, трава, Рендеры «Компакт мини» на столе 1 : 1 (Blender, Cycles), Рендеры на столе: открытая рама и мягкий кожух, Чертежи ГОСТ: ХАРВИ.01.001 Рычаг 100 мм, ХАРВИ.02.002 Ладонь кисти, Харви «Компакт» — сборка в Onshape и физическая проверка, Variable Studio «Параметры» (#coxa, #femur, #tibia, #body_*) (+30 more)

### Community 10 - "test_spine.py"
Cohesion: 0.08
Nodes (30): FakeBus, FakePort, Beacon, Clock, Imu, Ina, make(), step() (+22 more)

### Community 11 - "harvey_layout.py"
Cohesion: 0.10
Nodes (14): check(), claw(), claw_ok(), claw_parts_chassis(), eye(), eye_ok(), flat(), inter() (+6 more)

### Community 12 - "harvey_leg_parts.py"
Cohesion: 0.15
Nodes (13): box(), coxa_bracket(), cradle(), cyl(), femur_plate(), flange_cut(), foot(), knee_sleeve() (+5 more)

### Community 13 - "math"
Cohesion: 0.10
Nodes (22): where(), Связь с Pi, arm_ik(), arm_xml(), build_xml(), eye_xml(), ik(), neutral() (+14 more)

### Community 14 - "PioUart"
Cohesion: 0.21
Nodes (3): PioUart, _rx(), _tx()

### Community 15 - "harvey_mini_parts.py"
Cohesion: 0.07
Nodes (34): chassis(), coxa_servo_leg(), coxa_servos(), display(), edge_sensors(), elbow_servo_up(), electronics(), export_head() (+26 more)

### Community 16 - "Харви 1.0 — питание и проводка"
Cohesion: 0.04
Nodes (62): CLAUDE.md — контекст проекта Харви, Pi 5 + AI HAT+ («голова») и Pico 2 («спинной мозг»), Структура папки проекта (заметки, визуализация, модели, документы, фото, код), Pi Zero 2 W + RP2350-Zero («спинной мозг»), Питание мини: 2 × 18650 (2S, ~22 Вт·ч), DC-DC 6 В 6 А, Без ПК — «сонный питомец»: ходит, не падает, эмоции, сам заряжается, Харви — комплектация и бюджет v0.2, AI HAT+ 26 TOPS (Hailo-8) (+54 more)

### Community 17 - "sts_bus.py"
Cohesion: 0.11
Nodes (11): run(), FakeUart, main(), Bus, BusError, checksum(), find_status(), le16() (+3 more)

### Community 18 - "Leg"
Cohesion: 0.10
Nodes (3): clamp(), Leg, test_center_all_with_empty_bus_records_nothing()

### Community 19 - "json"
Cohesion: 0.12
Nodes (19): Task 3: LLM через Ollama, post_json(), _json_object(), parse_reply(), Reply, to_head(), trim_say(), test_broken_json_is_text_and_empty_is_blank() (+11 more)

### Community 20 - "test_body.py"
Cohesion: 0.13
Nodes (18): Body, DockCamera, make(), run(), Spine, tel(), test_a_goal_turns_into_walking_commands(), test_body_passes_goal_data_to_the_behaviour() (+10 more)

### Community 21 - "test_calibrate.py"
Cohesion: 0.10
Nodes (15): compute(), load_pose(), main(), pose_a(), read_positions(), run(), wrap(), pose_a() (+7 more)

### Community 22 - "Bench"
Cohesion: 0.08
Nodes (8): Bench, Servo, State, to_signed(), u16(), test_fake_bus_set_id_and_move(), test_set_middle_makes_position_2048(), test_state_block_read_matches_single_registers()

### Community 23 - "MicStream"
Cohesion: 0.14
Nodes (14): MicStream, SpeakerStream, speech_frames(), Как устроено, pcm(), test_failed_aplay_does_not_leave_the_mic_muted(), scenario(), test_mic_is_muted_while_speaking_and_pc_is_told() (+6 more)

### Community 24 - "claw_assembly"
Cohesion: 0.08
Nodes (20): Global Constraints, calib_feet(), calib_jig(), calib_zj(), check(), check_beacon(), check_calib(), check_stand() (+12 more)

### Community 25 - "Behavior"
Cohesion: 0.05
Nodes (9): away_from(), Behavior, clip(), short_way(), Голова «Компакт мини» — Pi Zero 2 W, Калибровка нулей приводов, Проверить на стенде, Проверка на ПК (+1 more)

### Community 26 - "test_head_parts.py"
Cohesion: 0.15
Nodes (8): load_vendor_init(), display(), FakeDC, FakeSpi, press(), test_init_sends_commands_with_dc_low_and_data_with_dc_high(), test_show_sets_full_window_and_streams_frame_in_chunks(), test_vendor_init_is_parsed_completely()

### Community 27 - "mujoco"
Cohesion: 0.04
Nodes (35): main(), world_model(), edge_seen(), grass_assets(), grass_geoms(), settle(), stone_assets(), _stone_list() (+27 more)

### Community 28 - "test_bench_pc.py"
Cohesion: 0.12
Nodes (19): board_files(), _collect(), _detail(), find_port(), link_check(), link_report(), main(), mpremote() (+11 more)

### Community 29 - "test_report.py"
Cohesion: 0.12
Nodes (15): _header(), _log_sheet(), _results_sheet(), verdict_fill(), write(), test_column_widths(), test_default_title_is_the_sts3215_bench(), test_empty_report_still_opens() (+7 more)

### Community 30 - "RemoteMicListener"
Cohesion: 0.18
Nodes (11): RemoteMicListener, FakeASR, FakeMedia, pcm_frame(), test_remote_mic_blocks_are_float32_scaled(), test_remote_mic_drops_audio_while_head_speaks_and_marks_the_end(), test_remote_mic_listener_hears_home_command_through_the_real_media_link(), scenario() (+3 more)

### Community 31 - "numbers.py"
Cohesion: 0.10
Nodes (27): _clock_at(), _component(), _day_part(), _next_moment(), parse_clock(), parse_duration(), parse_number(), _parts() (+19 more)

### Community 32 - "Харви — этап 1: покупки и стенд одной ноги"
Cohesion: 0.05
Nodes (56): STS3032-C036 — даташит Feetech (6 В), STS3215-C018 — даташит Feetech (12 В), FE-URT-1 — адаптер шины (xlsx), Комплектация «Компакт мини» — что купить и что напечатать, 3D-печать мини: 41 деталь, ≈ 157 г (PLA / PETG / TPU), Размеры horn_top (4,8 мм) и shaft_from_end (5,7 мм) — измерить до печати, STS3032-C036 — 3 280 ₽ (Feetech Official Store), 4 170 ₽ (Ozon), Waveshare Bus Servo Adapter (A) — шина от Pico по UART (+48 more)

### Community 33 - "test_head.py"
Cohesion: 0.08
Nodes (17): backoff(), SpineLink, _firmware_dir(), test_spine_backoff_grows_then_resets_after_success(), Brain, Display, head(), Port (+9 more)

### Community 34 - "get_models.py"
Cohesion: 0.19
Nodes (12): Asset, fetch(), main(), plan(), Resp, test_destinations_are_inside_models_dir(), test_fetch_rejects_a_tiny_file_as_an_lfs_pointer(), test_fetch_saves_yunet_into_the_vision_folder() (+4 more)

### Community 35 - "harvey_scenarios.py"
Cohesion: 0.11
Nodes (25): Скриншот: протирка салфеткой (мини), Протирка стола салфеткой (мини), eye_force(), trial(), edge_sensor(), feet_x(), sc_battery(), sc_edge() (+17 more)

### Community 36 - "Assistant"
Cohesion: 0.10
Nodes (8): _after_span(), Assistant, _at_span(), _clock_text(), _is_timer(), _lower_first(), quoted(), split_duration()

### Community 37 - "Animator"
Cohesion: 0.26
Nodes (8): Animator, animation(), test_blink_ends_exactly_after_its_duration(), test_glance_moves_gaze_in_small_steps_and_reschedules(), test_transition_starts_from_current_look(), test_animator_moves_smoothly_and_blinks(), test_asleep_does_not_blink(), test_look_at_is_clamped()

### Community 38 - "Харви «Компакт мини»"
Cohesion: 0.12
Nodes (20): Харви «Компакт мини», Бюджет мини ≈ 115–158 тыс. ₽ (почти как «Компакт»), Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться, Масса мини 893 г (560 г — приводы); цель ≤ 0,8 кг не достигнута, Проверить на стенде до заказа 30 приводов: нагрев бедра, размеры, ток, дисплей, видео, CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни, Симуляция мини (harvey_mini.py): ходьба 6,2 см/с, ручка, салфетка, станция, Бюджет «Компакт» 107–179 тыс. ₽ (+12 more)

### Community 39 - "render_desk.py"
Cohesion: 0.07
Nodes (31): Круглые дисплеи-глаза GC9A01 1,28″, Хвост — третья рука с присоской, Версия корпуса «Компакт», Глаза на стебельках с магнитной муфтой, Панцирь 150 × 140 × 70 мм и поднос на спине 87 × 105 мм, Управление мини с клавиатуры (harvey_mini_teleop.py, run_mini_windows.bat): Filament PBR, физика в отдельном процессе, Безопасность стенда: пределы напряжения, температуры, время упора, Правила движения мини (клешни, глаза, ноги, передняя кромка x ≤ 67 мм, поза «поджато») (+23 more)

### Community 40 - "test_station.py"
Cohesion: 0.15
Nodes (8): main(), run(), Led, test_carrier_is_38_khz_at_a_third(), test_left_and_right_take_turns_with_their_own_burst_length(), test_never_both_leds_at_once(), test_tsop382_limits(), timeline()

### Community 41 - "test_bench.py"
Cohesion: 0.04
Nodes (75): heat_abort(), heat_ok(), measure_servo(), model_label(), scaled_lsb(), scan_note(), answer(), result() (+67 more)

### Community 42 - "quick_reply"
Cohesion: 0.26
Nodes (11): _has(), quick_reply(), wants_action(), test_command_inside_word_is_not_command(), test_cue_inside_word_is_not_action(), test_goals(), test_no_action_wanted(), test_no_command() (+3 more)

### Community 44 - "Dialog"
Cohesion: 0.12
Nodes (30): Review Focus, Task 2: Слово пробуждения и быстрые команды, Task 4: Сервер для головы, Task 5: Диалог и текстовый режим, Task 6 (этап B, после разрешения на загрузки): голос, Dialog, FakeLLM, FakeWatcher (+22 more)

### Community 45 - "test_logic.py"
Cohesion: 0.10
Nodes (20): axis_side(), handler(), bearing(), code_of(), baseline(), EdgeArray, is_edge(), test_beacon_visible_from_exactly_seen_min() (+12 more)

### Community 46 - "test_media_server.py"
Cohesion: 0.15
Nodes (27): connect(), disconnect(), FakeProc, run_with_server(), Sink, test_a_new_head_replaces_the_old_one_and_bad_control_is_ignored(), scenario(), test_audio_from_the_head_lands_in_the_queue() (+19 more)

### Community 47 - "bench.py"
Cohesion: 0.08
Nodes (19): compact_actions(), main(), mini_actions(), whole_leg(), open_bench(), parse_args(), release(), run_menu() (+11 more)

### Community 48 - "pytest"
Cohesion: 0.12
Nodes (9): shared(), test_eye_keys(), test_fast_and_space(), test_grip_limit_steps_and_bounds(), test_pitch_is_limited_to_12_degrees(), test_presets(), test_walk_keys_add_up_and_release(), tp() (+1 more)

### Community 49 - "test_sensors.py"
Cohesion: 0.04
Nodes (46): to_rad(), _body_ray(), _first_body(), hand_xml(), _in_frame(), irradiance(), leds_world(), place() (+38 more)

### Community 50 - "test_eyes.py"
Cohesion: 0.13
Nodes (17): blend(), lerp(), _lids(), Look, render(), to_rgb565(), sheet(), pupil_x() (+9 more)

### Community 52 - "struct"
Cohesion: 0.14
Nodes (16): FrameReader, pump_out(), MediaError, pack(), stereo32_to_mono16(), test_mic_audio_arrives_in_640_byte_frames(), test_speech_without_start_is_ignored_and_new_start_drops_the_unfinished_phrase(), test_bad_magic_raises() (+8 more)

### Community 53 - "test_selftest.py"
Cohesion: 0.04
Nodes (36): Beacon, sleep_us(), ticks_diff(), ticks_ms(), ticks_us(), beacon_loopback(), generate(), emit() (+28 more)

### Community 54 - "mini_behave.py"
Cohesion: 0.14
Nodes (19): all_scenarios(), hand_dist_mm(), miss_mm(), run(), scenario_behind_station(), scenario_hand(), scenario_hand_beyond_edge(), scenario_home() (+11 more)

### Community 55 - "test_brain_link.py"
Cohesion: 0.09
Nodes (11): RetryLink, ThreadedBrain, collect(), pair(), ServerThread, test_connects_and_reports_link_up(), test_goal_from_brain_arrives_in_poll(), test_offer_reaches_server_inbox() (+3 more)

### Community 56 - "test_check.py"
Cohesion: 0.12
Nodes (18): Task 3: check.py и README, brain_reachable(), connect_ok(), fake_run(), run_main(), Sock, test_brain_reachable_errors_are_readable(), connect() (+10 more)

### Community 58 - "test_behavior.py"
Cohesion: 0.11
Nodes (38): approach(), lie_down(), pad_then_tower(), Run, tel(), test_approach_losing_the_beams_goes_back_to_finding_the_axis(), test_bat_low_goes_home(), test_charging_current_alone_means_docked() (+30 more)

### Community 59 - "TouchDetector"
Cohesion: 0.21
Nodes (8): TouchDetector, test_repeated_press_and_release_are_ignored(), test_stroke_window_is_inclusive(), test_tap_and_hold_limits_are_inclusive(), test_two_fingers_are_not_a_tap(), test_short_touch_is_tap_long_is_hold(), test_stroke_back_to_front_is_pet_but_slow_or_jumpy_is_not(), test_stroke_front_to_back_is_pet()

### Community 60 - "time"
Cohesion: 0.13
Nodes (6): picamera(), open_eyes(), hardware(), main(), NoSpine, run()

### Community 62 - "test_gait.py"
Cohesion: 0.09
Nodes (18): foot_targets(), Gait, Geometry, leg_ik(), load(), neutral(), fk(), legs() (+10 more)

### Community 63 - "MediaServer"
Cohesion: 0.09
Nodes (12): Task 3: Мозг — MediaServer, звук головы, Global Constraints, Review Focus, Task 2: Голова — поворот к человеку, Task 3: Подключение в мозге, Зрение на ПК: лица — план реализации, pick_media(), MediaServer (+4 more)

### Community 64 - "test_drivers.py"
Cohesion: 0.11
Nodes (11): calibration(), INA226, signed16(), ina(), FakeINA226, test_ina226_calibration_matches_datasheet_example(), test_ina226_configures_and_reads_battery(), test_ina226_low_battery_alert() (+3 more)

### Community 65 - "MediaLink"
Cohesion: 0.16
Nodes (6): Review Focus, Task 1: Формат кадров, Task 2: Голова — MediaLink, микрофон, динамик, камера, MediaLink, test_audio_queue_keeps_only_the_last_50_frames(), test_video_queue_keeps_only_the_last_2_frames()

### Community 66 - "test_leg.py"
Cohesion: 0.05
Nodes (34): Task 1: vision.py, abort_reason(), direction(), gait_ok(), LegCal, middle_offset(), parse_grams(), stall_current() (+26 more)

### Community 68 - "test_media_link.py"
Cohesion: 0.11
Nodes (13): play_cmd(), record_cmd(), Cfg, fake_popen(), popen(), FakeProc, MicRig, Sink (+5 more)

### Community 69 - "FakeServer"
Cohesion: 0.13
Nodes (16): FakeServer, FakeSight, run_vision(), settle(), SlowListener, test_eyes_follow_the_face_and_greeting_is_spoken_once(), test_greeting_uses_the_name_from_memory(), test_head_audio_turns_vision_on_by_default_and_asks_the_head_for_video() (+8 more)

### Community 71 - "VideoPump"
Cohesion: 0.15
Nodes (7): build_media(), Media, VideoPump, test_build_media_wires_mic_speaker_and_pump_and_closes(), test_video_is_off_until_the_pc_asks_and_then_follows_fps(), scenario(), test_video_pump_skips_a_repeated_or_missing_frame()

### Community 72 - "Документы — даташиты и PDF"
Cohesion: 0.14
Nodes (18): AI HAT+ — краткое описание, Raspberry Pi AI HAT+ (13/26 TOPS), Ускоритель Hailo-8 / Hailo-8L (NPU), Связь AI HAT+ по PCIe Gen 3, Pico 2 — даташит, Служебные GPIO23/24/25/29 (SMPS PS, VBUS sense, LED, VSYS/3), MicroPython на Pico 2, Питание Pico 2: VSYS 1,8–5,5 В, SMPS RT6150, 3V3 ≤ 300 мА (+10 more)

### Community 73 - "test_deploy.py"
Cohesion: 0.11
Nodes (23): Global Constraints, Review Focus, Task 1: Настройки из окружения и deploy, Task 2: provision.py, Установка головы на Pi Zero 2 W — план реализации, default_brain(), files(), main() (+15 more)

### Community 74 - "Компакт мини — симуляция (README)"
Cohesion: 0.10
Nodes (23): Зарядка мини: латунные пластины на брюхе + станция с AprilTag и ИК-маяком, Питание мини: 2 × 18650 (2S, ~22 Вт·ч), BMS 2S, IP2326, DC-DC 6 В ≥ 6 А и 5 В 3 А, Станция-«гнездо» мини: USB-C 5 В 3 А, ИК-маяк 940 нм / 38 кГц, метка AprilTag, Скриншот: вид глазами Харви (мини), Камера Module 3 Wide — вид глазами Харви (клавиша V), Скриншот: мини на столе среди предметов, Реквизит рабочего стола (ручки, карандаш, блокнот, кейс наушников, книга, лампа, ноутбук), Скриншот: приветствие правой клешнёй (мини) (+15 more)

### Community 75 - "test_provision.py"
Cohesion: 0.06
Nodes (44): _add_groups(), action(), _config_steps(), edit_config(), env_text(), Fs, groups_to_add(), home_of() (+36 more)

### Community 76 - ".until"
Cohesion: 0.23
Nodes (11): charged(), station(), tag(), test_home_in_the_dark_by_the_two_led_beacon(), test_home_in_the_dark_holds_the_axis_against_drift(), test_home_in_the_light_with_the_tag(), test_look_turns_a_full_circle_with_six_pauses_then_idles(), test_look_turns_by_the_gyro_even_when_the_body_lags() (+3 more)

### Community 77 - "make_servo_guide.py"
Cohesion: 0.07
Nodes (58): board_page(), chain_page(), cover(), main(), make_preview(), new_page(), plan_page(), psu_page() (+50 more)

### Community 79 - "FakeI2C"
Cohesion: 0.07
Nodes (11): FakeI2C, FakePin, FakeVL53L4CD, FirmwareSerial, test_vl53l4cd_wrong_model_raises(), adafruit_range_config(), test_init_sets_continuous_mode_and_timing(), test_range_config_equals_adafruit() (+3 more)

### Community 80 - "vision.py"
Cohesion: 0.10
Nodes (6): direction(), Face, gaze(), head_camera(), _unit(), Watcher

### Community 81 - "Audio"
Cohesion: 0.27
Nodes (6): Global Constraints, Audio, play_cmd(), record_cmd(), test_audio_reports_failure(), test_audio_commands_and_amp_gating()

### Community 82 - "Head"
Cohesion: 0.16
Nodes (8): Head, test_head_draws_the_eyes_no_faster_than_its_fps(), test_head_passes_the_goal_from_the_pc_and_ticks_the_body(), test_head_turns_toward_the_person_on_the_brains_turn_message(), NoSpine, test_look_defaults_and_link_log(), test_telemetry_period_boundary_and_bad_battery_field(), test_play_needs_audio()

### Community 83 - "OllamaChat"
Cohesion: 0.21
Nodes (10): OllamaChat, Fake, system_messages(), test_about_is_second_system_message(), test_empty_about_adds_nothing_and_is_read_every_time(), test_fallback(), test_history_limited(), test_payload_and_reply() (+2 more)

### Community 84 - "BrainLink"
Cohesion: 0.12
Nodes (12): Global Constraints, «Большой мозг» на ПК: голос — план реализации, Решения, BrainLink, pump_out(), test_brain_connected_flag(), scenario(), test_brain_link_talks_both_ways_and_reconnects() (+4 more)

### Community 85 - "leg_assembly"
Cohesion: 0.12
Nodes (14): coxa_bracket(), disk_on_horn(), femur_link(), forearm(), hull(), leg_assembly(), T_fem(), T_leg() (+6 more)

### Community 86 - "Spine"
Cohesion: 0.10
Nodes (15): Task 4: поведение (голова), Что понимает, battery_level(), blocked(), bus_of(), decide(), lifted(), Spine (+7 more)

### Community 87 - "Calibration"
Cohesion: 0.12
Nodes (8): Calibration, message(), to_pos(), test_identity_calibration_is_the_plain_mapping(), test_message_uses_the_calibration(), test_range_across_the_4095_edge_is_flagged(), test_reversed_servo_counts_the_other_way(), test_servo_position_roundtrip()

### Community 88 - "SimRobot"
Cohesion: 0.17
Nodes (12): SimRobot, drive(), test_calibration_gives_six_table_distances(), test_charging_needs_the_belly_on_the_contacts(), test_charging_only_when_each_contact_is_under_its_brass_plate(), lying(), test_lifted_robot_relaxes(), test_spine_forwards_walking() (+4 more)

### Community 90 - "harvey_claw_parts.py"
Cohesion: 0.06
Nodes (37): pad_pair(), s15_case(), s15_metal(), s32_case(), s32_metal(), scene(), arm_plate(), base() (+29 more)

### Community 91 - "RP2350-Zero — «спинной мозг» «Компакт мини»"
Cohesion: 0.15
Nodes (8): RP2350-Zero — «спинной мозг» «Компакт мини», Залить на плату, Проверить на стенде, Проверка на ПК, Стенд без приводов (Pico 2 H), Файлы, Что делает, HeadLink

### Community 92 - "main"
Cohesion: 0.19
Nodes (9): main(), FakeLLM, test_ctrl_c_ends(), test_explicit_vision_without_the_model_stops_with_exit_code_2(), test_head_event_is_spoken(), test_non_ascii_models_path_exits_with_message(), test_voice_flag_speaks_in_text_mode(), test_warm_failed_message() (+1 more)

### Community 93 - "harvey_grasp.py"
Cohesion: 0.19
Nodes (13): _re(), build(), build_cup(), finger_mid(), G, obj_forces(), path(), pen_test() (+5 more)

### Community 94 - "run_test"
Cohesion: 0.28
Nodes (3): run_test(), note(), pos()

### Community 95 - "LineReader"
Cohesion: 0.15
Nodes (8): decode(), joints(), LineReader, test_decode_needs_object_with_type(), test_line_of_exactly_max_length_is_kept(), test_encode_decode_roundtrip(), test_line_reader_drops_endless_line(), test_line_reader_joins_chunks_and_skips_garbage()

### Community 96 - "HalfDuplexSpeaker"
Cohesion: 0.10
Nodes (8): HalfDuplexSpeaker, PrintSpeaker, Log, NoLLM, test_half_duplex_pauses_waits_tail_then_resumes(), test_half_duplex_resumes_even_if_playback_fails(), test_list_listener_and_print_speaker_through_dialog(), Voice

### Community 97 - "make_wiring.py"
Cohesion: 0.13
Nodes (6): bench_sheet(), bus_buffer(), pi_sheet(), power_sheet(), render(), station_sheet()

### Community 98 - "ring"
Cohesion: 0.19
Nodes (7): belly(), leg_post(), ring(), ring_outline(), sleeve_leg(), sleeves_world(), to_leg()

### Community 99 - "numpy"
Cohesion: 0.06
Nodes (28): test_hex_prism_and_tip_meshes(), vertices(), currents(), main(), add(), material(), check(), horn_gauge() (+20 more)

### Community 100 - "app.js"
Cohesion: 0.13
Nodes (40): api(), attentionItem(), byId(), element(), exportState(), field(), formatRub(), loadState() (+32 more)

### Community 101 - "test_exact.py"
Cohesion: 0.12
Nodes (13): Task 1: Каркас, характер и разбор ответа, Mood, Reaction, golden_path(), test_equal_priority_replaces_and_expired_is_replaced_by_anything(), test_eye_matches_golden(), test_reaction_ends_exactly_on_time(), test_sleepy_and_asleep_exactly_at_limits() (+5 more)

### Community 102 - "VL53L4CD"
Cohesion: 0.29
Nodes (4): sensors(), test_vl53l4cd_init_measure_and_new_address(), test_ready_follows_interrupt_polarity(), VL53L4CD

### Community 103 - "harvey_pybullet.py"
Cohesion: 0.25
Nodes (7): inertial(), PB, stand(), urdf(), walk(), Сверка во втором движке PyBullet, requirements-extra.txt (pybullet ≥3.2.6)

### Community 104 - "pathlib"
Cohesion: 0.16
Nodes (13): allowed_hosts_for(), get_or_create_token(), hostname_lan_address(), is_routable(), lan_address(), main(), open_panel(), panel_query() (+5 more)

### Community 106 - "export_robot.py"
Cohesion: 0.19
Nodes (12): Мягкий вариант: графитовый скруглённый панцирь (soft_cover), claws(), coxa_servo_split(), frame(), leg_servo_split(), legs(), robot(), s15_split() (+4 more)

### Community 108 - "harvey_eye_parts.py"
Cohesion: 0.16
Nodes (12): back_cover(), bumper(), display(), eye_center(), horn_adapter(), housing(), housing_radius(), housing_x() (+4 more)

### Community 109 - "harvey_tail_parts.py"
Cohesion: 0.12
Nodes (12): arm_plate(), base(), cup(), cup_holder(), elbow_sleeve(), forearm(), j2_cols(), link_parts() (+4 more)

### Community 113 - "mini_brain.py"
Cohesion: 0.07
Nodes (21): brain_command(), brain_dir(), _find_dir(), main(), parse_args(), run_loop(), running(), shutdown() (+13 more)

### Community 114 - "First Make it Work"
Cohesion: 0.07
Nodes (29): Architecture, Attack the Premise, Boundary Discipline, Build the Lever, Commit and Push, Crapper, Dryer, First Make it Work (+21 more)

### Community 115 - "HeadFrames"
Cohesion: 0.21
Nodes (6): HeadFrames, FakeMedia, jpeg(), test_head_frame_is_used_while_fresh(), test_head_frame_older_than_a_second_is_ignored(), test_no_head_frame_and_junk_frame_give_none()

### Community 116 - "harvey_tail.py"
Cohesion: 0.19
Nodes (11): build_tail(), legs_push(), rel(), T, tail_ik(), tail_move(), test_handover(), test_pick_place() (+3 more)

### Community 117 - "RemoteSpeaker"
Cohesion: 0.10
Nodes (14): Ветки, Карта проекта (graphify), Качество кода (ub-mode + superpowers), Ключевые решения, Правила работы, Разработка в облаке, Структура папки, Текущий этап (+6 more)

### Community 118 - "mini_objects.py"
Cohesion: 0.26
Nodes (6): assets(), bodies(), _hex_mesh(), _hex_ring(), _hex_tip_mesh(), _mesh()

### Community 119 - "Clock"
Cohesion: 0.14
Nodes (11): Clock, run_clocked(), input_fn(), test_clock_question_does_not_use_llm(), test_home_option_and_env(), test_llm_gets_memory_about(), fake_chat(), test_memory_survives_restart_and_feeds_llm() (+3 more)

### Community 120 - "sys"
Cohesion: 0.20
Nodes (3): selftest(), test_keysyms_elsewhere(), test_windows_keycodes_do_not_depend_on_layout()

### Community 122 - "стенд привода/tests/conftest.py"
Cohesion: 0.10
Nodes (8): FakeLegBus, FakeServo, Profile, bench(), bus(), calibrated(), in_tmp(), leg()

### Community 123 - "Memory"
Cohesion: 0.11
Nodes (16): Global Constraints, Review Focus, Task 1: Числа и время, Task 2: Помощник и память, Task 3: Подключение к диалогу, LLM и запуску, Харви-помощник: время, таймеры, напоминания, память — план реализации, _is_timer(), Memory (+8 more)

### Community 124 - "test_server.py"
Cohesion: 0.19
Nodes (13): HeadServer, _both_directions(), connect(), disconnect(), _head_dir(), _reconnect(), run_with_server(), main() (+5 more)

### Community 125 - "parametrize"
Cohesion: 0.22
Nodes (9): beacon_at(), f(), test_home_centering_cancels_the_beacon_delay(), test_home_turns_to_face_the_beacon(), test_old_goals_still_start_as_before(), test_turn_170_and_minus_170_take_the_short_way_not_340_degrees(), test_turn_angle_is_normalised_to_the_short_way(), test_turn_reaches_the_angle_by_the_gyro_and_goes_idle() (+1 more)

### Community 126 - "scenario"
Cohesion: 0.22
Nodes (15): test_bad_control_values_are_ignored(), scenario(), test_cut_in_the_middle_of_a_frame_reconnects(), scenario(), test_garbage_closes_the_connection_and_it_comes_back(), scenario(), scenario(), test_muted_mic_sends_nothing_but_keeps_reading() (+7 more)

### Community 127 - "Харви — детали стенда одной ноги (PDF)"
Cohesion: 0.05
Nodes (52): Feetech — таблица регистров (конвертирована), Блокировка записи EPROM (адрес 48), Защита от перегрузки (регистры 37–39: момент, время, порог 80%), Максимальный момент (адрес 16), Включение момента (адрес 40), Регистр ID (адрес 5; 254 — широковещательный), Регистр скорости шины (адрес 6; 0 = 1 Мбит/с), Цель: позиция, время, скорость (адреса 42–46) (+44 more)

### Community 128 - "«Большой мозг» Харви на ПК"
Cohesion: 0.15
Nodes (10): «Большой мозг» Харви на ПК, Голос (этап B), Запуск, Звук и картинка головы (`--head-audio`), Модель по умолчанию, Память, Протокол с головой, Тесты (+2 more)

### Community 129 - "MicListener"
Cohesion: 0.14
Nodes (6): MicListener, texts(), FakeVAD, test_mic_listener_drops_blocks_while_paused_and_marks_resume(), test_mic_listener_skips_empty_text(), test_mic_listener_yields_text_for_vad_segment_and_stops_on_close()

### Community 130 - "Spk"
Cohesion: 0.10
Nodes (8): ListListener, FakeMediaServer, run_voice(), Spk, test_head_audio_waits_for_the_head_and_says_so_once(), test_head_audio_with_the_head_already_connected_does_not_wait(), test_mic_mode_listens_prints_and_speaks(), test_without_the_model_default_vision_is_switched_off_with_a_message()

### Community 132 - "test_brain_sim.py"
Cohesion: 0.13
Nodes (14): make_robot(), Session, make_session(), run_until(), ScriptedBrain, test_brain_going_down_mid_way_does_not_stop_the_walk(), test_emote_shows_in_events(), test_fast_never_sleeps() (+6 more)

### Community 134 - "Мозг ведёт Харви в симуляции — план реализации"
Cohesion: 0.18
Nodes (7): Global Constraints, Review Focus, Task 1: ThreadedBrain, Task 2: Живая сцена и цикл, Task 3: Запуск, окно, мозг в своём окне, Мозг ведёт Харви в симуляции — план реализации, FakePopen

### Community 136 - "compat.py"
Cohesion: 0.06
Nodes (23): BMI270, init_chunks(), s16(), const(), sleep_ms(), build(), imu(), run() (+15 more)

### Community 137 - "test_assistant.py"
Cohesion: 0.26
Nodes (23): at(), make(), reload(), say(), test_cancel_all(), test_cancel_nearest_and_says_what_remains(), test_cancel_two_timers_names_the_remaining(), test_how_much_left() (+15 more)

### Community 138 - "FakeMicSD"
Cohesion: 0.20
Nodes (3): FakeMicSD, FakeSD, FakeStream

### Community 139 - "leg_check.py"
Cohesion: 0.21
Nodes (5): coxa_servo(), ik(), links(), plates(), servo()

### Community 140 - "Сборка кисти (рендер, 4 вида)"
Cohesion: 0.31
Nodes (11): Рендер стенда кисти клешни: стойка запястья, ладонь, два пальца с накладками, Подвижный и неподвижный пальцы с чёрными рифлёными накладками TPU, Стойка запястья — серое основание с косынкой и 4 отверстиями под винты, Сборка кисти (рендер, 4 вида), Feetech STS3032-C036, Подвижная верхняя челюсть, Ладонь кисти, Неподвижный нижний палец (изгиб 30° вниз) (+3 more)

### Community 142 - "FE-URT-1 — адаптер шины (таблица, конвертирована)"
Cohesion: 0.21
Nodes (12): Приводы — шинные Feetech STS (STS3215 C018 на ногах, STS3032 на кистях), FE-URT-1 — адаптер шины (таблица, конвертирована), FE-URT-1 — USB → TTL/RS485 программатор шины Feetech, Аппаратное автоматическое переключение направления полудуплекса, Драйвер CH340C, Порты SMS (RS485, 5264-4AW) и SCS (TTL, 5264-3AW), 28 × STS3032 (ноги 6 × 3, клешни 2 × 4, глаза 2), Feetech STS3032 (6 В, 4,5 кг·см) (+4 more)

### Community 143 - "BoundaryTest"
Cohesion: 0.15
Nodes (10): require(), valid_quantity(), valid_revision(), validate_print(), validate_purchase(), validate_purchase_numbers(), validate_purchase_text(), validate_stage() (+2 more)

### Community 144 - "Review Focus"
Cohesion: 0.25
Nodes (7): Review Focus, Task 2: имитации датчиков и шин для настоящего `Spine`, Task 3: робот в симуляции целиком, Task 5: сценарии с нормами, Task 6: документы и проверка качества, Итог выполнения (03.11.2026) — что пошло не по плану, Поведение «Компакт мини» в симуляции по своим датчикам — план

### Community 145 - "APIError"
Cohesion: 0.21
Nodes (4): APIError, invalid_constant(), PanelHandler, unique_object()

### Community 146 - "sts.py"
Cohesion: 0.10
Nodes (19): BusError, checksum(), le16(), make_packet(), parse_status(), SerialBus, test_scan_survives_a_servo_that_does_not_answer_model(), no_answer() (+11 more)

### Community 147 - "split_wake"
Cohesion: 0.27
Nodes (9): _is_name(), normalize(), sound_key(), split_wake(), test_name_by_sound(), test_normalize(), test_not_the_name(), test_sound_key() (+1 more)

### Community 148 - "__main__.py"
Cohesion: 0.13
Nodes (14): deliver(), greeting(), present(), read_lines(), read_speech(), run(), shut_down(), start_background() (+6 more)

### Community 149 - "WebcamFrames"
Cohesion: 0.24
Nodes (3): WebcamFrames, FakeCapture, test_webcam_frames_read_and_release_through_the_injected_capture()

### Community 151 - "cv2"
Cohesion: 0.21
Nodes (10): decode(), FaceFinder, picture(), test_decode_grey_jpeg(), test_decode_junk_is_none(), test_faces_come_largest_first(), test_finds_the_one_face_in_messi(), test_grey_frame_works_like_colour_and_finder_is_reusable_across_sizes() (+2 more)

### Community 152 - "Sight"
Cohesion: 0.25
Nodes (3): build_sight(), VisionError, Sight

### Community 154 - "test_vision.py"
Cohesion: 0.14
Nodes (23): face(), FakeFinder, FakeFrames, Seen, test_azimuth_matches_pinhole_geometry(), test_bearing_follows_the_face_side(), test_center_of_frame_is_straight_ahead(), test_face_above_centre_has_positive_elevation_and_left_positive_azimuth() (+15 more)

### Community 155 - "check.py"
Cohesion: 0.19
Nodes (11): camera_found(), cards(), has_spi(), main(), _mark(), _output(), parse_env(), _sound() (+3 more)

### Community 156 - "Rework2Test"
Cohesion: 0.17
Nodes (3): create_server(), PanelServer, Rework2Test

### Community 157 - "check_dock"
Cohesion: 0.11
Nodes (14): check_dock(), dock_cover(), dock_pad(), dock_pogo(), dock_tower(), leg_pose_for_drop(), Выводы Pi Zero 2 W (предварительно), Выводы RP2350-Zero (предварительно) (+6 more)

### Community 159 - "Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)"
Cohesion: 0.33
Nodes (6): Компоновка v2, вид сверху (поза «стоит, клешни поджаты»), Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм), Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°, Плечи клешней спереди (x≈105, y≈±30 мм), Хвост позади рамы (x≈−80 мм), Электроника в центре рамы (жёлтые блоки)

### Community 161 - "from_env"
Cohesion: 0.20
Nodes (6): from_env(), test_empty_env_gives_defaults(), test_empty_values_ignored(), test_env_overrides_brain(), test_env_overrides_media_port(), test_env_overrides_spine_and_alsa()

### Community 167 - "ImuEvents"
Cohesion: 0.20
Nodes (8): ImuEvents, magnitude(), tilt(), test_magnitude(), test_thresholds_are_strict(), test_freefall_needs_30_ms(), test_shock_and_tip(), test_tilt()

### Community 170 - "Печать: этап 1 — одна нога на стенд"
Cohesion: 0.29
Nodes (6): Дальше, Крепёж (нога + стенд), Настройки печати, Печать: этап 1 — одна нога на стенд, Примерка (на настоящем приводе), Файлы (5 штук, ~25 г, ~1,5–2 ч)

### Community 175 - "test_dock_tag.py"
Cohesion: 0.13
Nodes (15): Global Constraints, Tasks, Домой без ПК и в темноте — план, Итог выполнения (03.11.2026), camera_matrix(), detect(), locate(), render() (+7 more)

### Community 176 - "Waveshare Bus Servo Adapter (A) — проверенные сведения"
Cohesion: 0.50
Nodes (3): UART, Waveshare Bus Servo Adapter (A) — проверенные сведения, Питание — почему STS3032 пока не включаем

## Ambiguous Edges - Review These
- `Таблица регистров SCS15 (прошивка SCServo1.1)` → `Шинный протокол Feetech STS (TTL, обратная связь по положению, нагрузке, температуре)`  [AMBIGUOUS]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md · relation: conceptually_related_to
- `Таблица регистров SCS15 (прошивка SCServo1.1)` → `Нужна именно версия C018 (не C001 / C044 / C046), STS, а не SCS`  [AMBIGUOUS]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md · relation: conceptually_related_to
- `Рычаг-качалка 25 мм (grip_lever)` → `Сервопривод Feetech STS3032-C036`  [AMBIGUOUS]
  модели/стенд кисти/детали кисти.png · relation: conceptually_related_to
- `Связь AI HAT+ по PCIe Gen 3` → `PCIe 2.0 x1 у Raspberry Pi 5`  [AMBIGUOUS]
  документы/AI HAT+ — краткое описание.pdf · relation: conceptually_related_to

## Knowledge Gaps
- **80 isolated node(s):** `requirements-extra.txt (pybullet ≥3.2.6)`, `Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм)`, `Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°`, `Плечи клешней спереди (x≈105, y≈±30 мм)`, `Хвост позади рамы (x≈−80 мм)` (+75 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1426 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `Pico 2 — шина приводов (README)` (2× useful, score=0.828834623)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bench` connect `Bench` to `test_leg.py`, `test_bench.py`, `bench.py`, `Leg`, `стенд привода/tests/conftest.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **What connects `requirements-extra.txt (pybullet ≥3.2.6)`, `Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм)`, `Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°` to the rest of the system?**
  _80 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Teleop` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Why does `Харви — стенд привода и ноги (README)` connect `Харви — этап 1: покупки и стенд одной ноги` to `Журнал решений`, `Документы — даташиты и PDF`, `Харви — главная заметка`, `render_desk.py`, `bench.py`, `sts.py`, `test_report.py`, `Харви — детали стенда одной ноги (PDF)`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `boxr` be split into smaller, more focused modules?**
  _Cohesion score 0.09371980676328502 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Шинный протокол Feetech STS (TTL, обратная связь по положению, нагрузке, температуре)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Нужна именно версия C018 (не C001 / C044 / C046), STS, а не SCS`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._