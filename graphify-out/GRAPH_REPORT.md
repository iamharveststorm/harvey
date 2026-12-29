# Graph Report - Harvey  (2026-11-05)

## Corpus Check
- 219 files · ~2,748,375 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 246 file(s) not represented in the graph (top: .stl 222, .bat 10, (none) 3)

## Summary
- 4275 nodes · 9842 edges · 175 communities (143 shown, 32 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1123 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b1d50b9f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Teleop
- run_gui
- test_main.py
- harvey_hand_parts.py
- harvey_drawings.py
- harvey_mini.py
- harvey_body_parts.py
- Журнал решений
- test_speech.py
- Харви — главная заметка
- test_spine.py
- harvey_layout.py
- harvey_leg_parts.py
- harvey_sim.py
- BMI270
- harvey_mini_parts.py
- Харви 1.0 — питание и проводка
- sts_bus.py
- Leg
- reply.py
- test_body.py
- calibrate.py
- Bench
- SpeakerStream
- leg_assembly
- Behavior
- SerialBus
- harvey_terrain.py
- test_bench_pc.py
- report.py
- RemoteMicListener
- numbers.py
- Харви — этап 1: покупки и стенд одной ноги
- test_head.py
- get_models.py
- mujoco
- Reply
- bench.py
- Комплектация «Компакт мини» — что купить и что напечатать
- render_desk.py
- test_station.py
- test_bench.py
- quick_reply
- Terrain
- Dialog
- test_logic.py
- test_media_server.py
- FakeBus
- math
- numpy
- test_eyes.py
- PhotoView
- struct
- test_selftest.py
- mini_behave.py
- ThreadedBrain
- check.py
- LegGeometry
- pytest
- test_exact.py
- harvey_head/main.py
- os
- test_gait.py
- MediaServer
- test_drivers.py
- MediaLink
- test_leg.py
- MiniTeleop
- MicRig
- FakeServer
- mini_robot.py
- media_link.py
- Raspberry Pi AI HAT+ (13/26 TOPS)
- test_deploy.py
- Компакт мини — симуляция (README)
- provision.py
- fixed_parts
- test_provision.py
- run_bench_linux.sh
- FakeI2C
- vision.py
- Audio
- Head
- OllamaChat
- BrainLink
- claw_assembly
- Spine
- Calibration
- SimRobot
- boxr
- RP2350-Zero — «спинной мозг» «Компакт мини»
- main
- harvey_grasp.py
- run_test
- encode
- HalfDuplexSpeaker
- make_wiring.py
- клешни/export_render_parts.py
- test_dock_tag.py
- FakeFs
- test_head_parts.py
- VL53L4CD
- harvey_pybullet.py
- Харви «Компакт мини»
- export_robot.py
- run_grip_test
- harvey_eye_parts.py
- harvey_tail_parts.py
- AdaptiveGait
- mini_brain.py
- Харви — детали стенда одной ноги (PDF)
- test_vision.py
- harvey_tail.py
- RemoteSpeaker
- disk_on_horn
- Clock
- RetryLink
- harvey_brain/protocol.py
- FakeServo
- test_assistant.py
- test_server.py
- test_sensors.py
- test_media_link.py
- Feetech — таблица регистров (конвертирована)
- «Большой мозг» Харви на ПК
- MicListener
- ListListener
- .__init__
- test_brain_sim.py
- RemoteTeleop
- Review Focus
- FakePC
- compat.py
- Review Focus
- SimBus
- leg_check.py
- FakeBrain
- VideoPump
- FE-URT-1 — адаптер шины (таблица, конвертирована)
- test_teleop.py
- test_calibrate.py
- pathlib
- NoCamera
- split_wake
- __main__.py
- build_sight
- cv2
- Sight
- SpineLink
- face
- test_report.py
- check
- Схемы «Компакт мини»: проводка, токи, шина приводов
- GC9D01
- direction
- code_of
- FifoSM
- Session
- SimTof
- test_brain_link.py
- ServerThread
- _child
- Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)
- Port
- soft_cover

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
- `Регистр ID (адрес 5; 254 — широковещательный)` --semantically_similar_to--> `Регистр ID (адрес 5) и блокировка EPROM`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `Встроенная защита STS3215 (70 °C, 2 А / 2 с, 4–14 В)` --semantically_similar_to--> `Защиты STS3215: перегрузка, ток >2 А, напряжение 4–14 В, 70 °C`  [INFERRED] [semantically similar]
  заметки/Питание и проводка.md → документы/STS3215-C018 — даташит Feetech (12 В).pdf
- `Цель: позиция, время, скорость (адреса 42–46)` --semantically_similar_to--> `Регистр цели 0x2A: позиция, время, скорость (6 байт)`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `Global Constraints` --references--> `Dialog`  [INFERRED]
  docs/superpowers/plans/2026-11-05-brain-assistant.md → код/мозг/harvey_brain/dialog.py
- `Task 1: ThreadedBrain` --references--> `HeadServer`  [INFERRED]
  docs/superpowers/plans/2026-11-05-brain-sim.md → код/мозг/harvey_brain/server.py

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

## Communities (175 total, 32 thin omitted)

### Community 0 - "Teleop"
Cohesion: 0.06
Nodes (18): currents(), run(), KeyReader, run_gui(), act(), close(), keyname(), norm() (+10 more)

### Community 1 - "run_gui"
Cohesion: 0.16
Nodes (8): keyname(), RemoteMini, run_gui(), close(), press(), release(), tick(), toggle_view()

### Community 2 - "test_main.py"
Cohesion: 0.18
Nodes (18): build_parser(), build_voice(), wants_models(), run(), test_build_voice_head_audio_uses_remote_listener_and_speaker(), test_build_voice_mic_wraps_speaker_half_duplex(), test_build_voice_text_only_loads_nothing(), test_build_voice_voice_only_has_plain_speaker() (+10 more)

### Community 3 - "harvey_hand_parts.py"
Cohesion: 0.08
Nodes (36): assembly(), box(), check(), cyl(), finger_bar(), grip_lever(), horn_disk(), jaw() (+28 more)

### Community 4 - "harvey_drawings.py"
Cohesion: 0.09
Nodes (29): box(), build(), cut(), cylx(), cyly(), cylz(), dim_circle(), dim_pts() (+21 more)

### Community 5 - "harvey_mini.py"
Cohesion: 0.05
Nodes (56): Task 1: общая походка по команде скорости и стол с краями, arm_fk(), arm_ik(), build_xml(), claw_ok(), contact_force(), dock_xml(), feet_q() (+48 more)

### Community 6 - "harvey_body_parts.py"
Cohesion: 0.09
Nodes (16): belly(), camera_mount(), claw_base_world(), deck(), edge_sensors(), eye_mount(), frame_parts(), leg_post() (+8 more)

### Community 7 - "Журнал решений"
Cohesion: 0.05
Nodes (14): Ветки kompakt (v2-kompakt) и kompakt-mini, README папки проекта Харви, Obsidian-хранилище на всю папку harvey, Окружения Python в C:\venvs (harvey, harvey-bench, harvey-cad), Онлайн-версии документов (артефакты claude.ai), Версии: kompakt «Компакт» и kompakt-mini «Компакт мини», Сейчас: этап 1 — для мини всё заказано, детали 19–31 октября 2026, Планка-фиксатор привода бедра (harvey_coxa_strap.stl) (+6 more)

### Community 8 - "test_speech.py"
Cohesion: 0.07
Nodes (31): input_rate(), make_vad(), model_paths(), ModelPaths, ModelsPathError, PiperSpeaker, PrintSpeaker, queue_blocks() (+23 more)

### Community 9 - "Харви — главная заметка"
Cohesion: 0.08
Nodes (40): Харви — галерея, Компоновка v2 — вид сверху (цвета по узлам), Режим «фото» (Filament PBR): песок со следами, галька, трава, Рендеры «Компакт мини» на столе 1 : 1 (Blender, Cycles), Рендеры на столе: открытая рама и мягкий кожух, Чертежи ГОСТ: ХАРВИ.01.001 Рычаг 100 мм, ХАРВИ.02.002 Ладонь кисти, Харви «Компакт» — сборка в Onshape и физическая проверка, Variable Studio «Параметры» (#coxa, #femur, #tibia, #body_*) (+32 more)

### Community 10 - "test_spine.py"
Cohesion: 0.08
Nodes (30): FakeBus, FakePort, Beacon, Clock, Imu, Ina, make(), step() (+22 more)

### Community 11 - "harvey_layout.py"
Cohesion: 0.11
Nodes (14): check(), claw(), claw_ok(), claw_parts_chassis(), eye(), eye_ok(), flat(), inter() (+6 more)

### Community 12 - "harvey_leg_parts.py"
Cohesion: 0.15
Nodes (13): box(), coxa_bracket(), cradle(), cyl(), femur_plate(), flange_cut(), foot(), knee_sleeve() (+5 more)

### Community 13 - "harvey_sim.py"
Cohesion: 0.10
Nodes (20): Связь с Pi, arm_ik(), arm_xml(), build_xml(), eye_xml(), ik(), neutral(), pose_targets() (+12 more)

### Community 14 - "BMI270"
Cohesion: 0.06
Nodes (16): BMI270, init_chunks(), s16(), build(), imu(), run(), try_make(), UsbPort (+8 more)

### Community 15 - "harvey_mini_parts.py"
Cohesion: 0.08
Nodes (25): coxa_servo_leg(), display(), dock_cover(), dock_pad(), elbow_servo_up(), export_head(), export_sim(), put() (+17 more)

### Community 16 - "Харви 1.0 — питание и проводка"
Cohesion: 0.04
Nodes (68): CLAUDE.md — контекст проекта Харви, Pi 5 + AI HAT+ («голова») и Pico 2 («спинной мозг»), Приводы — шинные Feetech STS (STS3215 C018 на ногах, STS3032 на кистях), Структура папки проекта (заметки, визуализация, модели, документы, фото, код), 28 × STS3032 (ноги 6 × 3, клешни 2 × 4, глаза 2), Pi Zero 2 W + RP2350-Zero («спинной мозг»), Питание мини: 2 × 18650 (2S, ~22 Вт·ч), DC-DC 6 В 6 А, Без ПК — «сонный питомец»: ходит, не падает, эмоции, сам заряжается (+60 more)

### Community 17 - "sts_bus.py"
Cohesion: 0.14
Nodes (10): run(), main(), Bus, BusError, checksum(), find_status(), le16(), make_packet() (+2 more)

### Community 18 - "Leg"
Cohesion: 0.10
Nodes (3): clamp(), Leg, test_center_all_with_empty_bus_records_nothing()

### Community 19 - "reply.py"
Cohesion: 0.10
Nodes (23): Review Focus, Task 1: Каркас, характер и разбор ответа, Task 2: Слово пробуждения и быстрые команды, Task 3: LLM через Ollama, Task 4: Сервер для головы, Task 6 (этап B, после разрешения на загрузки): голос, post_json(), _json_object() (+15 more)

### Community 20 - "test_body.py"
Cohesion: 0.16
Nodes (18): DockCamera, make(), run(), Spine, tel(), test_a_goal_turns_into_walking_commands(), test_body_passes_goal_data_to_the_behaviour(), test_dock_camera_finds_the_tag_a_few_times_a_second() (+10 more)

### Community 21 - "calibrate.py"
Cohesion: 0.16
Nodes (8): compute(), load_pose(), main(), pose_a(), read_positions(), run(), wrap(), test_without_a_spine_nothing_is_saved()

### Community 22 - "Bench"
Cohesion: 0.07
Nodes (10): Bench, compact_actions(), Servo, State, to_signed(), u16(), test_fake_bus_set_id_and_move(), test_set_middle_makes_position_2048() (+2 more)

### Community 23 - "SpeakerStream"
Cohesion: 0.22
Nodes (11): SpeakerStream, fake_popen(), pcm(), scenario(), scenario(), scenario(), scenario(), scenario() (+3 more)

### Community 24 - "leg_assembly"
Cohesion: 0.09
Nodes (18): calib_feet(), calib_jig(), calib_zj(), check(), check_calib(), check_dock(), check_stand(), claw_ok() (+10 more)

### Community 25 - "Behavior"
Cohesion: 0.06
Nodes (4): away_from(), Behavior, clip(), short_way()

### Community 26 - "SerialBus"
Cohesion: 0.19
Nodes (5): BusError, le16(), SerialBus, test_scan_survives_a_servo_that_does_not_answer_model(), no_answer()

### Community 27 - "harvey_terrain.py"
Cohesion: 0.04
Nodes (40): world_model(), main(), world_model(), Скриншот: протирка салфеткой (мини), Протирка стола салфеткой (мини), grass_assets(), grass_geoms(), sand_heights() (+32 more)

### Community 28 - "test_bench_pc.py"
Cohesion: 0.10
Nodes (20): board_files(), _collect(), _detail(), find_port(), link_check(), link_report(), main(), mpremote() (+12 more)

### Community 29 - "report.py"
Cohesion: 0.17
Nodes (5): _header(), _log_sheet(), _results_sheet(), verdict_fill(), write()

### Community 30 - "RemoteMicListener"
Cohesion: 0.13
Nodes (12): RemoteMicListener, FakeASR, FakeMedia, FakeVAD, pcm_frame(), test_remote_mic_blocks_are_float32_scaled(), test_remote_mic_drops_audio_while_head_speaks_and_marks_the_end(), test_remote_mic_listener_hears_home_command_through_the_real_media_link() (+4 more)

### Community 31 - "numbers.py"
Cohesion: 0.09
Nodes (28): _after_span(), _clock_at(), _component(), _day_part(), _next_moment(), parse_clock(), parse_duration(), parse_number() (+20 more)

### Community 32 - "Харви — этап 1: покупки и стенд одной ноги"
Cohesion: 0.17
Nodes (15): Первые тесты мини: 4 × STS3032, URT-1, стенд одной ноги (~25 г печати), Харви — этап 1: покупки и стенд одной ноги, Архив Harvey_leg_CAD.zip (детали стенда ноги), Библиотека Feetech на Python (стенд с ноутбука), Замер люфта лазерной указкой (1° ≈ 17 мм на 1 м), Замер момента: рычаг 100 мм на кухонные весы, Лабораторный блок питания с ограничением тока, Назначение ID приводов: 1–3 нога, 21–22 кисть (+7 more)

### Community 33 - "test_head.py"
Cohesion: 0.14
Nodes (12): backoff(), Brain, Display, head(), Spine, test_backoff_caps_at_30_seconds(), test_brain_commands(), test_hold_from_touch_tick() (+4 more)

### Community 34 - "get_models.py"
Cohesion: 0.16
Nodes (12): Asset, fetch(), main(), plan(), Resp, test_destinations_are_inside_models_dir(), test_fetch_rejects_a_tiny_file_as_an_lfs_pointer(), test_fetch_saves_yunet_into_the_vision_folder() (+4 more)

### Community 35 - "mujoco"
Cohesion: 0.12
Nodes (20): place(), eye_force(), trial(), edge_sensor(), feet_x(), sc_battery(), sc_edge(), sc_failure() (+12 more)

### Community 36 - "Reply"
Cohesion: 0.11
Nodes (9): Assistant, _at_span(), _clock_text(), _is_timer(), _lower_first(), _re(), quoted(), with_verb() (+1 more)

### Community 37 - "bench.py"
Cohesion: 0.10
Nodes (17): main(), mini_actions(), whole_leg(), open_bench(), parse_args(), release(), run_menu(), Session (+9 more)

### Community 38 - "Комплектация «Компакт мини» — что купить и что напечатать"
Cohesion: 0.07
Nodes (40): STS3032-C036 — даташит Feetech (6 В), STS3215-C018 — даташит Feetech (12 В), Документы — даташиты и PDF, FE-URT-1 — адаптер шины (xlsx), Feetech — таблица регистров (xlsx), Комплектация «Компакт мини» — что купить и что напечатать, 3D-печать мини: 41 деталь, ≈ 157 г (PLA / PETG / TPU), Размеры horn_top (4,8 мм) и shaft_from_end (5,7 мм) — измерить до печати (+32 more)

### Community 39 - "render_desk.py"
Cohesion: 0.07
Nodes (34): v2 «Компакт» (метка v2-kompakt, ветка kompakt), сохранена 16.10.2026, Круглые дисплеи-глаза GC9A01 1,28″, Версия корпуса «Компакт», Две мощные многосуставные клешни, Глаза на стебельках с магнитной муфтой, Клешня с пятью суставами (звенья 54 / 60 / ≈43 мм), Панцирь 150 × 140 × 70 мм и поднос на спине 87 × 105 мм, Управление мини с клавиатуры (harvey_mini_teleop.py, run_mini_windows.bat): Filament PBR, физика в отдельном процессе (+26 more)

### Community 40 - "test_station.py"
Cohesion: 0.15
Nodes (8): main(), run(), Led, test_carrier_is_38_khz_at_a_third(), test_left_and_right_take_turns_with_their_own_burst_length(), test_never_both_leds_at_once(), test_tsop382_limits(), timeline()

### Community 41 - "test_bench.py"
Cohesion: 0.04
Nodes (71): heat_abort(), heat_ok(), measure_servo(), scaled_lsb(), scan_note(), answer(), result(), big() (+63 more)

### Community 42 - "quick_reply"
Cohesion: 0.17
Nodes (11): _has(), quick_reply(), wants_action(), test_command_inside_word_is_not_command(), test_cue_inside_word_is_not_action(), test_goals(), test_no_action_wanted(), test_no_command() (+3 more)

### Community 44 - "Dialog"
Cohesion: 0.17
Nodes (25): Dialog, FakeLLM, FakeWatcher, GoalLLM, helper(), test_action_request_keeps_goal(), test_assistant_answers_without_llm(), test_awake_window_boundary() (+17 more)

### Community 45 - "test_logic.py"
Cohesion: 0.10
Nodes (19): baseline(), EdgeArray, is_edge(), ImuEvents, magnitude(), tilt(), test_magnitude(), test_thresholds_are_strict() (+11 more)

### Community 46 - "test_media_server.py"
Cohesion: 0.15
Nodes (27): connect(), disconnect(), FakeProc, run_with_server(), Sink, test_a_new_head_replaces_the_old_one_and_bad_control_is_ignored(), scenario(), test_audio_from_the_head_lands_in_the_queue() (+19 more)

### Community 47 - "FakeBus"
Cohesion: 0.09
Nodes (9): FakeUart, FakeBus, FakeLegBus, Режим без железа (SIM): имитация привода, bench(), bus(), calibrated(), in_tmp() (+1 more)

### Community 48 - "math"
Cohesion: 0.07
Nodes (19): yaw_of(), assets(), bodies(), _hex_mesh(), _hex_ring(), _hex_tip_mesh(), _mesh(), shared() (+11 more)

### Community 49 - "numpy"
Cohesion: 0.07
Nodes (21): _body_ray(), _first_body(), _in_frame(), irradiance(), leds_world(), _ray(), receiver_sees(), receivers() (+13 more)

### Community 50 - "test_eyes.py"
Cohesion: 0.09
Nodes (25): Animator, blend(), lerp(), _lids(), Look, render(), to_rgb565(), animation() (+17 more)

### Community 52 - "struct"
Cohesion: 0.12
Nodes (19): FrameReader, pump_out(), MediaError, pack(), speech_frames(), stereo32_to_mono16(), scenario(), scenario() (+11 more)

### Community 53 - "test_selftest.py"
Cohesion: 0.06
Nodes (26): Beacon, sleep_us(), ticks_us(), beacon_loopback(), emit(), emulate_tsop(), loop_time(), _NullPort (+18 more)

### Community 54 - "mini_behave.py"
Cohesion: 0.13
Nodes (19): all_scenarios(), hand_dist_mm(), miss_mm(), run(), scenario_behind_station(), scenario_hand(), scenario_hand_beyond_edge(), scenario_home() (+11 more)

### Community 55 - "ThreadedBrain"
Cohesion: 0.27
Nodes (3): ThreadedBrain, pair(), test_without_server_is_quiet_and_closes_fast()

### Community 56 - "check.py"
Cohesion: 0.06
Nodes (34): from_env(), brain_reachable(), camera_found(), cards(), has_spi(), main(), _mark(), _output() (+26 more)

### Community 58 - "pytest"
Cohesion: 0.06
Nodes (71): approach(), beacon_at(), f(), charged(), lie_down(), pad_then_tower(), Run, station() (+63 more)

### Community 59 - "test_exact.py"
Cohesion: 0.13
Nodes (10): TouchDetector, golden_path(), test_eye_matches_golden(), test_repeated_press_and_release_are_ignored(), test_stroke_window_is_inclusive(), test_tap_and_hold_limits_are_inclusive(), test_two_fingers_are_not_a_tap(), test_short_touch_is_tap_long_is_hold() (+2 more)

### Community 60 - "harvey_head/main.py"
Cohesion: 0.16
Nodes (5): picamera(), open_eyes(), hardware(), main(), NoSpine

### Community 61 - "os"
Cohesion: 0.07
Nodes (6): edge_seen(), Управление с клавиатуры и панель управления, run_linux.sh script, main(), add(), material()

### Community 62 - "test_gait.py"
Cohesion: 0.09
Nodes (18): foot_targets(), Gait, Geometry, leg_ik(), load(), neutral(), fk(), legs() (+10 more)

### Community 63 - "MediaServer"
Cohesion: 0.15
Nodes (5): pick_media(), MediaServer, main(), test_audio_queue_is_bounded_and_drops_the_oldest(), test_queue_type()

### Community 64 - "test_drivers.py"
Cohesion: 0.09
Nodes (15): calibration(), INA226, signed16(), ina(), FakeINA226, test_bmi270_loads_config_and_starts(), test_ina226_calibration_matches_datasheet_example(), test_ina226_configures_and_reads_battery() (+7 more)

### Community 65 - "MediaLink"
Cohesion: 0.18
Nodes (4): Task 2: Голова — MediaLink, микрофон, динамик, камера, MediaLink, test_audio_queue_keeps_only_the_last_50_frames(), test_video_queue_keeps_only_the_last_2_frames()

### Community 66 - "test_leg.py"
Cohesion: 0.04
Nodes (36): Task 1: vision.py, abort_reason(), direction(), gait_ok(), LegCal, middle_offset(), parse_grams(), stall_current() (+28 more)

### Community 68 - "MicRig"
Cohesion: 0.12
Nodes (8): popen(), FakeProc, MicRig, Sink, test_mic_backoff_resets_after_30_seconds_of_healthy_capture(), test_mic_close_during_backoff_starts_no_new_arecord(), test_mic_popen_failure_is_retried_with_backoff(), test_mic_restarts_arecord_after_eof_with_growing_backoff()

### Community 69 - "FakeServer"
Cohesion: 0.11
Nodes (16): FakeServer, FakeSight, run_vision(), settle(), SlowListener, Spk, test_eyes_follow_the_face_and_greeting_is_spoken_once(), test_greeting_uses_the_name_from_memory() (+8 more)

### Community 70 - "mini_robot.py"
Cohesion: 0.10
Nodes (5): Pin, Port, SimImu, SimIna, test_imu_at_rest_reads_one_g_up_and_no_rotation()

### Community 71 - "media_link.py"
Cohesion: 0.13
Nodes (6): build_media(), Media, play_cmd(), record_cmd(), test_build_media_wires_mic_speaker_and_pump_and_closes(), test_commands()

### Community 72 - "Raspberry Pi AI HAT+ (13/26 TOPS)"
Cohesion: 0.25
Nodes (9): AI HAT+ — краткое описание, Raspberry Pi AI HAT+ (13/26 TOPS), Ускоритель Hailo-8 / Hailo-8L (NPU), Связь AI HAT+ по PCIe Gen 3, Питание Pico 2: VSYS 1,8–5,5 В, SMPS RT6150, 3V3 ≤ 300 мА, Raspberry Pi 5 — краткое описание, PCIe 2.0 x1 у Raspberry Pi 5, Питание Pi 5: 5 В / 5 А через USB-C с PD (+1 more)

### Community 73 - "test_deploy.py"
Cohesion: 0.14
Nodes (18): default_brain(), files(), main(), make_tar(), repo_root(), ssh_commands(), rel(), test_default_brain_is_this_pc() (+10 more)

### Community 74 - "Компакт мини — симуляция (README)"
Cohesion: 0.10
Nodes (24): Зарядка мини: латунные пластины на брюхе + станция с AprilTag и ИК-маяком, Питание мини: 2 × 18650 (2S, ~22 Вт·ч), BMS 2S, IP2326, DC-DC 6 В ≥ 6 А и 5 В 3 А, Станция-«гнездо» мини: USB-C 5 В 3 А, ИК-маяк 940 нм / 38 кГц, метка AprilTag, Скриншот: вид глазами Харви (мини), Камера Module 3 Wide — вид глазами Харви (клавиша V), Скриншот: мини на столе среди предметов, Реквизит рабочего стола (ручки, карандаш, блокнот, кейс наушников, книга, лампа, ноутбук), Скриншот: приветствие правой клешнёй (мини) (+16 more)

### Community 75 - "provision.py"
Cohesion: 0.12
Nodes (13): _add_groups(), action(), _config_steps(), Fs, groups_to_add(), _last_section(), _missing_config(), plan() (+5 more)

### Community 76 - "fixed_parts"
Cohesion: 0.13
Nodes (12): chassis(), coxa_servos(), edge_sensors(), electronics(), eye_servo_body(), eye_servos(), fixed_parts(), ir_receivers() (+4 more)

### Community 77 - "test_provision.py"
Cohesion: 0.16
Nodes (18): edit_config(), env_text(), unit_text(), run_plan(), test_edit_config_adds_all_when_last_section_is_other(), test_edit_config_adds_block_at_the_end_under_all(), test_edit_config_all_lines_present_adds_nothing(), test_edit_config_commented_line_is_not_present() (+10 more)

### Community 79 - "FakeI2C"
Cohesion: 0.08
Nodes (12): i2c_scan(), FakeI2C, FakePin, FakeVL53L4CD, test_vl53l4cd_wrong_model_raises(), adafruit_range_config(), test_deadband_is_standing(), test_init_sets_continuous_mode_and_timing() (+4 more)

### Community 80 - "vision.py"
Cohesion: 0.12
Nodes (7): Face, gaze(), head_camera(), _unit(), Watcher, test_gaze_is_in_unit_square_with_eyes_convention(), test_head_camera_matches_dock_tag_for_any_frame_size()

### Community 81 - "Audio"
Cohesion: 0.27
Nodes (6): Global Constraints, Audio, play_cmd(), record_cmd(), test_audio_reports_failure(), test_audio_commands_and_amp_gating()

### Community 82 - "Head"
Cohesion: 0.15
Nodes (11): Global Constraints, Мозг ведёт Харви в симуляции — план реализации, Body, Head, run(), Проверка на ПК, test_head_passes_the_goal_from_the_pc_and_ticks_the_body(), test_head_turns_toward_the_person_on_the_brains_turn_message() (+3 more)

### Community 83 - "OllamaChat"
Cohesion: 0.15
Nodes (15): Global Constraints, Review Focus, Task 1: Числа и время, Task 3: Подключение к диалогу, LLM и запуску, Харви-помощник: время, таймеры, напоминания, память — план реализации, OllamaChat, Fake, system_messages() (+7 more)

### Community 84 - "BrainLink"
Cohesion: 0.15
Nodes (8): Global Constraints, «Большой мозг» на ПК: голос — план реализации, Решения, BrainLink, pump_out(), test_brain_connected_flag(), scenario(), test_brain_outbox_drops_oldest_when_full()

### Community 85 - "claw_assembly"
Cohesion: 0.24
Nodes (8): Global Constraints, check_beacon(), claw_assembly(), T_ay(), T_fore(), T_hand(), T_up(), ir_axis()

### Community 86 - "Spine"
Cohesion: 0.07
Nodes (26): Review Focus, Task 2: имитации датчиков и шин для настоящего `Spine`, Task 3: робот в симуляции целиком, Task 4: поведение (голова), Task 5: сценарии с нормами, Task 6: документы и проверка качества, Итог выполнения (03.11.2026) — что пошло не по плану, Поведение «Компакт мини» в симуляции по своим датчикам — план (+18 more)

### Community 87 - "Calibration"
Cohesion: 0.16
Nodes (6): Calibration, message(), test_identity_calibration_is_the_plain_mapping(), test_message_uses_the_calibration(), test_range_across_the_4095_edge_is_flagged(), test_reversed_servo_counts_the_other_way()

### Community 88 - "SimRobot"
Cohesion: 0.15
Nodes (12): SimRobot, drive(), test_calibration_gives_six_table_distances(), test_charging_needs_the_belly_on_the_contacts(), test_charging_only_when_each_contact_is_under_its_brass_plate(), lying(), test_lifted_robot_relaxes(), test_spine_forwards_walking() (+4 more)

### Community 90 - "boxr"
Cohesion: 0.07
Nodes (31): arm_plate(), base(), best_q(), elbow_sleeve(), finger_bar(), flange_plate_cut(), forearm(), hand() (+23 more)

### Community 91 - "RP2350-Zero — «спинной мозг» «Компакт мини»"
Cohesion: 0.15
Nodes (8): RP2350-Zero — «спинной мозг» «Компакт мини», Залить на плату, Проверить на стенде, Проверка на ПК, Стенд без приводов (Pico 2 H), Файлы, Что делает, HeadLink

### Community 92 - "main"
Cohesion: 0.12
Nodes (12): main(), warm_up(), FakeLLM, run_voice(), test_ctrl_c_ends(), test_explicit_vision_without_the_model_stops_with_exit_code_2(), test_head_event_is_spoken(), test_mic_mode_listens_prints_and_speaks() (+4 more)

### Community 93 - "harvey_grasp.py"
Cohesion: 0.21
Nodes (12): build(), build_cup(), finger_mid(), G, obj_forces(), path(), pen_test(), phone_test() (+4 more)

### Community 94 - "run_test"
Cohesion: 0.28
Nodes (3): run_test(), note(), pos()

### Community 95 - "encode"
Cohesion: 0.16
Nodes (12): test_brain_link_talks_both_ways_and_reconnects(), scenario(), serve(), decode(), encode(), joints(), LineReader, test_decode_needs_object_with_type() (+4 more)

### Community 96 - "HalfDuplexSpeaker"
Cohesion: 0.15
Nodes (5): HalfDuplexSpeaker, Log, test_half_duplex_pauses_waits_tail_then_resumes(), test_half_duplex_resumes_even_if_playback_fails(), Voice

### Community 97 - "make_wiring.py"
Cohesion: 0.15
Nodes (5): bus_buffer(), pi_sheet(), power_sheet(), render(), station_sheet()

### Community 98 - "клешни/export_render_parts.py"
Cohesion: 0.27
Nodes (8): pad_pair(), s15_case(), s15_metal(), s32_case(), s32_metal(), scene(), Рендер клешней на стендах (Blender), Многосуставная клешня: цепочка шинных приводов с печатными кронштейнами и вилкой-захватом

### Community 99 - "test_dock_tag.py"
Cohesion: 0.13
Nodes (16): Global Constraints, Tasks, Домой без ПК и в темноте — план, Итог выполнения (03.11.2026), camera_matrix(), detect(), locate(), where() (+8 more)

### Community 100 - "FakeFs"
Cohesion: 0.15
Nodes (13): home_of(), main(), _parse(), FakeFs, MissingGroupRunner, Runner, test_dry_run_does_not_touch_groups(), test_home_of_uses_system_home_or_default() (+5 more)

### Community 101 - "test_head_parts.py"
Cohesion: 0.09
Nodes (18): load_vendor_init(), Mood, Reaction, test_equal_priority_replaces_and_expired_is_replaced_by_anything(), test_reaction_ends_exactly_on_time(), test_sleepy_and_asleep_exactly_at_limits(), display(), FakeDC (+10 more)

### Community 102 - "VL53L4CD"
Cohesion: 0.29
Nodes (4): sensors(), test_vl53l4cd_init_measure_and_new_address(), test_ready_follows_interrupt_polarity(), VL53L4CD

### Community 103 - "harvey_pybullet.py"
Cohesion: 0.25
Nodes (7): inertial(), PB, stand(), urdf(), walk(), Сверка во втором движке PyBullet, requirements-extra.txt (pybullet ≥3.2.6)

### Community 104 - "Харви «Компакт мини»"
Cohesion: 0.12
Nodes (20): Харви «Компакт мини», Бюджет мини ≈ 115–158 тыс. ₽ (почти как «Компакт»), Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться, Масса мини 893 г (560 г — приводы); цель ≤ 0,8 кг не достигнута, Проверить на стенде до заказа 30 приводов: нагрев бедра, размеры, ток, дисплей, видео, CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни, Симуляция мини (harvey_mini.py): ходьба 6,2 см/с, ручка, салфетка, станция, Бюджет «Компакт» 107–179 тыс. ₽ (+12 more)

### Community 106 - "export_robot.py"
Cohesion: 0.19
Nodes (12): Мягкий вариант: графитовый скруглённый панцирь (soft_cover), claws(), coxa_servo_split(), eyes(), frame(), leg_servo_split(), legs(), robot() (+4 more)

### Community 108 - "harvey_eye_parts.py"
Cohesion: 0.16
Nodes (12): back_cover(), bumper(), display(), eye_center(), horn_adapter(), housing(), housing_radius(), housing_x() (+4 more)

### Community 109 - "harvey_tail_parts.py"
Cohesion: 0.15
Nodes (11): arm_plate(), base(), cup(), cup_holder(), elbow_sleeve(), forearm(), j2_cols(), link_parts() (+3 more)

### Community 113 - "mini_brain.py"
Cohesion: 0.13
Nodes (14): brain_command(), brain_dir(), _find_dir(), main(), parse_args(), run_loop(), running(), shutdown() (+6 more)

### Community 114 - "Харви — детали стенда одной ноги (PDF)"
Cohesion: 0.09
Nodes (28): Полудуплексная асинхронная шина 8N1, Харви — детали стенда одной ноги (PDF), Кронштейн основания (harvey_coxa_bracket.stl), Держатель привода валом вверх (harvey_cradle_servo.stl), Пластина бедра ×2 (harvey_femur_plate_x2.stl), Стопа TPU 95A (harvey_foot_TPU.stl), Обхват привода колена (harvey_knee_sleeve.stl), Порядок сборки ноги: ID 1/2/3, середина 2048, ось бедра 55 мм над столом (+20 more)

### Community 115 - "test_vision.py"
Cohesion: 0.16
Nodes (9): decode(), HeadFrames, FakeMedia, jpeg(), test_decode_grey_jpeg(), test_decode_junk_is_none(), test_head_frame_is_used_while_fresh(), test_head_frame_older_than_a_second_is_ignored() (+1 more)

### Community 116 - "harvey_tail.py"
Cohesion: 0.19
Nodes (11): build_tail(), legs_push(), rel(), T, tail_ik(), tail_move(), test_handover(), test_pick_place() (+3 more)

### Community 117 - "RemoteSpeaker"
Cohesion: 0.15
Nodes (8): Review Focus, Task 1: Формат кадров, Task 3: Мозг — MediaServer, звук головы, Звук и картинка между головой и ПК — план реализации, Формат кадра (media.py), RemoteSpeaker, Звук и картинка головы (`--head-audio`), test_remote_speaker_sends_int16_pcm_with_its_rate()

### Community 118 - "disk_on_horn"
Cohesion: 0.14
Nodes (10): coxa_bracket(), disk_on_horn(), femur_link(), forearm(), hull(), plate_on_face(), rod(), tibia() (+2 more)

### Community 119 - "Clock"
Cohesion: 0.14
Nodes (10): Clock, run_clocked(), input_fn(), test_clock_question_does_not_use_llm(), test_llm_gets_memory_about(), fake_chat(), test_memory_survives_restart_and_feeds_llm(), test_overdue_reminder_spoken_at_start_once() (+2 more)

### Community 122 - "FakeServo"
Cohesion: 0.17
Nodes (4): model_label(), FakeServo, Profile, test_model_label()

### Community 123 - "test_assistant.py"
Cohesion: 0.09
Nodes (34): Task 2: Помощник и память, _is_timer(), Memory, resolve_home(), _valid(), at(), make(), reload() (+26 more)

### Community 124 - "test_server.py"
Cohesion: 0.14
Nodes (14): Task 5: Диалог и текстовый режим, HeadServer, _both_directions(), connect(), disconnect(), _head_dir(), _reconnect(), run_with_server() (+6 more)

### Community 125 - "test_sensors.py"
Cohesion: 0.12
Nodes (24): see_hand(), tof_factory(), counts(), edge_array(), Pin, sides(), sim_at(), test_beacon_70_degrees_left_is_seen_by_the_left_receiver_only() (+16 more)

### Community 126 - "test_media_link.py"
Cohesion: 0.19
Nodes (17): MicStream, Cfg, test_bad_control_values_are_ignored(), test_cut_in_the_middle_of_a_frame_reconnects(), test_failed_aplay_does_not_leave_the_mic_muted(), test_garbage_closes_the_connection_and_it_comes_back(), test_mic_audio_arrives_in_640_byte_frames(), scenario() (+9 more)

### Community 127 - "Feetech — таблица регистров (конвертирована)"
Cohesion: 0.11
Nodes (25): Feetech — таблица регистров (конвертирована), Блокировка записи EPROM (адрес 48), Защита от перегрузки (регистры 37–39: момент, время, порог 80%), Максимальный момент (адрес 16), Включение момента (адрес 40), Регистр ID (адрес 5; 254 — широковещательный), Регистр скорости шины (адрес 6; 0 = 1 Мбит/с), Цель: позиция, время, скорость (адреса 42–46) (+17 more)

### Community 128 - "«Большой мозг» Харви на ПК"
Cohesion: 0.11
Nodes (14): Global Constraints, Review Focus, Task 2: Голова — поворот к человеку, Task 3: Подключение в мозге, Зрение на ПК: лица — план реализации, «Большой мозг» Харви на ПК, Голос (этап B), Запуск (+6 more)

### Community 129 - "MicListener"
Cohesion: 0.12
Nodes (7): MicListener, FakeMicSD, FakeSD, FakeStream, test_mic_listener_drops_blocks_while_paused_and_marks_resume(), test_mic_listener_skips_empty_text(), test_mic_listener_yields_text_for_vad_segment_and_stops_on_close()

### Community 130 - "ListListener"
Cohesion: 0.13
Nodes (6): ListListener, FakeMediaServer, test_head_audio_waits_for_the_head_and_says_so_once(), test_head_audio_with_the_head_already_connected_does_not_wait(), test_vision_head_alone_also_starts_the_media_server(), test_without_the_model_default_vision_is_switched_off_with_a_message()

### Community 132 - "test_brain_sim.py"
Cohesion: 0.18
Nodes (13): make_robot(), make_session(), run_until(), ScriptedBrain, test_brain_going_down_mid_way_does_not_stop_the_walk(), test_emote_shows_in_events(), test_fast_never_sleeps(), test_goal_home_walks_to_the_station_and_docks() (+5 more)

### Community 134 - "Review Focus"
Cohesion: 0.25
Nodes (5): Review Focus, Task 1: ThreadedBrain, Task 2: Живая сцена и цикл, Task 3: Запуск, окно, мозг в своём окне, FakePopen

### Community 136 - "compat.py"
Cohesion: 0.21
Nodes (8): const(), sleep_ms(), ticks_diff(), ticks_ms(), test_range_config_grows_with_budget_and_checks_limits(), _encode_timeout(), macro_period_us(), range_config()

### Community 137 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Task 1: Настройки из окружения и deploy, Task 2: provision.py, Task 3: check.py и README, Установка головы на Pi Zero 2 W — план реализации

### Community 139 - "leg_check.py"
Cohesion: 0.13
Nodes (11): coxa_case(), coxa_metal(), leg(), s15_case_y(), s15_metal_y(), tower(), coxa_servo(), ik() (+3 more)

### Community 140 - "FakeBrain"
Cohesion: 0.12
Nodes (7): FakeBrain, FakeViewer, test_closing_the_window_stops_everything(), factory(), viewer_factory(), test_headless_fast_run_exits_zero_and_closes_brain(), factory()

### Community 141 - "VideoPump"
Cohesion: 0.20
Nodes (8): VideoPump, Голова «Компакт мини» — Pi Zero 2 W, Как устроено, Калибровка нулей приводов, Проверить на стенде, Установка на Pi Zero 2 W (Raspberry Pi OS Lite 64-bit, Bookworm или новее), scenario(), test_video_pump_skips_a_repeated_or_missing_frame()

### Community 142 - "FE-URT-1 — адаптер шины (таблица, конвертирована)"
Cohesion: 0.70
Nodes (5): FE-URT-1 — адаптер шины (таблица, конвертирована), FE-URT-1 — USB → TTL/RS485 программатор шины Feetech, Аппаратное автоматическое переключение направления полудуплекса, Драйвер CH340C, Порты SMS (RS485, 5264-4AW) и SCS (TTL, 5264-3AW)

### Community 143 - "test_teleop.py"
Cohesion: 0.14
Nodes (4): config(), selftest(), test_keysyms_elsewhere(), test_windows_keycodes_do_not_depend_on_layout()

### Community 144 - "test_calibrate.py"
Cohesion: 0.20
Nodes (7): pose_a(), Rig, scripted(), test_a_joint_not_moved_is_reported_and_not_saved(), test_a_silent_servo_is_reported(), test_calibrated_positions_put_each_joint_where_asked(), test_two_poses_find_every_zero_and_direction()

### Community 145 - "pathlib"
Cohesion: 0.15
Nodes (5): _firmware_dir(), to_pos(), to_rad(), project_file(), test_servo_position_roundtrip()

### Community 147 - "split_wake"
Cohesion: 0.27
Nodes (9): _is_name(), normalize(), sound_key(), split_wake(), test_name_by_sound(), test_normalize(), test_not_the_name(), test_sound_key() (+1 more)

### Community 148 - "__main__.py"
Cohesion: 0.15
Nodes (13): deliver(), greeting(), present(), read_lines(), read_speech(), run(), shut_down(), start_background() (+5 more)

### Community 149 - "build_sight"
Cohesion: 0.16
Nodes (5): build_sight(), VisionError, WebcamFrames, FakeCapture, test_webcam_frames_read_and_release_through_the_injected_capture()

### Community 151 - "cv2"
Cohesion: 0.26
Nodes (7): FaceFinder, picture(), test_faces_come_largest_first(), test_finds_the_one_face_in_messi(), test_grey_frame_works_like_colour_and_finder_is_reusable_across_sizes(), test_mirrored_picture_flips_the_azimuth_sign(), test_no_faces_in_fruits()

### Community 152 - "Sight"
Cohesion: 0.19
Nodes (6): Sight, FakeFinder, FakeFrames, test_sight_close_closes_the_frames(), test_sight_gives_faces_with_camera_matrix_and_size(), test_sight_without_a_frame_sees_nobody_and_does_not_ask_the_finder()

### Community 153 - "SpineLink"
Cohesion: 0.24
Nodes (5): SpineLink, test_spine_backoff_grows_then_resets_after_success(), Port, test_spine_link_opens_says_hello_and_reads_lines(), test_spine_link_retries_with_backoff_and_reports_loss()

### Community 154 - "face"
Cohesion: 0.37
Nodes (11): face(), Seen, test_bearing_follows_the_face_side(), test_face_after_five_minutes_does_not_greet_but_after_eleven_does(), test_face_gone_for_three_seconds_sends_one_centered_look_and_forgets_bearing(), test_first_face_greets_once(), test_follows_the_biggest_face(), test_gap_counts_from_the_last_time_the_face_was_seen_not_from_the_greeting() (+3 more)

### Community 155 - "test_report.py"
Cohesion: 0.26
Nodes (10): test_column_widths(), test_default_title_is_the_sts3215_bench(), test_empty_report_still_opens(), test_header_cells_are_white_on_dark(), test_log_sheet_with_default_header(), test_log_sheet_with_leg_header(), test_results_sheet_has_title_header_and_rows(), test_verdict_fill() (+2 more)

### Community 156 - "check"
Cohesion: 0.20
Nodes (6): run(), camera_assembly(), check(), test(), electronics(), fixed_hardware()

### Community 157 - "Схемы «Компакт мини»: проводка, токи, шина приводов"
Cohesion: 0.20
Nodes (9): dock_tower(), Выводы Pi Zero 2 W (предварительно), Выводы RP2350-Zero (предварительно), Как перестроить, Номера приводов (ID), Станция-«гнездо», Схемы «Компакт мини»: проводка, токи, шина приводов, Токи и сечения (+1 more)

### Community 159 - "direction"
Cohesion: 0.31
Nodes (6): direction(), test_azimuth_matches_pinhole_geometry(), test_center_of_frame_is_straight_ahead(), test_face_above_centre_has_positive_elevation_and_left_positive_azimuth(), test_face_to_the_right_is_negative_azimuth_like_the_dock_tag(), K()

### Community 160 - "code_of"
Cohesion: 0.22
Nodes (8): handler(), code_of(), test_burst_length_tells_the_led(), Залить на плату, Почему такие числа, Проверить на стенде, Проверка на ПК, Станция «Компакт мини» — ИК-маяк

### Community 164 - "test_brain_link.py"
Cohesion: 0.52
Nodes (5): collect(), test_connects_and_reports_link_up(), test_goal_from_brain_arrives_in_poll(), test_offer_reaches_server_inbox(), wait_for()

### Community 167 - "Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)"
Cohesion: 0.33
Nodes (6): Компоновка v2, вид сверху (поза «стоит, клешни поджаты»), Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм), Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°, Плечи клешней спереди (x≈105, y≈±30 мм), Хвост позади рамы (x≈−80 мм), Электроника в центре рамы (жёлтые блоки)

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
- **80 isolated node(s):** `requirements-extra.txt (pybullet ≥3.2.6)`, `Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться`, `CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни`, `Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм)`, `Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°` (+75 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1339 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Харви — стенд привода и ноги (README)` connect `Комплектация «Компакт мини» — что купить и что напечатать` to `Харви — этап 1: покупки и стенд одной ноги`, `bench.py`, `Журнал решений`, `render_desk.py`, `Харви — главная заметка`, `FakeBus`, `Bench`, `report.py`, `Feetech — таблица регистров (конвертирована)`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **What connects `requirements-extra.txt (pybullet ≥3.2.6)`, `Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться`, `CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни` to the rest of the system?**
  _80 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Teleop` be split into smaller, more focused modules?**
  _Cohesion score 0.06493506493506493 - nodes in this community are weakly interconnected._
- **Why does `FakeFs` connect `FakeFs` to `provision.py`, `test_provision.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `harvey_hand_parts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07617051013277429 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Шинный протокол Feetech STS (TTL, обратная связь по положению, нагрузке, температуре)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Нужна именно версия C018 (не C001 / C044 / C046), STS, а не SCS`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._