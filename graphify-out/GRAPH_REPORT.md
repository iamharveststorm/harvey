# Graph Report - Harvey  (2026-12-29)

## Corpus Check
- 240 files · ~3,179,855 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 265 file(s) not represented in the graph (top: .stl 236, .bat 11, (none) 4)

## Summary
- 4599 nodes · 10615 edges · 178 communities (149 shown, 29 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1156 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1546f4ad`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Teleop
- run_gui
- test_main.py
- harvey_hand_parts.py
- harvey_drawings.py
- Mini
- harvey_body_parts.py
- Журнал решений
- test_speech.py
- Харви — главная заметка
- test_spine.py
- harvey_layout.py
- harvey_leg_parts.py
- harvey_sim.py
- rp2350/main.py
- harvey_mini_parts.py
- Харви 1.0 — питание и проводка
- sts_bus.py
- Leg
- reply.py
- test_body.py
- test_calibrate.py
- Bench
- SpeakerStream
- leg_assembly
- Behavior
- SerialBus
- json
- test_bench_pc.py
- test_report.py
- RemoteMicListener
- assistant.py
- Харви — этап 1: покупки и стенд одной ноги
- test_head.py
- get_models.py
- harvey_scenarios.py
- Reply
- mini_actions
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
- harvey_mini_teleop.py
- mini_sensors.py
- test_eyes.py
- PhotoView
- struct
- test_selftest.py
- pathlib
- ThreadedBrain
- test_check.py
- LegGeometry
- pytest
- test_exact.py
- harvey_head/main.py
- Gait
- MediaServer
- INA226
- MediaLink
- test_leg.py
- MiniTeleop
- test_media_link.py
- FakeServer
- .__init__
- media_link.py
- Документы — даташиты и PDF
- test_deploy.py
- Компакт мини — симуляция (README)
- test_provision.py
- fixed_parts
- make_servo_guide.py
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
- test_teleop.py
- main
- harvey_grasp.py
- run_test
- LineReader
- HalfDuplexSpeaker
- make_wiring.py
- клешни/export_render_parts.py
- numpy
- app.js
- test_head_parts.py
- VL53L4CD
- harvey_pybullet.py
- app.py
- export_robot.py
- run_grip_test
- harvey_eye_parts.py
- math
- AdaptiveGait
- mini_brain.py
- First Make it Work
- HeadFrames
- mujoco
- RemoteSpeaker
- FakePin
- Clock
- RetryLink
- harvey_mini.py
- FakeServo
- Memory
- HeadServer
- test_sensors.py
- MicStream
- Харви — детали стенда одной ноги (PDF)
- «Большой мозг» Харви на ПК
- MicListener
- Spk
- PanelAPITest
- test_brain_sim.py
- RemoteTeleop
- Review Focus
- FakePC
- test_drivers.py
- test_assistant.py
- SimBus
- leg_check.py
- FakeBrain
- VideoPump
- FE-URT-1 — адаптер шины (таблица, конвертирована)
- BoundaryTest
- sim_at
- APIError
- test_sts.py
- split_wake
- __main__.py
- WebcamFrames
- cv2
- Sight
- SpineLink
- test_vision.py
- check.py
- Rework2Test
- Схемы «Компакт мини»: проводка, токи, шина приводов
- GC9D01
- test_edges_of_rules.py
- StateStore
- from_env
- Session
- SimTof
- test_brain_link.py
- ServerThread
- LegCal
- ImuEvents
- Review Focus
- test_stale_head_frame_is_not_a_face_right_now
- Печать: этап 1 — одна нога на стенд
- Домой без ПК и в темноте — план
- Waveshare Bus Servo Adapter (A) — проверенные сведения

## God Nodes (most connected - your core abstractions)
1. `Журнал решений` - 61 edges
2. `boxr()` - 57 edges
3. `Reply` - 57 edges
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

## Communities (178 total, 29 thin omitted)

### Community 0 - "Teleop"
Cohesion: 0.06
Nodes (20): shared(), tp(), currents(), run(), KeyReader, run_gui(), act(), close() (+12 more)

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

### Community 5 - "Mini"
Cohesion: 0.06
Nodes (48): Review Focus, Task 1: общая походка по команде скорости и стол с краями, Task 2: имитации датчиков и шин для настоящего `Spine`, Task 4: поведение (голова), Task 5: сценарии с нормами, Task 6: документы и проверка качества, config(), arm_ik() (+40 more)

### Community 6 - "harvey_body_parts.py"
Cohesion: 0.07
Nodes (20): belly(), camera_assembly(), camera_mount(), check(), claw_base_world(), deck(), edge_sensors(), electronics() (+12 more)

### Community 7 - "Журнал решений"
Cohesion: 0.05
Nodes (19): CLAUDE.md — контекст проекта Харви, Ветки kompakt (v2-kompakt) и kompakt-mini, Структура папки проекта (заметки, визуализация, модели, документы, фото, код), README папки проекта Харви, Obsidian-хранилище на всю папку harvey, Окружения Python в C:\venvs (harvey, harvey-bench, harvey-cad), Онлайн-версии документов (артефакты claude.ai), Версии: kompakt «Компакт» и kompakt-mini «Компакт мини» (+11 more)

### Community 8 - "test_speech.py"
Cohesion: 0.08
Nodes (26): make_vad(), model_paths(), ModelPaths, ModelsPathError, PiperSpeaker, queue_blocks(), rechunk(), resample() (+18 more)

### Community 9 - "Харви — главная заметка"
Cohesion: 0.08
Nodes (40): Харви — галерея, Компоновка v2 — вид сверху (цвета по узлам), Режим «фото» (Filament PBR): песок со следами, галька, трава, Рендеры «Компакт мини» на столе 1 : 1 (Blender, Cycles), Рендеры на столе: открытая рама и мягкий кожух, Чертежи ГОСТ: ХАРВИ.01.001 Рычаг 100 мм, ХАРВИ.02.002 Ладонь кисти, Харви «Компакт» — сборка в Onshape и физическая проверка, Variable Studio «Параметры» (#coxa, #femur, #tibia, #body_*) (+32 more)

### Community 10 - "test_spine.py"
Cohesion: 0.08
Nodes (30): FakeBus, FakePort, Beacon, Clock, Imu, Ina, make(), step() (+22 more)

### Community 11 - "harvey_layout.py"
Cohesion: 0.08
Nodes (20): check(), claw(), claw_ok(), claw_parts_chassis(), eye(), eye_ok(), flat(), inter() (+12 more)

### Community 12 - "harvey_leg_parts.py"
Cohesion: 0.13
Nodes (16): box(), coxa_bracket(), cradle(), cyl(), femur_plate(), flange_cut(), foot(), knee_sleeve() (+8 more)

### Community 13 - "harvey_sim.py"
Cohesion: 0.11
Nodes (19): arm_ik(), arm_xml(), build_xml(), eye_xml(), ik(), neutral(), pose_targets(), power() (+11 more)

### Community 14 - "rp2350/main.py"
Cohesion: 0.11
Nodes (8): build(), imu(), run(), try_make(), UsbPort, PioUart, _rx(), _tx()

### Community 15 - "harvey_mini_parts.py"
Cohesion: 0.07
Nodes (34): coxa_bracket(), coxa_servo_leg(), disk_on_horn(), display(), dock_cover(), dock_pad(), elbow_servo_up(), export_head() (+26 more)

### Community 16 - "Харви 1.0 — питание и проводка"
Cohesion: 0.04
Nodes (62): Pi 5 + AI HAT+ («голова») и Pico 2 («спинной мозг»), Pi Zero 2 W + RP2350-Zero («спинной мозг»), Бюджет мини ≈ 115–158 тыс. ₽ (почти как «Компакт»), Питание мини: 2 × 18650 (2S, ~22 Вт·ч), DC-DC 6 В 6 А, Без ПК — «сонный питомец»: ходит, не падает, эмоции, сам заряжается, Харви — комплектация и бюджет v0.2, AI HAT+ 26 TOPS (Hailo-8), Raspberry Pi Camera Module 3 Wide (+54 more)

### Community 17 - "sts_bus.py"
Cohesion: 0.10
Nodes (13): now_s(), run(), FakeUart, main(), Замер 12: три привода на шине от Pico 2, 10 мин, обмен ≤ 1 мс, Bus, BusError, checksum() (+5 more)

### Community 18 - "Leg"
Cohesion: 0.10
Nodes (3): clamp(), Leg, test_center_all_with_empty_bus_records_nothing()

### Community 19 - "reply.py"
Cohesion: 0.19
Nodes (16): _json_object(), parse_reply(), to_head(), trim_say(), test_broken_json_is_text_and_empty_is_blank(), test_json_inside_text(), test_json_reply(), test_parse_trims() (+8 more)

### Community 20 - "test_body.py"
Cohesion: 0.20
Nodes (14): make(), run(), Spine, tel(), test_a_goal_turns_into_walking_commands(), test_body_passes_goal_data_to_the_behaviour(), test_head_draws_the_eyes_no_faster_than_its_fps(), test_head_without_a_body_ignores_turn() (+6 more)

### Community 21 - "test_calibrate.py"
Cohesion: 0.10
Nodes (15): compute(), load_pose(), main(), pose_a(), read_positions(), run(), wrap(), pose_a() (+7 more)

### Community 22 - "Bench"
Cohesion: 0.07
Nodes (10): Bench, compact_actions(), run_menu(), Servo, State, to_signed(), u16(), test_fake_bus_set_id_and_move() (+2 more)

### Community 23 - "SpeakerStream"
Cohesion: 0.14
Nodes (25): SpeakerStream, fake_popen(), pcm(), test_bad_control_values_are_ignored(), scenario(), test_cut_in_the_middle_of_a_frame_reconnects(), scenario(), test_failed_aplay_does_not_leave_the_mic_muted() (+17 more)

### Community 24 - "leg_assembly"
Cohesion: 0.09
Nodes (18): calib_feet(), calib_jig(), calib_zj(), check(), check_calib(), check_dock(), check_stand(), claw_ok() (+10 more)

### Community 25 - "Behavior"
Cohesion: 0.06
Nodes (6): Global Constraints, Зрение на ПК: лица — план реализации, away_from(), Behavior, clip(), short_way()

### Community 26 - "SerialBus"
Cohesion: 0.19
Nodes (5): BusError, le16(), SerialBus, test_scan_survives_a_servo_that_does_not_answer_model(), no_answer()

### Community 27 - "json"
Cohesion: 0.04
Nodes (42): main(), world_model(), grass_assets(), grass_geoms(), sand_heights(), settle(), stone_assets(), _stone_list() (+34 more)

### Community 28 - "test_bench_pc.py"
Cohesion: 0.12
Nodes (19): board_files(), _collect(), _detail(), find_port(), link_check(), link_report(), main(), mpremote() (+11 more)

### Community 29 - "test_report.py"
Cohesion: 0.12
Nodes (15): _header(), _log_sheet(), _results_sheet(), verdict_fill(), write(), test_column_widths(), test_default_title_is_the_sts3215_bench(), test_empty_report_still_opens() (+7 more)

### Community 30 - "RemoteMicListener"
Cohesion: 0.13
Nodes (11): RemoteMicListener, FakeASR, FakeMedia, FakeVAD, pcm_frame(), test_remote_mic_blocks_are_float32_scaled(), test_remote_mic_drops_audio_while_head_speaks_and_marks_the_end(), scenario() (+3 more)

### Community 31 - "assistant.py"
Cohesion: 0.08
Nodes (31): _after_span(), _is_timer(), _lower_first(), _re(), _clock_at(), _component(), _day_part(), _next_moment() (+23 more)

### Community 32 - "Харви — этап 1: покупки и стенд одной ноги"
Cohesion: 0.08
Nodes (29): STS3032-C036 — даташит Feetech (6 В), STS3215-C018 — даташит Feetech (12 В), Feetech STS3215-C018 (12 В, 30 кг·см), Первые тесты мини: 4 × STS3032, URT-1, стенд одной ноги (~25 г печати), Проверка на стенде мини: размеры, нога на весах 3–4 Н, 10 мин шага, ток, Нога: основание, бедро, колено (звенья 40 / 51 / 70 мм), Лабораторный блок RDD-3010S: на стенде 6,0 В, предел 3 А, Измерения: мультиметр с термопарой K, каптон, штангенциркуль, весы, лазерная указка (+21 more)

### Community 33 - "test_head.py"
Cohesion: 0.13
Nodes (11): backoff(), Brain, Display, head(), Spine, test_backoff_caps_at_30_seconds(), test_brain_commands(), test_hold_from_touch_tick() (+3 more)

### Community 34 - "get_models.py"
Cohesion: 0.17
Nodes (13): main(), Asset, fetch(), main(), plan(), Resp, test_destinations_are_inside_models_dir(), test_fetch_rejects_a_tiny_file_as_an_lfs_pointer() (+5 more)

### Community 35 - "harvey_scenarios.py"
Cohesion: 0.14
Nodes (19): Скриншот: протирка салфеткой (мини), Протирка стола салфеткой (мини), eye_force(), trial(), edge_sensor(), feet_x(), sc_battery(), sc_edge() (+11 more)

### Community 36 - "Reply"
Cohesion: 0.14
Nodes (5): Assistant, _at_span(), _clock_text(), with_verb(), Reply

### Community 37 - "mini_actions"
Cohesion: 0.22
Nodes (5): mini_actions(), whole_leg(), Session, run(), test()

### Community 38 - "Харви «Компакт мини»"
Cohesion: 0.07
Nodes (38): FE-URT-1 — адаптер шины (xlsx), Харви «Компакт мини», Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться, Зарядка мини: латунные пластины на брюхе + станция с AprilTag и ИК-маяком, Масса мини 893 г (560 г — приводы); цель ≤ 0,8 кг не достигнута, Проверить на стенде до заказа 30 приводов: нагрев бедра, размеры, ток, дисплей, видео, CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни, Симуляция мини (harvey_mini.py): ходьба 6,2 см/с, ручка, салфетка, станция (+30 more)

### Community 39 - "render_desk.py"
Cohesion: 0.07
Nodes (35): Круглые дисплеи-глаза GC9A01 1,28″, Версия корпуса «Компакт», Глаза на стебельках с магнитной муфтой, Панцирь 150 × 140 × 70 мм и поднос на спине 87 × 105 мм, Управление мини с клавиатуры (harvey_mini_teleop.py, run_mini_windows.bat): Filament PBR, физика в отдельном процессе, Безопасность стенда: пределы напряжения, температуры, время упора, Правила движения мини (клешни, глаза, ноги, передняя кромка x ≤ 67 мм, поза «поджато»), Рендеры и сетки для визуализаций (README) (+27 more)

### Community 40 - "test_station.py"
Cohesion: 0.15
Nodes (8): main(), run(), Led, test_carrier_is_38_khz_at_a_third(), test_left_and_right_take_turns_with_their_own_burst_length(), test_never_both_leds_at_once(), test_tsop382_limits(), timeline()

### Community 41 - "test_bench.py"
Cohesion: 0.06
Nodes (38): heat_abort(), heat_ok(), measure_servo(), model_label(), scaled_lsb(), scan_note(), big(), make() (+30 more)

### Community 42 - "quick_reply"
Cohesion: 0.17
Nodes (11): _has(), quick_reply(), wants_action(), test_command_inside_word_is_not_command(), test_cue_inside_word_is_not_action(), test_goals(), test_no_action_wanted(), test_no_command() (+3 more)

### Community 44 - "Dialog"
Cohesion: 0.17
Nodes (25): Dialog, FakeLLM, FakeWatcher, GoalLLM, helper(), test_action_request_keeps_goal(), test_assistant_answers_without_llm(), test_awake_window_boundary() (+17 more)

### Community 45 - "test_logic.py"
Cohesion: 0.06
Nodes (32): axis_side(), handler(), bearing(), code_of(), baseline(), EdgeArray, is_edge(), battery_level() (+24 more)

### Community 46 - "test_media_server.py"
Cohesion: 0.15
Nodes (27): connect(), disconnect(), FakeProc, run_with_server(), Sink, test_a_new_head_replaces_the_old_one_and_bad_control_is_ignored(), scenario(), test_audio_from_the_head_lands_in_the_queue() (+19 more)

### Community 47 - "bench.py"
Cohesion: 0.06
Nodes (23): main(), open_bench(), parse_args(), release(), FakeBus, FakeLegBus, torque_nm(), Режим без железа (SIM): имитация привода (+15 more)

### Community 48 - "harvey_mini_teleop.py"
Cohesion: 0.09
Nodes (9): _child(), near_plane(), world_model(), yaw_of(), test_eye_keys(), test_hex_prism_and_tip_meshes(), test_pitch_is_limited_to_12_degrees(), test_presets() (+1 more)

### Community 49 - "mini_sensors.py"
Cohesion: 0.12
Nodes (10): _body_ray(), _first_body(), _in_frame(), irradiance(), leds_world(), _ray(), receiver_sees(), receivers() (+2 more)

### Community 50 - "test_eyes.py"
Cohesion: 0.09
Nodes (25): Animator, blend(), lerp(), _lids(), Look, render(), to_rgb565(), animation() (+17 more)

### Community 52 - "struct"
Cohesion: 0.14
Nodes (17): FrameReader, pump_out(), MediaError, pack(), speech_frames(), stereo32_to_mono16(), test_speech_without_start_is_ignored_and_new_start_drops_the_unfinished_phrase(), test_bad_magic_raises() (+9 more)

### Community 53 - "test_selftest.py"
Cohesion: 0.06
Nodes (28): sleep_us(), ticks_ms(), ticks_us(), beacon_loopback(), generate(), emit(), emulate_tsop(), i2c_scan() (+20 more)

### Community 54 - "pathlib"
Cohesion: 0.06
Nodes (23): _firmware_dir(), project_file(), all_scenarios(), hand_dist_mm(), miss_mm(), NoCamera, run(), scenario_behind_station() (+15 more)

### Community 55 - "ThreadedBrain"
Cohesion: 0.27
Nodes (3): ThreadedBrain, pair(), test_without_server_is_quiet_and_closes_fast()

### Community 56 - "test_check.py"
Cohesion: 0.12
Nodes (18): Task 3: check.py и README, brain_reachable(), connect_ok(), fake_run(), run_main(), Sock, test_brain_reachable_errors_are_readable(), connect() (+10 more)

### Community 58 - "pytest"
Cohesion: 0.06
Nodes (73): to_pos(), to_rad(), approach(), beacon_at(), f(), charged(), lie_down(), pad_then_tower() (+65 more)

### Community 59 - "test_exact.py"
Cohesion: 0.13
Nodes (10): TouchDetector, golden_path(), test_eye_matches_golden(), test_repeated_press_and_release_are_ignored(), test_stroke_window_is_inclusive(), test_tap_and_hold_limits_are_inclusive(), test_two_fingers_are_not_a_tap(), test_short_touch_is_tap_long_is_hold() (+2 more)

### Community 60 - "harvey_head/main.py"
Cohesion: 0.14
Nodes (8): DockCamera, picamera(), open_eyes(), hardware(), NoSpine, test_dock_camera_finds_the_tag_a_few_times_a_second(), test_dock_camera_keeps_the_last_grabbed_frame_for_the_media_link(), test_dock_camera_without_a_tag_sees_nothing()

### Community 62 - "Gait"
Cohesion: 0.13
Nodes (9): foot_targets(), Gait, Geometry, leg_ik(), load(), neutral(), test_joint_message_for_the_spine(), test_leg_ik_puts_the_foot_where_asked() (+1 more)

### Community 63 - "MediaServer"
Cohesion: 0.12
Nodes (7): Task 3: Мозг — MediaServer, звук головы, pick_media(), MediaServer, Зрение: лица (`--vision head|webcam|off`), main(), test_audio_queue_is_bounded_and_drops_the_oldest(), test_queue_type()

### Community 64 - "INA226"
Cohesion: 0.14
Nodes (9): INA226, signed16(), ina(), FakeINA226, test_ina226_configures_and_reads_battery(), test_ina226_low_battery_alert(), test_ina226_missing_raises(), test_ina226_negative_current_while_charging() (+1 more)

### Community 65 - "MediaLink"
Cohesion: 0.15
Nodes (6): Review Focus, Task 1: Формат кадров, Task 2: Голова — MediaLink, микрофон, динамик, камера, MediaLink, test_audio_queue_keeps_only_the_last_50_frames(), test_video_queue_keeps_only_the_last_2_frames()

### Community 66 - "test_leg.py"
Cohesion: 0.03
Nodes (62): Task 1: vision.py, abort_reason(), direction(), gait_ok(), middle_offset(), parse_grams(), stall_current(), stance_ok() (+54 more)

### Community 68 - "test_media_link.py"
Cohesion: 0.13
Nodes (9): Cfg, popen(), FakeProc, MicRig, Sink, test_mic_backoff_resets_after_30_seconds_of_healthy_capture(), test_mic_close_during_backoff_starts_no_new_arecord(), test_mic_popen_failure_is_retried_with_backoff() (+1 more)

### Community 69 - "FakeServer"
Cohesion: 0.18
Nodes (14): FakeServer, FakeSight, run_vision(), settle(), test_eyes_follow_the_face_and_greeting_is_spoken_once(), test_greeting_uses_the_name_from_memory(), test_head_audio_turns_vision_on_by_default_and_asks_the_head_for_video(), test_look_at_me_with_a_visible_face_sends_turn_with_the_bearing() (+6 more)

### Community 70 - ".__init__"
Cohesion: 0.10
Nodes (7): Pin, Port, hand_xml(), SimImu, SimIna, world_xml(), test_imu_at_rest_reads_one_g_up_and_no_rotation()

### Community 71 - "media_link.py"
Cohesion: 0.12
Nodes (6): build_media(), Media, play_cmd(), record_cmd(), test_build_media_wires_mic_speaker_and_pump_and_closes(), test_commands()

### Community 72 - "Документы — даташиты и PDF"
Cohesion: 0.14
Nodes (18): AI HAT+ — краткое описание, Raspberry Pi AI HAT+ (13/26 TOPS), Ускоритель Hailo-8 / Hailo-8L (NPU), Связь AI HAT+ по PCIe Gen 3, Pico 2 — даташит, Служебные GPIO23/24/25/29 (SMPS PS, VBUS sense, LED, VSYS/3), MicroPython на Pico 2, Питание Pico 2: VSYS 1,8–5,5 В, SMPS RT6150, 3V3 ≤ 300 мА (+10 more)

### Community 73 - "test_deploy.py"
Cohesion: 0.11
Nodes (23): Global Constraints, Review Focus, Task 1: Настройки из окружения и deploy, Task 2: provision.py, Установка головы на Pi Zero 2 W — план реализации, default_brain(), files(), main() (+15 more)

### Community 74 - "Компакт мини — симуляция (README)"
Cohesion: 0.12
Nodes (21): Питание мини: 2 × 18650 (2S, ~22 Вт·ч), BMS 2S, IP2326, DC-DC 6 В ≥ 6 А и 5 В 3 А, Скриншот: вид глазами Харви (мини), Камера Module 3 Wide — вид глазами Харви (клавиша V), Скриншот: мини на столе среди предметов, Реквизит рабочего стола (ручки, карандаш, блокнот, кейс наушников, книга, лампа, ноутбук), Скриншот: приветствие правой клешнёй (мини), Жест «привет» — клешня поднята вверх, Скриншот: Компакт мини на рабочем столе (+13 more)

### Community 75 - "test_provision.py"
Cohesion: 0.06
Nodes (44): _add_groups(), action(), _config_steps(), edit_config(), env_text(), Fs, groups_to_add(), home_of() (+36 more)

### Community 76 - "fixed_parts"
Cohesion: 0.13
Nodes (12): chassis(), coxa_servos(), edge_sensors(), electronics(), eye_servo_body(), eye_servos(), fixed_parts(), ir_receivers() (+4 more)

### Community 77 - "make_servo_guide.py"
Cohesion: 0.07
Nodes (58): board_page(), chain_page(), cover(), main(), make_preview(), new_page(), plan_page(), psu_page() (+50 more)

### Community 79 - "FakeI2C"
Cohesion: 0.11
Nodes (4): FakeI2C, FakeVL53L4CD, FirmwareSerial, test_vl53l4cd_wrong_model_raises()

### Community 80 - "vision.py"
Cohesion: 0.10
Nodes (6): direction(), Face, gaze(), head_camera(), _unit(), Watcher

### Community 81 - "Audio"
Cohesion: 0.27
Nodes (6): Global Constraints, Audio, play_cmd(), record_cmd(), test_audio_reports_failure(), test_audio_commands_and_amp_gating()

### Community 82 - "Head"
Cohesion: 0.11
Nodes (16): Global Constraints, Мозг ведёт Харви в симуляции — план реализации, Body, Head, run(), Голова «Компакт мини» — Pi Zero 2 W, Калибровка нулей приводов, Проверить на стенде (+8 more)

### Community 83 - "OllamaChat"
Cohesion: 0.15
Nodes (11): OllamaChat, post_json(), Fake, system_messages(), test_about_is_second_system_message(), test_empty_about_adds_nothing_and_is_read_every_time(), test_fallback(), test_history_limited() (+3 more)

### Community 84 - "BrainLink"
Cohesion: 0.18
Nodes (9): BrainLink, pump_out(), test_brain_connected_flag(), scenario(), test_brain_link_talks_both_ways_and_reconnects(), scenario(), serve(), test_brain_outbox_drops_oldest_when_full() (+1 more)

### Community 85 - "claw_assembly"
Cohesion: 0.19
Nodes (9): Global Constraints, check_beacon(), claw_assembly(), T_ay(), T_fore(), T_hand(), T_up(), ir_axis() (+1 more)

### Community 86 - "Spine"
Cohesion: 0.14
Nodes (11): Task 3: робот в симуляции целиком, Что понимает, ticks_diff(), Связь с Pi, lifted(), Spine, 1. Соединить три шины, 2. Соединить маяк (+3 more)

### Community 87 - "Calibration"
Cohesion: 0.13
Nodes (6): Calibration, message(), test_identity_calibration_is_the_plain_mapping(), test_message_uses_the_calibration(), test_range_across_the_4095_edge_is_flagged(), test_reversed_servo_counts_the_other_way()

### Community 88 - "SimRobot"
Cohesion: 0.16
Nodes (12): SimRobot, drive(), test_calibration_gives_six_table_distances(), test_charging_needs_the_belly_on_the_contacts(), test_charging_only_when_each_contact_is_under_its_brass_plate(), lying(), test_lifted_robot_relaxes(), test_spine_forwards_walking() (+4 more)

### Community 90 - "boxr"
Cohesion: 0.07
Nodes (31): arm_plate(), base(), best_q(), elbow_sleeve(), finger_bar(), flange_plate_cut(), forearm(), hand() (+23 more)

### Community 91 - "test_teleop.py"
Cohesion: 0.08
Nodes (11): RP2350-Zero — «спинной мозг» «Компакт мини», Залить на плату, Проверить на стенде, Проверка на ПК, Стенд без приводов (Pico 2 H), Файлы, Что делает, HeadLink (+3 more)

### Community 92 - "main"
Cohesion: 0.21
Nodes (9): main(), FakeLLM, test_ctrl_c_ends(), test_explicit_vision_without_the_model_stops_with_exit_code_2(), test_head_event_is_spoken(), test_non_ascii_models_path_exits_with_message(), test_voice_flag_speaks_in_text_mode(), test_warm_failed_message() (+1 more)

### Community 93 - "harvey_grasp.py"
Cohesion: 0.22
Nodes (12): build(), build_cup(), finger_mid(), G, obj_forces(), path(), pen_test(), phone_test() (+4 more)

### Community 94 - "run_test"
Cohesion: 0.28
Nodes (3): run_test(), note(), pos()

### Community 95 - "LineReader"
Cohesion: 0.19
Nodes (6): joints(), LineReader, test_line_of_exactly_max_length_is_kept(), test_encode_decode_roundtrip(), test_line_reader_drops_endless_line(), test_line_reader_joins_chunks_and_skips_garbage()

### Community 96 - "HalfDuplexSpeaker"
Cohesion: 0.10
Nodes (8): HalfDuplexSpeaker, PrintSpeaker, Log, NoLLM, test_half_duplex_pauses_waits_tail_then_resumes(), test_half_duplex_resumes_even_if_playback_fails(), test_list_listener_and_print_speaker_through_dialog(), Voice

### Community 97 - "make_wiring.py"
Cohesion: 0.13
Nodes (6): bench_sheet(), bus_buffer(), pi_sheet(), power_sheet(), render(), station_sheet()

### Community 98 - "клешни/export_render_parts.py"
Cohesion: 0.27
Nodes (8): pad_pair(), s15_case(), s15_metal(), s32_case(), s32_metal(), scene(), Рендер клешней на стендах (Blender), Многосуставная клешня: цепочка шинных приводов с печатными кронштейнами и вилкой-захватом

### Community 99 - "numpy"
Cohesion: 0.07
Nodes (27): camera_matrix(), detect(), locate(), where(), render(), rot_z(), test_camera_matrix_matches_the_lens(), test_dim_light_still_reads_the_tag() (+19 more)

### Community 100 - "app.js"
Cohesion: 0.13
Nodes (40): api(), attentionItem(), byId(), element(), exportState(), field(), formatRub(), loadState() (+32 more)

### Community 101 - "test_head_parts.py"
Cohesion: 0.09
Nodes (19): Task 1: Каркас, характер и разбор ответа, load_vendor_init(), Mood, Reaction, test_equal_priority_replaces_and_expired_is_replaced_by_anything(), test_reaction_ends_exactly_on_time(), test_sleepy_and_asleep_exactly_at_limits(), display() (+11 more)

### Community 102 - "VL53L4CD"
Cohesion: 0.27
Nodes (5): sensors(), test_vl53l4cd_init_measure_and_new_address(), test_init_sets_continuous_mode_and_timing(), test_ready_follows_interrupt_polarity(), VL53L4CD

### Community 103 - "harvey_pybullet.py"
Cohesion: 0.25
Nodes (7): inertial(), PB, stand(), urdf(), walk(), Сверка во втором движке PyBullet, requirements-extra.txt (pybullet ≥3.2.6)

### Community 104 - "app.py"
Cohesion: 0.14
Nodes (14): warm_up(), allowed_hosts_for(), get_or_create_token(), hostname_lan_address(), is_routable(), lan_address(), main(), open_panel() (+6 more)

### Community 106 - "export_robot.py"
Cohesion: 0.20
Nodes (12): claws(), coxa_servo_split(), eyes(), frame(), leg_servo_split(), legs(), robot(), s15_split() (+4 more)

### Community 108 - "harvey_eye_parts.py"
Cohesion: 0.16
Nodes (12): back_cover(), bumper(), display(), eye_center(), horn_adapter(), housing(), housing_radius(), housing_x() (+4 more)

### Community 109 - "math"
Cohesion: 0.07
Nodes (21): claw_ok(), assets(), bodies(), _hex_mesh(), _hex_ring(), _hex_tip_mesh(), _mesh(), test_claw_rules() (+13 more)

### Community 113 - "mini_brain.py"
Cohesion: 0.14
Nodes (13): brain_command(), brain_dir(), _find_dir(), main(), parse_args(), run_loop(), running(), shutdown() (+5 more)

### Community 114 - "First Make it Work"
Cohesion: 0.07
Nodes (29): Architecture, Attack the Premise, Boundary Discipline, Build the Lever, Commit and Push, Crapper, Dryer, First Make it Work (+21 more)

### Community 115 - "HeadFrames"
Cohesion: 0.15
Nodes (8): build_sight(), VisionError, HeadFrames, FakeMedia, jpeg(), test_head_frame_is_used_while_fresh(), test_head_frame_older_than_a_second_is_ignored(), test_no_head_frame_and_junk_frame_give_none()

### Community 116 - "mujoco"
Cohesion: 0.12
Nodes (14): build_tail(), legs_push(), rel(), T, tail_ik(), tail_move(), test_handover(), test_pick_place() (+6 more)

### Community 117 - "RemoteSpeaker"
Cohesion: 0.12
Nodes (11): Ветки, Карта проекта (graphify), Качество кода (ub-mode + superpowers), Ключевые решения, Правила работы, Структура папки, Текущий этап, Харви — настольный робот-краб ИИ-помощник (+3 more)

### Community 118 - "FakePin"
Cohesion: 0.11
Nodes (9): Beacon, FakePin, test_beacon_counts_codes_per_receiver_per_window(), test_beacon_loopback_counts_both_leds_on_every_receiver(), sleep_us(), test_beacon_loopback_generates_on_second_core_and_waits(), test_beacon_loopback_reports_a_receiver_that_got_nothing(), Wire (+1 more)

### Community 119 - "Clock"
Cohesion: 0.14
Nodes (10): Clock, run_clocked(), input_fn(), test_clock_question_does_not_use_llm(), test_llm_gets_memory_about(), fake_chat(), test_memory_survives_restart_and_feeds_llm(), test_overdue_reminder_spoken_at_start_once() (+2 more)

### Community 121 - "harvey_mini.py"
Cohesion: 0.09
Nodes (13): _firmware_dir(), _head_dir(), magnitude(), arm_fk(), build_xml(), dock_xml(), leg_ik(), load_assets() (+5 more)

### Community 123 - "Memory"
Cohesion: 0.10
Nodes (17): Global Constraints, Review Focus, Task 1: Числа и время, Task 2: Помощник и память, Task 3: Подключение к диалогу, LLM и запуску, Харви-помощник: время, таймеры, напоминания, память — план реализации, _is_timer(), Memory (+9 more)

### Community 124 - "HeadServer"
Cohesion: 0.19
Nodes (6): Task 5: Диалог и текстовый режим, Review Focus, Task 2: Голова — поворот к человеку, Task 3: Подключение в мозге, HeadServer, main()

### Community 125 - "test_sensors.py"
Cohesion: 0.28
Nodes (9): counts(), sides(), test_beacon_70_degrees_left_is_seen_by_the_left_receiver_only(), test_beacon_behind_the_receivers_is_not_seen(), test_beacon_is_not_seen_from_behind_the_station(), test_beacon_straight_ahead_on_the_axis(), test_center_receiver_tells_the_side_of_the_station_axis(), test_servo_position_roundtrip() (+1 more)

### Community 126 - "MicStream"
Cohesion: 0.33
Nodes (3): MicStream, test_muted_mic_sends_nothing_but_keeps_reading(), scenario()

### Community 127 - "Харви — детали стенда одной ноги (PDF)"
Cohesion: 0.06
Nodes (47): Feetech — таблица регистров (конвертирована), Блокировка записи EPROM (адрес 48), Защита от перегрузки (регистры 37–39: момент, время, порог 80%), Максимальный момент (адрес 16), Включение момента (адрес 40), Регистр ID (адрес 5; 254 — широковещательный), Регистр скорости шины (адрес 6; 0 = 1 Мбит/с), Цель: позиция, время, скорость (адреса 42–46) (+39 more)

### Community 128 - "«Большой мозг» Харви на ПК"
Cohesion: 0.18
Nodes (9): «Большой мозг» Харви на ПК, Голос (этап B), Запуск, Звук и картинка головы (`--head-audio`), Модель по умолчанию, Память, Протокол с головой, Тесты (+1 more)

### Community 129 - "MicListener"
Cohesion: 0.09
Nodes (12): Звук и картинка между головой и ПК — план реализации, Формат кадра (media.py), input_rate(), MicListener, texts(), FakeMicSD, FakeSD, FakeStream (+4 more)

### Community 130 - "Spk"
Cohesion: 0.10
Nodes (8): ListListener, FakeMediaServer, run_voice(), Spk, test_head_audio_waits_for_the_head_and_says_so_once(), test_head_audio_with_the_head_already_connected_does_not_wait(), test_mic_mode_listens_prints_and_speaks(), test_without_the_model_default_vision_is_switched_off_with_a_message()

### Community 132 - "test_brain_sim.py"
Cohesion: 0.18
Nodes (13): make_robot(), make_session(), run_until(), ScriptedBrain, test_brain_going_down_mid_way_does_not_stop_the_walk(), test_emote_shows_in_events(), test_fast_never_sleeps(), test_goal_home_walks_to_the_station_and_docks() (+5 more)

### Community 134 - "Review Focus"
Cohesion: 0.25
Nodes (5): Review Focus, Task 1: ThreadedBrain, Task 2: Живая сцена и цикл, Task 3: Запуск, окно, мозг в своём окне, FakePopen

### Community 136 - "test_drivers.py"
Cohesion: 0.07
Nodes (20): BMI270, init_chunks(), s16(), const(), sleep_ms(), calibration(), FakeBMI270, test_bmi270_loads_config_and_starts() (+12 more)

### Community 137 - "test_assistant.py"
Cohesion: 0.26
Nodes (23): at(), make(), reload(), say(), test_cancel_all(), test_cancel_nearest_and_says_what_remains(), test_cancel_two_timers_names_the_remaining(), test_how_much_left() (+15 more)

### Community 139 - "leg_check.py"
Cohesion: 0.10
Nodes (11): coxa_case(), coxa_metal(), leg(), s15_case_y(), s15_metal_y(), tower(), coxa_servo(), ik() (+3 more)

### Community 140 - "FakeBrain"
Cohesion: 0.12
Nodes (7): FakeBrain, FakeViewer, test_closing_the_window_stops_everything(), factory(), viewer_factory(), test_headless_fast_run_exits_zero_and_closes_brain(), factory()

### Community 141 - "VideoPump"
Cohesion: 0.36
Nodes (5): VideoPump, Как устроено, test_video_is_off_until_the_pc_asks_and_then_follows_fps(), scenario(), test_video_pump_skips_a_repeated_or_missing_frame()

### Community 142 - "FE-URT-1 — адаптер шины (таблица, конвертирована)"
Cohesion: 0.31
Nodes (9): Приводы — шинные Feetech STS (STS3215 C018 на ногах, STS3032 на кистях), FE-URT-1 — адаптер шины (таблица, конвертирована), FE-URT-1 — USB → TTL/RS485 программатор шины Feetech, Аппаратное автоматическое переключение направления полудуплекса, Драйвер CH340C, Порты SMS (RS485, 5264-4AW) и SCS (TTL, 5264-3AW), 28 × STS3032 (ноги 6 × 3, клешни 2 × 4, глаза 2), Feetech STS3032 (6 В, 4,5 кг·см) (+1 more)

### Community 143 - "BoundaryTest"
Cohesion: 0.15
Nodes (10): require(), valid_quantity(), valid_revision(), validate_print(), validate_purchase(), validate_purchase_numbers(), validate_purchase_text(), validate_stage() (+2 more)

### Community 144 - "sim_at"
Cohesion: 0.13
Nodes (15): Итог выполнения (03.11.2026) — что пошло не по плану, Поведение «Компакт мини» в симуляции по своим датчикам — план, place(), see_hand(), see_tag(), sim_at(), test_fin_does_not_hide_the_tag_from_the_camera(), test_front_sensors_see_the_table_edge_and_back_ones_do_not() (+7 more)

### Community 145 - "APIError"
Cohesion: 0.21
Nodes (4): APIError, invalid_constant(), PanelHandler, unique_object()

### Community 146 - "test_sts.py"
Cohesion: 0.19
Nodes (14): checksum(), make_packet(), parse_status(), _status(), test_echo_is_recognisable(), test_leg_ik_fk_roundtrip_and_stance(), test_packet_ping_matches_reference(), test_packet_read_position() (+6 more)

### Community 147 - "split_wake"
Cohesion: 0.27
Nodes (9): _is_name(), normalize(), sound_key(), split_wake(), test_name_by_sound(), test_normalize(), test_not_the_name(), test_sound_key() (+1 more)

### Community 148 - "__main__.py"
Cohesion: 0.10
Nodes (24): deliver(), greeting(), present(), read_lines(), read_speech(), run(), shut_down(), start_background() (+16 more)

### Community 149 - "WebcamFrames"
Cohesion: 0.24
Nodes (3): WebcamFrames, FakeCapture, test_webcam_frames_read_and_release_through_the_injected_capture()

### Community 151 - "cv2"
Cohesion: 0.21
Nodes (10): decode(), FaceFinder, picture(), test_decode_grey_jpeg(), test_decode_junk_is_none(), test_faces_come_largest_first(), test_finds_the_one_face_in_messi(), test_grey_frame_works_like_colour_and_finder_is_reusable_across_sizes() (+2 more)

### Community 152 - "Sight"
Cohesion: 0.19
Nodes (6): Sight, FakeFinder, FakeFrames, test_sight_close_closes_the_frames(), test_sight_gives_faces_with_camera_matrix_and_size(), test_sight_without_a_frame_sees_nobody_and_does_not_ask_the_finder()

### Community 153 - "SpineLink"
Cohesion: 0.17
Nodes (7): SpineLink, Port, test_spine_backoff_grows_then_resets_after_success(), opener(), Port, test_spine_link_opens_says_hello_and_reads_lines(), test_spine_link_retries_with_backoff_and_reports_loss()

### Community 154 - "test_vision.py"
Cohesion: 0.22
Nodes (18): face(), Seen, test_azimuth_matches_pinhole_geometry(), test_bearing_follows_the_face_side(), test_center_of_frame_is_straight_ahead(), test_face_above_centre_has_positive_elevation_and_left_positive_azimuth(), test_face_after_five_minutes_does_not_greet_but_after_eleven_does(), test_face_gone_for_three_seconds_sends_one_centered_look_and_forgets_bearing() (+10 more)

### Community 155 - "check.py"
Cohesion: 0.19
Nodes (11): camera_found(), cards(), has_spi(), main(), _mark(), _output(), parse_env(), _sound() (+3 more)

### Community 156 - "Rework2Test"
Cohesion: 0.17
Nodes (3): create_server(), PanelServer, Rework2Test

### Community 157 - "Схемы «Компакт мини»: проводка, токи, шина приводов"
Cohesion: 0.20
Nodes (9): dock_tower(), Выводы Pi Zero 2 W (предварительно), Выводы RP2350-Zero (предварительно), Как перестроить, Номера приводов (ID), Станция-«гнездо», Схемы «Компакт мини»: проводка, токи, шина приводов, Токи и сечения (+1 more)

### Community 159 - "test_edges_of_rules.py"
Cohesion: 0.17
Nodes (9): decode(), blocked(), adafruit_range_config(), test_deadband_is_standing(), test_decode_needs_object_with_type(), test_magnitude(), test_range_config_equals_adafruit(), test_right_side() (+1 more)

### Community 161 - "from_env"
Cohesion: 0.20
Nodes (6): from_env(), test_empty_env_gives_defaults(), test_empty_values_ignored(), test_env_overrides_brain(), test_env_overrides_media_port(), test_env_overrides_spine_and_alsa()

### Community 163 - "SimTof"
Cohesion: 0.14
Nodes (6): SimTof, tof_factory(), make(), edge_array(), Pin, test_tof_on_flat_table_matches_ray_geometry()

### Community 164 - "test_brain_link.py"
Cohesion: 0.52
Nodes (5): collect(), test_connects_and_reports_link_up(), test_goal_from_brain_arrives_in_poll(), test_offer_reaches_server_inbox(), wait_for()

### Community 166 - "LegCal"
Cohesion: 0.30
Nodes (7): LegCal, test_broken_calibration_file_falls_back_to_defaults(), test_calibration_makes_pose_g_the_middle_and_saves(), test_calibration_survives_save_and_load(), test_missing_checked_flag_means_not_checked(), test_to_pos_uses_offset_and_direction(), test_leg_calibration_mapping()

### Community 167 - "ImuEvents"
Cohesion: 0.24
Nodes (6): ImuEvents, tilt(), test_thresholds_are_strict(), test_freefall_needs_30_ms(), test_shock_and_tip(), test_tilt()

### Community 168 - "Review Focus"
Cohesion: 0.22
Nodes (8): Global Constraints, Review Focus, Task 2: Слово пробуждения и быстрые команды, Task 3: LLM через Ollama, Task 4: Сервер для головы, Task 6 (этап B, после разрешения на загрузки): голос, «Большой мозг» на ПК: голос — план реализации, Решения

### Community 170 - "Печать: этап 1 — одна нога на стенд"
Cohesion: 0.29
Nodes (6): Дальше, Крепёж (нога + стенд), Настройки печати, Печать: этап 1 — одна нога на стенд, Примерка (на настоящем приводе), Файлы (5 штук, ~25 г, ~1,5–2 ч)

### Community 175 - "Домой без ПК и в темноте — план"
Cohesion: 0.40
Nodes (4): Global Constraints, Tasks, Домой без ПК и в темноте — план, Итог выполнения (03.11.2026)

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
- **80 isolated node(s):** `requirements-extra.txt (pybullet ≥3.2.6)`, `Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться`, `CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни`, `Компакт мини: 893 г, корпус 114×88×39, 28 × STS3032`, `Станция зарядки мини: площадка с подпружиненными контактами, башенка с AprilTag и ИК-маяком` (+75 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1425 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `Pico 2 — шина приводов (README)` (2× useful, score=0.828846067)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Компакт мини — симуляция (README)` connect `Компакт мини — симуляция (README)` to `Харви — этап 1: покупки и стенд одной ноги`, `harvey_scenarios.py`, `Харви «Компакт мини»`, `Журнал решений`, `render_desk.py`, `Харви — главная заметка`, `harvey_mini_parts.py`, `harvey_mini.py`, `json`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **What connects `requirements-extra.txt (pybullet ≥3.2.6)`, `Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться`, `CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни` to the rest of the system?**
  _80 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Teleop` be split into smaller, more focused modules?**
  _Cohesion score 0.06019871420222092 - nodes in this community are weakly interconnected._
- **Why does `MediaServer` connect `MediaServer` to `«Большой мозг» Харви на ПК`, `MicListener`, `test_speech.py`, `test_media_server.py`, `__main__.py`, `HeadServer`, `RemoteMicListener`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `harvey_hand_parts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07617051013277429 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Шинный протокол Feetech STS (TTL, обратная связь по положению, нагрузке, температуре)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Нужна именно версия C018 (не C001 / C044 / C046), STS, а не SCS`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._