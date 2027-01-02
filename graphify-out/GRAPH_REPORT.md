# Graph Report - Harvey robot  (2027-01-02)

## Corpus Check
- 251 files · ~3,197,219 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 268 file(s) not represented in the graph (top: .stl 238, .bat 11, (none) 4)

## Summary
- 4996 nodes · 11467 edges · 184 communities (153 shown, 31 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1293 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `14522ac4`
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
- Журнал решений.md
- test_speech.py
- Харви — главная заметка
- test_spine.py
- harvey_layout.py
- harvey_leg_parts.py
- harvey_sim.py
- pio_uart.py
- harvey_mini_parts.py
- Харви 1.0 — питание и проводка
- Pico 2 — шина приводов (README)
- Leg
- json
- test_body.py
- test_calibrate.py
- Bench
- MicStream
- calib_jig
- Behavior
- test_head_parts.py
- harvey_terrain.py
- test_bench_pc.py
- test_report.py
- RemoteMicListener
- assistant.py
- Харви — этап 1: покупки и стенд одной ноги
- test_head.py
- get_models.py
- mujoco
- Reply
- Animator
- selftest.py
- render_desk.py
- test_station.py
- test_bench.py
- quick_reply
- Terrain
- Dialog
- test_logic.py
- test_media_server.py
- bench.py
- test_keys.py
- test_sensors.py
- test_eyes.py
- PhotoView
- struct
- test_selftest.py
- SimRobot
- ThreadedBrain
- check.py
- LegGeometry
- test_behavior.py
- test_exact.py
- harvey_head/main.py
- make_leg_assembly.py
- Gait
- MediaServer
- INA226
- MediaLink
- test_leg.py
- MiniTeleop
- test_media_link.py
- FakeServer
- Port
- media_link.py
- Pico 2 — даташит
- test_deploy.py
- Компакт мини — симуляция (README)
- test_provision.py
- station
- make_servo_guide.py
- run_bench_linux.sh
- FakeI2C
- vision.py
- Audio
- Head
- OllamaChat
- BrainLink
- coxa_bracket
- Spine
- chassis
- boxr
- README.md
- main
- harvey_grasp.py
- run_test
- provision.py
- HalfDuplexSpeaker
- subprocess
- ring
- numpy
- app.js
- Mood
- VL53L4CD
- harvey_pybullet.py
- pathlib
- export_robot.py
- run_grip_test
- math
- harvey_tail_parts.py
- FakeBus
- AdaptiveGait
- mini_brain.py
- First Make it Work
- HeadFrames
- Харви «Компакт мини»: независимая проверка проекта
- Харви — настольный робот-краб ИИ-помощник
- test_mini.py
- Clock
- test_teleop.py
- harvey_brain/protocol.py
- стенд привода/tests/conftest.py
- Memory
- test_server.py
- pytest
- test_pen
- Харви — детали стенда одной ноги (PDF)
- «Большой мозг» Харви на ПК
- FakeBrain
- Spk
- PanelAPITest
- test_brain_sim.py
- RemoteTeleop
- HeadServer
- FakePC
- test_drivers.py
- test_assistant.py
- MicListener
- leg_check.py
- test_brain_link.py
- RemoteSpeaker
- FE-URT-1 — адаптер шины (таблица, конвертирована)
- BoundaryTest
- SimBus
- APIError
- sts.py
- split_wake
- __main__.py
- build_sight
- harvey_mini.py
- cv2
- Sight
- place
- test_vision.py
- check_dock
- Rework2Test
- Комплектация мини.md
- GC9D01
- Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)
- StateStore
- eye_bracket
- Харви — запуск в Claude Code
- test_gait.py
- contact_force
- SlowListener
- .move_arm
- spine.py
- Walker
- Чек-лист: всё для стенда ноги «Компакт мини»
- Печать и сборка: одна нога на стенд, 3 привода STS3032-C036
- Session
- test_dock_tag.py
- LegFit
- Review Focus
- BodyAndClawFit
- Домой без ПК и в темноте — план
- ServoShape
- HornOnRealServo
- warm_up

## God Nodes (most connected - your core abstractions)
1. `boxr()` - 64 edges
2. `Reply` - 57 edges
3. `Behavior` - 54 edges
4. `cyl()` - 51 edges
5. `result()` - 50 edges
6. `Run` - 48 edges
7. `make()` - 44 edges
8. `Bench` - 44 edges
9. `Dialog` - 41 edges
10. `Leg` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Встроенная защита STS3215 (70 °C, 2 А / 2 с, 4–14 В)` --semantically_similar_to--> `Защиты STS3215: перегрузка, ток >2 А, напряжение 4–14 В, 70 °C`  [INFERRED] [semantically similar]
  заметки/Питание и проводка.md → документы/STS3215-C018 — даташит Feetech (12 В).pdf
- `Регистр ID (адрес 5; 254 — широковещательный)` --semantically_similar_to--> `Регистр ID (адрес 5) и блокировка EPROM`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `Цель: позиция, время, скорость (адреса 42–46)` --semantically_similar_to--> `Регистр цели 0x2A: позиция, время, скорость (6 байт)`  [INFERRED] [semantically similar]
  graphify-out/converted/Feetech — таблица регистров_c742f36f.md → документы/Feetech — протокол связи.pdf
- `10. Список для треда CAD` --references--> `calib_jig()`  [INFERRED]
  заметки/Независимая проверка 2027-01-02.md → модели/мини/harvey_mini_parts.py
- `Global Constraints` --references--> `ir_axis()`  [INFERRED]
  docs/superpowers/plans/2026-11-03-mini-behaviour.md → модели/мини/harvey_mini_parts.py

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

## Communities (184 total, 31 thin omitted)

### Community 0 - "Teleop"
Cohesion: 0.06
Nodes (18): currents(), run(), KeyReader, run_gui(), act(), close(), keyname(), norm() (+10 more)

### Community 1 - "run_gui"
Cohesion: 0.16
Nodes (8): keyname(), RemoteMini, run_gui(), close(), press(), release(), tick(), toggle_view()

### Community 2 - "test_main.py"
Cohesion: 0.16
Nodes (20): build_parser(), build_voice(), wants_models(), built_llm(), run(), test_build_voice_head_audio_uses_remote_listener_and_speaker(), test_build_voice_mic_wraps_speaker_half_duplex(), test_build_voice_text_only_loads_nothing() (+12 more)

### Community 3 - "harvey_hand_parts.py"
Cohesion: 0.04
Nodes (37): main(), pack(), assembly(), check(), finger_bar(), grip_lever(), horn_disk(), hub_pocket() (+29 more)

### Community 4 - "harvey_drawings.py"
Cohesion: 0.09
Nodes (29): box(), build(), cut(), cylx(), cyly(), cylz(), dim_circle(), dim_pts() (+21 more)

### Community 5 - "Mini"
Cohesion: 0.27
Nodes (12): Mini, fn(), test_dock(), test_turn(), test_walk(), view(), test_contact_force_on_the_floor_carries_the_weight(), test_dock_scenario() (+4 more)

### Community 6 - "harvey_body_parts.py"
Cohesion: 0.09
Nodes (15): run(), camera_assembly(), camera_mount(), check(), test(), claw_base_world(), deck(), edge_sensors() (+7 more)

### Community 7 - "Журнал решений.md"
Cohesion: 0.06
Nodes (5): Планка-фиксатор привода бедра (harvey_coxa_strap.stl), Размеры horn_top (4,8 мм) и shaft_from_end (5,7 мм) — измерить до печати, Механика: винты M2 × 6 DIN 912, шестигранник 1,5 мм; печать ~25 г PETG/PLA, стопа TPU, Перепроверка 15.10: перепечатать 4 детали, новая стойка ноги, Боковые датчики края с наклоном луча 3,5 : 1

### Community 8 - "test_speech.py"
Cohesion: 0.07
Nodes (31): input_rate(), make_vad(), model_paths(), ModelPaths, ModelsPathError, PiperSpeaker, PrintSpeaker, queue_blocks() (+23 more)

### Community 9 - "Харви — главная заметка"
Cohesion: 0.07
Nodes (46): Харви — галерея, Компоновка v2 — вид сверху (цвета по узлам), Режим «фото» (Filament PBR): песок со следами, галька, трава, Рендеры «Компакт мини» на столе 1 : 1 (Blender, Cycles), Рендеры на столе: открытая рама и мягкий кожух, Чертежи ГОСТ: ХАРВИ.01.001 Рычаг 100 мм, ХАРВИ.02.002 Ладонь кисти, Харви «Компакт» — сборка в Onshape и физическая проверка, Variable Studio «Параметры» (#coxa, #femur, #tibia, #body_*) (+38 more)

### Community 10 - "test_spine.py"
Cohesion: 0.07
Nodes (42): FakeBus, FakePort, test_fall_keeps_servos_relaxed_until_upright_for_a_while(), test_hold_message_is_accepted_and_keeps_pose(), test_jolt_that_looks_like_a_tilt_does_not_relax(), test_silent_head_relaxes_servos_after_3_s(), test_tip_over_relaxes_and_halts(), Beacon (+34 more)

### Community 11 - "harvey_layout.py"
Cohesion: 0.11
Nodes (14): check(), claw(), claw_ok(), claw_parts_chassis(), eye(), eye_ok(), flat(), inter() (+6 more)

### Community 12 - "harvey_leg_parts.py"
Cohesion: 0.12
Nodes (17): box(), coxa_bracket(), cradle(), cyl(), femur_plate(), flange_cut(), foot(), knee_sleeve() (+9 more)

### Community 13 - "harvey_sim.py"
Cohesion: 0.10
Nodes (20): arm_ik(), arm_xml(), build_xml(), eye_xml(), ik(), neutral(), pose_targets(), power() (+12 more)

### Community 15 - "harvey_mini_parts.py"
Cohesion: 0.05
Nodes (41): bearing(), body_joints(), body_report(), check_stand(), claw_assembly(), T_ay(), T_fore(), T_hand() (+33 more)

### Community 16 - "Харви 1.0 — питание и проводка"
Cohesion: 0.04
Nodes (75): Pi 5 + AI HAT+ («голова») и Pico 2 («спинной мозг»), Приводы — шинные Feetech STS (STS3215 C018 на ногах, STS3032 на кистях), 28 × STS3032 (ноги 6 × 3, клешни 2 × 4, глаза 2), Pi Zero 2 W + RP2350-Zero («спинной мозг»), Бюджет мини ≈ 115–158 тыс. ₽ (почти как «Компакт»), Питание мини: 2 × 18650 (2S, ~22 Вт·ч), DC-DC 6 В 6 А, Без ПК — «сонный питомец»: ходит, не падает, эмоции, сам заряжается, Харви — комплектация и бюджет v0.2 (+67 more)

### Community 17 - "Pico 2 — шина приводов (README)"
Cohesion: 0.07
Nodes (21): Raspberry Pi Pico 2 H (Joyful Chip Store) + кабель micro-USB, now_s(), run(), FakeUart, main(), Pico 2 — шина приводов (README), Замер 12: три привода на шине от Pico 2, 10 мин, обмен ≤ 1 мс, Подключение Pico 2 к Waveshare Bus Servo Adapter (GP0 TX, GP1 RX, перемычки на UART, 6 В 3 А) (+13 more)

### Community 18 - "Leg"
Cohesion: 0.10
Nodes (3): clamp(), Leg, test_center_all_with_empty_bus_records_nothing()

### Community 19 - "json"
Cohesion: 0.07
Nodes (22): BackupChat, cloud_settings(), post_json(), user_variable(), YandexChat, post_json(), build_llm(), _json_object() (+14 more)

### Community 20 - "test_body.py"
Cohesion: 0.14
Nodes (18): DockCamera, make(), run(), Spine, tel(), test_a_goal_turns_into_walking_commands(), test_body_passes_goal_data_to_the_behaviour(), test_dock_camera_finds_the_tag_a_few_times_a_second() (+10 more)

### Community 21 - "test_calibrate.py"
Cohesion: 0.06
Nodes (24): compute(), load_pose(), main(), pose_a(), read_positions(), run(), wrap(), _firmware_dir() (+16 more)

### Community 22 - "Bench"
Cohesion: 0.13
Nodes (4): Bench, measure_servo(), test_servo_dimensions_all_skipped_write_no_file(), test_servo_dimensions_go_to_report_and_file()

### Community 23 - "MicStream"
Cohesion: 0.13
Nodes (24): MicStream, SpeakerStream, fake_popen(), pcm(), test_failed_aplay_does_not_leave_the_mic_muted(), scenario(), test_garbage_closes_the_connection_and_it_comes_back(), scenario() (+16 more)

### Community 24 - "calib_jig"
Cohesion: 0.08
Nodes (11): Журнал решений, Связанные заметки, calib_feet(), calib_jig(), calib_zj(), check(), check_calib(), claw_ok() (+3 more)

### Community 25 - "Behavior"
Cohesion: 0.04
Nodes (7): away_from(), Behavior, clip(), short_way(), test_critical_battery_lies_down_then_relaxes(), test_fall_and_tip_stop_the_current_goal(), test_lone_tip_event_without_halt_does_not_interrupt()

### Community 26 - "test_head_parts.py"
Cohesion: 0.14
Nodes (8): load_vendor_init(), display(), FakeDC, FakeSpi, press(), test_init_sends_commands_with_dc_low_and_data_with_dc_high(), test_show_sets_full_window_and_streams_frame_in_chunks(), test_vendor_init_is_parsed_completely()

### Community 27 - "harvey_terrain.py"
Cohesion: 0.04
Nodes (45): _last_section(), _re(), _child(), near_plane(), world_model(), yaw_of(), main(), world_model() (+37 more)

### Community 28 - "test_bench_pc.py"
Cohesion: 0.10
Nodes (20): board_files(), _collect(), _detail(), find_port(), link_check(), link_report(), main(), mpremote() (+12 more)

### Community 29 - "test_report.py"
Cohesion: 0.12
Nodes (15): _header(), _log_sheet(), _results_sheet(), verdict_fill(), write(), test_column_widths(), test_default_title_is_the_sts3215_bench(), test_empty_report_still_opens() (+7 more)

### Community 30 - "RemoteMicListener"
Cohesion: 0.13
Nodes (12): RemoteMicListener, FakeASR, FakeMedia, FakeVAD, pcm_frame(), test_remote_mic_blocks_are_float32_scaled(), test_remote_mic_drops_audio_while_head_speaks_and_marks_the_end(), test_remote_mic_listener_hears_home_command_through_the_real_media_link() (+4 more)

### Community 31 - "assistant.py"
Cohesion: 0.09
Nodes (31): _after_span(), _is_timer(), _lower_first(), _clock_at(), _component(), _day_part(), _next_moment(), parse_clock() (+23 more)

### Community 32 - "Харви — этап 1: покупки и стенд одной ноги"
Cohesion: 0.08
Nodes (36): STS3032-C036 — даташит Feetech (6 В), STS3215-C018 — даташит Feetech (12 В), Документы — даташиты и PDF, FE-URT-1 — адаптер шины (xlsx), Feetech — таблица регистров (xlsx), Проверить на стенде до заказа 30 приводов: нагрев бедра, размеры, ток, дисплей, видео, STS3032-C036 — 3 280 ₽ (Feetech Official Store), 4 170 ₽ (Ozon), Первые тесты мини: 4 × STS3032, URT-1, стенд одной ноги (~25 г печати) (+28 more)

### Community 33 - "test_head.py"
Cohesion: 0.08
Nodes (18): backoff(), SpineLink, Port, test_spine_backoff_grows_then_resets_after_success(), opener(), Brain, Display, head() (+10 more)

### Community 34 - "get_models.py"
Cohesion: 0.19
Nodes (12): Asset, fetch(), main(), plan(), Resp, test_destinations_are_inside_models_dir(), test_fetch_rejects_a_tiny_file_as_an_lfs_pointer(), test_fetch_saves_yunet_into_the_vision_folder() (+4 more)

### Community 35 - "mujoco"
Cohesion: 0.10
Nodes (22): eye_force(), trial(), edge_sensor(), feet_x(), sc_battery(), sc_edge(), sc_failure(), sc_obstacles() (+14 more)

### Community 36 - "Reply"
Cohesion: 0.10
Nodes (19): Assistant, _at_span(), _clock_text(), parse_reply(), Reply, to_head(), trim_say(), test_broken_json_is_text_and_empty_is_blank() (+11 more)

### Community 37 - "Animator"
Cohesion: 0.29
Nodes (8): Animator, animation(), test_blink_ends_exactly_after_its_duration(), test_glance_moves_gaze_in_small_steps_and_reschedules(), test_transition_starts_from_current_look(), test_animator_moves_smoothly_and_blinks(), test_asleep_does_not_blink(), test_look_at_is_clamped()

### Community 38 - "selftest.py"
Cohesion: 0.08
Nodes (18): Beacon, handler(), const(), sleep_ms(), ticks_diff(), ticks_ms(), ticks_us(), build() (+10 more)

### Community 39 - "render_desk.py"
Cohesion: 0.06
Nodes (38): v2 «Компакт» (метка v2-kompakt, ветка kompakt), сохранена 16.10.2026, Круглые дисплеи-глаза GC9A01 1,28″, Версия корпуса «Компакт», Глаза на стебельках с магнитной муфтой, Панцирь 150 × 140 × 70 мм и поднос на спине 87 × 105 мм, Управление мини с клавиатуры (harvey_mini_teleop.py, run_mini_windows.bat): Filament PBR, физика в отдельном процессе, «Компакт мини» — компоновка, 4 вида (перспектива, сверху, спереди, сбоку), Компакт мини: шесть ног, две клешни, глаза-стебельки с круглыми дисплеями, без хвоста (+30 more)

### Community 40 - "test_station.py"
Cohesion: 0.15
Nodes (8): main(), run(), Led, test_carrier_is_38_khz_at_a_third(), test_left_and_right_take_turns_with_their_own_burst_length(), test_never_both_leds_at_once(), test_tsop382_limits(), timeline()

### Community 41 - "test_bench.py"
Cohesion: 0.04
Nodes (72): heat_abort(), heat_ok(), model_label(), scaled_lsb(), scan_note(), answer(), result(), big() (+64 more)

### Community 42 - "quick_reply"
Cohesion: 0.21
Nodes (11): _has(), quick_reply(), wants_action(), test_command_inside_word_is_not_command(), test_cue_inside_word_is_not_action(), test_goals(), test_no_action_wanted(), test_no_command() (+3 more)

### Community 44 - "Dialog"
Cohesion: 0.15
Nodes (26): Task 5: Диалог и текстовый режим, Dialog, FakeLLM, FakeWatcher, GoalLLM, helper(), test_action_request_keeps_goal(), test_assistant_answers_without_llm() (+18 more)

### Community 45 - "test_logic.py"
Cohesion: 0.09
Nodes (22): axis_side(), bearing(), code_of(), baseline(), EdgeArray, is_edge(), battery_level(), test_beacon_visible_from_exactly_seen_min() (+14 more)

### Community 46 - "test_media_server.py"
Cohesion: 0.15
Nodes (27): connect(), disconnect(), FakeProc, run_with_server(), Sink, test_a_new_head_replaces_the_old_one_and_bad_control_is_ignored(), scenario(), test_audio_from_the_head_lands_in_the_queue() (+19 more)

### Community 47 - "bench.py"
Cohesion: 0.09
Nodes (18): compact_actions(), main(), mini_actions(), whole_leg(), open_bench(), parse_args(), release(), run_menu() (+10 more)

### Community 48 - "test_keys.py"
Cohesion: 0.11
Nodes (10): shared(), test_eye_keys(), test_fast_and_space(), test_grip_limit_steps_and_bounds(), test_hex_prism_and_tip_meshes(), test_pitch_is_limited_to_12_degrees(), test_presets(), test_walk_keys_add_up_and_release() (+2 more)

### Community 49 - "test_sensors.py"
Cohesion: 0.05
Nodes (41): _body_ray(), _first_body(), _in_frame(), irradiance(), leds_world(), place(), _ray(), receiver_sees() (+33 more)

### Community 50 - "test_eyes.py"
Cohesion: 0.13
Nodes (17): blend(), lerp(), _lids(), Look, render(), to_rgb565(), sheet(), pupil_x() (+9 more)

### Community 52 - "struct"
Cohesion: 0.12
Nodes (20): FrameReader, pump_out(), MediaError, pack(), speech_frames(), stereo32_to_mono16(), test_bad_control_values_are_ignored(), scenario() (+12 more)

### Community 53 - "test_selftest.py"
Cohesion: 0.05
Nodes (25): sleep_us(), beacon_loopback(), generate(), emulate_tsop(), pio_burst(), uart_loopback(), test_beacon_counts_codes_per_receiver_per_window(), FakePio (+17 more)

### Community 54 - "SimRobot"
Cohesion: 0.07
Nodes (31): all_scenarios(), hand_dist_mm(), miss_mm(), NoCamera, scenario_behind_station(), scenario_hand(), scenario_hand_beyond_edge(), scenario_home() (+23 more)

### Community 55 - "ThreadedBrain"
Cohesion: 0.15
Nodes (4): ThreadedBrain, pair(), ServerThread, test_without_server_is_quiet_and_closes_fast()

### Community 56 - "check.py"
Cohesion: 0.06
Nodes (35): Task 3: check.py и README, from_env(), brain_reachable(), camera_found(), cards(), has_spi(), main(), _mark() (+27 more)

### Community 58 - "test_behavior.py"
Cohesion: 0.11
Nodes (38): approach(), lie_down(), pad_then_tower(), Run, tel(), test_approach_losing_the_beams_goes_back_to_finding_the_axis(), test_bat_low_goes_home(), test_charging_current_alone_means_docked() (+30 more)

### Community 59 - "test_exact.py"
Cohesion: 0.13
Nodes (10): TouchDetector, golden_path(), test_eye_matches_golden(), test_repeated_press_and_release_are_ignored(), test_stroke_window_is_inclusive(), test_tap_and_hold_limits_are_inclusive(), test_two_fingers_are_not_a_tap(), test_short_touch_is_tap_long_is_hold() (+2 more)

### Community 60 - "harvey_head/main.py"
Cohesion: 0.24
Nodes (4): picamera(), open_eyes(), hardware(), NoSpine

### Community 61 - "make_leg_assembly.py"
Cohesion: 0.07
Nodes (37): assert_matrix(), check_cable(), check_coxa_insertion(), check_foot(), check_full_servos(), check_roots(), check_screws(), main() (+29 more)

### Community 62 - "Gait"
Cohesion: 0.08
Nodes (14): foot_targets(), Gait, Geometry, leg_ik(), load(), neutral(), Голова «Компакт мини» — Pi Zero 2 W, Калибровка нулей приводов (+6 more)

### Community 63 - "MediaServer"
Cohesion: 0.14
Nodes (5): pick_media(), MediaServer, main(), test_audio_queue_is_bounded_and_drops_the_oldest(), test_queue_type()

### Community 64 - "INA226"
Cohesion: 0.14
Nodes (9): INA226, signed16(), ina(), FakeINA226, test_ina226_configures_and_reads_battery(), test_ina226_low_battery_alert(), test_ina226_missing_raises(), test_ina226_negative_current_while_charging() (+1 more)

### Community 65 - "MediaLink"
Cohesion: 0.16
Nodes (5): Task 2: Голова — MediaLink, микрофон, динамик, камера, MediaLink, test_audio_queue_keeps_only_the_last_50_frames(), test_speech_without_start_is_ignored_and_new_start_drops_the_unfinished_phrase(), test_video_queue_keeps_only_the_last_2_frames()

### Community 66 - "test_leg.py"
Cohesion: 0.05
Nodes (33): abort_reason(), direction(), gait_ok(), LegCal, middle_offset(), parse_grams(), stall_current(), stance_ok() (+25 more)

### Community 68 - "test_media_link.py"
Cohesion: 0.13
Nodes (9): Cfg, popen(), FakeProc, MicRig, Sink, test_mic_backoff_resets_after_30_seconds_of_healthy_capture(), test_mic_close_during_backoff_starts_no_new_arecord(), test_mic_popen_failure_is_retried_with_backoff() (+1 more)

### Community 69 - "FakeServer"
Cohesion: 0.19
Nodes (13): FakeServer, FakeSight, run_vision(), settle(), test_eyes_follow_the_face_and_greeting_is_spoken_once(), test_greeting_uses_the_name_from_memory(), test_look_at_me_with_a_visible_face_sends_turn_with_the_bearing(), test_look_at_me_with_the_face_on_the_right_turns_right() (+5 more)

### Community 71 - "media_link.py"
Cohesion: 0.10
Nodes (11): build_media(), Media, play_cmd(), record_cmd(), VideoPump, Как устроено, test_build_media_wires_mic_speaker_and_pump_and_closes(), test_commands() (+3 more)

### Community 72 - "Pico 2 — даташит"
Cohesion: 0.15
Nodes (15): AI HAT+ — краткое описание, Raspberry Pi AI HAT+ (13/26 TOPS), Ускоритель Hailo-8 / Hailo-8L (NPU), Связь AI HAT+ по PCIe Gen 3, Pico 2 — даташит, Служебные GPIO23/24/25/29 (SMPS PS, VBUS sense, LED, VSYS/3), MicroPython на Pico 2, Питание Pico 2: VSYS 1,8–5,5 В, SMPS RT6150, 3V3 ≤ 300 мА (+7 more)

### Community 73 - "test_deploy.py"
Cohesion: 0.14
Nodes (18): default_brain(), files(), main(), make_tar(), repo_root(), ssh_commands(), rel(), test_default_brain_is_this_pc() (+10 more)

### Community 74 - "Компакт мини — симуляция (README)"
Cohesion: 0.15
Nodes (18): Скриншот: вид глазами Харви (мини), Камера Module 3 Wide — вид глазами Харви (клавиша V), Скриншот: мини на столе среди предметов, Реквизит рабочего стола (ручки, карандаш, блокнот, кейс наушников, книга, лампа, ноутбук), Скриншот: приветствие правой клешнёй (мини), Жест «привет» — клешня поднята вверх, Скриншот: Компакт мини на рабочем столе, Модель Харви «Компакт мини» в MuJoCo (шесть ног, две клешни, глаза-стебельки, без хвоста) (+10 more)

### Community 75 - "test_provision.py"
Cohesion: 0.10
Nodes (30): edit_config(), home_of(), main(), unit_text(), _without_block(), FakeFs, MissingGroupRunner, run_plan() (+22 more)

### Community 76 - "station"
Cohesion: 0.33
Nodes (8): charged(), station(), tag(), test_home_in_the_dark_by_the_two_led_beacon(), test_home_in_the_dark_holds_the_axis_against_drift(), test_home_in_the_light_with_the_tag(), test_tag_in_view_faces_the_station_first(), wrap()

### Community 77 - "make_servo_guide.py"
Cohesion: 0.07
Nodes (58): board_page(), chain_page(), cover(), main(), make_preview(), new_page(), plan_page(), psu_page() (+50 more)

### Community 79 - "FakeI2C"
Cohesion: 0.07
Nodes (15): decode(), i2c_scan(), FakeI2C, FakePin, FakeVL53L4CD, test_vl53l4cd_wrong_model_raises(), adafruit_range_config(), test_battery_boundaries() (+7 more)

### Community 80 - "vision.py"
Cohesion: 0.13
Nodes (4): Face, gaze(), _unit(), Watcher

### Community 81 - "Audio"
Cohesion: 0.27
Nodes (6): Global Constraints, Audio, play_cmd(), record_cmd(), test_audio_reports_failure(), test_audio_commands_and_amp_gating()

### Community 82 - "Head"
Cohesion: 0.09
Nodes (14): Global Constraints, Мозг ведёт Харви в симуляции — план реализации, Body, Head, run(), Spine, test_body_sends_relax_instead_of_joint_targets(), test_head_passes_the_goal_from_the_pc_and_ticks_the_body() (+6 more)

### Community 83 - "OllamaChat"
Cohesion: 0.21
Nodes (10): OllamaChat, Fake, system_messages(), test_about_is_second_system_message(), test_empty_about_adds_nothing_and_is_read_every_time(), test_fallback(), test_history_limited(), test_payload_and_reply() (+2 more)

### Community 84 - "BrainLink"
Cohesion: 0.07
Nodes (23): Global Constraints, Review Focus, Task 2: Слово пробуждения и быстрые команды, Task 3: LLM через Ollama, Task 4: Сервер для головы, Task 6 (этап B, после разрешения на загрузки): голос, «Большой мозг» на ПК: голос — план реализации, Решения (+15 more)

### Community 85 - "coxa_bracket"
Cohesion: 0.05
Nodes (31): 0. Что уже есть (заказ этапа 1 «Компакта») и что докупить для тестов мини, 1. Первые тесты (купить сначала — до остальных 26 приводов), 3. 3D-печать, Харви «Компакт мини» — что купить и что напечатать, body_slab(), coxa_bracket(), disk_on_horn(), dock_pad() (+23 more)

### Community 86 - "Spine"
Cohesion: 0.07
Nodes (21): 4. Край стола: расчёт геометрии и вывод, Только описано, Что понимает, RP2350-Zero — «спинной мозг» «Компакт мини», Залить на плату, Проверить на стенде, Проверка на ПК, Связь с Pi (+13 more)

### Community 88 - "chassis"
Cohesion: 0.08
Nodes (15): body_assembly_path(), body_plug_space(), chassis(), check_beacon(), coxa_servo_leg(), coxa_servos(), edge_sensors(), fixed_parts() (+7 more)

### Community 90 - "boxr"
Cohesion: 0.05
Nodes (42): pad_pair(), s15_case(), s15_metal(), s32_case(), s32_metal(), scene(), arm_plate(), base() (+34 more)

### Community 91 - "README.md"
Cohesion: 0.08
Nodes (24): Ветки, Ветки kompakt (v2-kompakt) и kompakt-mini, Карта проекта (graphify), Качество кода (ub-mode + superpowers), Ключевые решения, Правила работы, Структура папки, Текущий этап (+16 more)

### Community 92 - "main"
Cohesion: 0.19
Nodes (9): main(), FakeLLM, test_ctrl_c_ends(), test_explicit_vision_without_the_model_stops_with_exit_code_2(), test_head_event_is_spoken(), test_non_ascii_models_path_exits_with_message(), test_voice_flag_speaks_in_text_mode(), test_warm_failed_message() (+1 more)

### Community 93 - "harvey_grasp.py"
Cohesion: 0.22
Nodes (12): build(), build_cup(), finger_mid(), G, obj_forces(), path(), pen_test(), phone_test() (+4 more)

### Community 94 - "run_test"
Cohesion: 0.28
Nodes (3): run_test(), note(), pos()

### Community 95 - "provision.py"
Cohesion: 0.12
Nodes (14): main(), _add_groups(), action(), _config_steps(), env_text(), Fs, groups_to_add(), _missing_config() (+6 more)

### Community 96 - "HalfDuplexSpeaker"
Cohesion: 0.15
Nodes (5): HalfDuplexSpeaker, Log, test_half_duplex_pauses_waits_tail_then_resumes(), test_half_duplex_resumes_even_if_playback_fails(), Voice

### Community 97 - "subprocess"
Cohesion: 0.11
Nodes (9): escape(), filters(), main(), bench_sheet(), bus_buffer(), pi_sheet(), power_sheet(), render() (+1 more)

### Community 98 - "ring"
Cohesion: 0.19
Nodes (7): belly(), leg_post(), ring(), ring_outline(), sleeve_leg(), sleeves_world(), to_leg()

### Community 99 - "numpy"
Cohesion: 0.07
Nodes (25): build_tail(), legs_push(), rel(), T, tail_ik(), tail_move(), test_handover(), test_pick_place() (+17 more)

### Community 100 - "app.js"
Cohesion: 0.13
Nodes (40): api(), attentionItem(), byId(), element(), exportState(), field(), formatRub(), loadState() (+32 more)

### Community 101 - "Mood"
Cohesion: 0.18
Nodes (11): Task 1: Каркас, характер и разбор ответа, Mood, Reaction, test_equal_priority_replaces_and_expired_is_replaced_by_anything(), test_reaction_ends_exactly_on_time(), test_sleepy_and_asleep_exactly_at_limits(), test_boredom_sleepy_then_asleep(), test_brain_emote() (+3 more)

### Community 102 - "VL53L4CD"
Cohesion: 0.29
Nodes (4): sensors(), test_vl53l4cd_init_measure_and_new_address(), test_ready_follows_interrupt_polarity(), VL53L4CD

### Community 103 - "harvey_pybullet.py"
Cohesion: 0.25
Nodes (7): inertial(), PB, stand(), urdf(), walk(), Сверка во втором движке PyBullet, requirements-extra.txt (pybullet ≥3.2.6)

### Community 104 - "pathlib"
Cohesion: 0.12
Nodes (16): WholeRobot, allowed_hosts_for(), get_or_create_token(), hostname_lan_address(), invalid_constant(), is_routable(), lan_address(), main() (+8 more)

### Community 106 - "export_robot.py"
Cohesion: 0.19
Nodes (12): Мягкий вариант: графитовый скруглённый панцирь (soft_cover), claws(), coxa_servo_split(), frame(), leg_servo_split(), legs(), robot(), s15_split() (+4 more)

### Community 108 - "math"
Cohesion: 0.09
Nodes (20): assets(), bodies(), _hex_mesh(), _hex_ring(), _hex_tip_mesh(), _mesh(), back_cover(), bumper() (+12 more)

### Community 109 - "harvey_tail_parts.py"
Cohesion: 0.16
Nodes (11): arm_plate(), base(), cup(), cup_holder(), elbow_sleeve(), forearm(), j2_cols(), link_parts() (+3 more)

### Community 111 - "FakeBus"
Cohesion: 0.13
Nodes (6): FakeBus, BusError, le16(), SerialBus, test_scan_survives_a_servo_that_does_not_answer_model(), no_answer()

### Community 113 - "mini_brain.py"
Cohesion: 0.13
Nodes (14): brain_command(), brain_dir(), _find_dir(), main(), parse_args(), run_loop(), running(), shutdown() (+6 more)

### Community 114 - "First Make it Work"
Cohesion: 0.07
Nodes (29): Architecture, Attack the Premise, Boundary Discipline, Build the Lever, Commit and Push, Crapper, Dryer, First Make it Work (+21 more)

### Community 115 - "HeadFrames"
Cohesion: 0.21
Nodes (6): HeadFrames, FakeMedia, jpeg(), test_head_frame_is_used_while_fresh(), test_head_frame_older_than_a_second_is_ignored(), test_no_head_frame_and_junk_frame_give_none()

### Community 116 - "Харви «Компакт мини»: независимая проверка проекта"
Cohesion: 0.10
Nodes (19): 10. Список для треда CAD, 11. Что осталось непроверенным, 12. Что лежит в папке, 13. Источники, 1. Неудобное первым, 2. Что проверено и как, 3. Размеры, масса, физика, 5. Скрипты: найденные ошибки (+11 more)

### Community 117 - "Харви — настольный робот-краб ИИ-помощник"
Cohesion: 0.18
Nodes (10): Ветки, Карта проекта (graphify), Качество кода (ub-mode + superpowers), Ключевые решения, Правила работы, Разработка в облаке, Структура папки, Текущий этап (+2 more)

### Community 118 - "test_mini.py"
Cohesion: 0.16
Nodes (14): arm_fk(), neutral(), test_edge(), foot_world(), mini(), test_28_servos_all_in_the_model(), test_arm_ik_fk_roundtrip(), test_edge_margins_are_positive() (+6 more)

### Community 119 - "Clock"
Cohesion: 0.14
Nodes (11): Clock, run_clocked(), input_fn(), test_clock_question_does_not_use_llm(), test_home_option_and_env(), test_llm_gets_memory_about(), fake_chat(), test_memory_survives_restart_and_feeds_llm() (+3 more)

### Community 122 - "стенд привода/tests/conftest.py"
Cohesion: 0.10
Nodes (9): FakeLegBus, FakeServo, Profile, Режим без железа (SIM): имитация привода, bench(), bus(), calibrated(), in_tmp() (+1 more)

### Community 123 - "Memory"
Cohesion: 0.09
Nodes (18): Global Constraints, Review Focus, Task 1: Числа и время, Task 2: Помощник и память, Task 3: Подключение к диалогу, LLM и запуску, Харви-помощник: время, таймеры, напоминания, память — план реализации, Task 3: Подключение в мозге, _is_timer() (+10 more)

### Community 124 - "test_server.py"
Cohesion: 0.32
Nodes (11): _both_directions(), connect(), disconnect(), _head_dir(), _reconnect(), run_with_server(), _send_without_heads(), test_both_directions() (+3 more)

### Community 125 - "pytest"
Cohesion: 0.21
Nodes (12): beacon_at(), f(), test_home_centering_cancels_the_beacon_delay(), test_home_turns_to_face_the_beacon(), test_look_turns_a_full_circle_with_six_pauses_then_idles(), test_look_turns_by_the_gyro_even_when_the_body_lags(), test_old_goals_still_start_as_before(), test_turn_170_and_minus_170_take_the_short_way_not_340_degrees() (+4 more)

### Community 126 - "test_pen"
Cohesion: 0.18
Nodes (10): test_pen(), test_stand(), test_tip(), test_wipe(), test_load_ignores_joints_without_samples(), test_load_report_in_percent_of_rated_and_stall(), test_pen_scenario(), test_stand_scenario() (+2 more)

### Community 127 - "Харви — детали стенда одной ноги (PDF)"
Cohesion: 0.06
Nodes (47): Feetech — таблица регистров (конвертирована), Блокировка записи EPROM (адрес 48), Защита от перегрузки (регистры 37–39: момент, время, порог 80%), Максимальный момент (адрес 16), Включение момента (адрес 40), Регистр ID (адрес 5; 254 — широковещательный), Регистр скорости шины (адрес 6; 0 = 1 Мбит/с), Цель: позиция, время, скорость (адреса 42–46) (+39 more)

### Community 128 - "«Большой мозг» Харви на ПК"
Cohesion: 0.09
Nodes (16): Global Constraints, Review Focus, Task 1: vision.py, Task 2: Голова — поворот к человеку, Зрение на ПК: лица — план реализации, «Большой мозг» Харви на ПК, Голос (этап B), Запуск (+8 more)

### Community 129 - "FakeBrain"
Cohesion: 0.12
Nodes (7): FakeBrain, FakeViewer, test_closing_the_window_stops_everything(), factory(), viewer_factory(), test_headless_fast_run_exits_zero_and_closes_brain(), factory()

### Community 130 - "Spk"
Cohesion: 0.10
Nodes (8): ListListener, FakeMediaServer, run_voice(), Spk, test_head_audio_waits_for_the_head_and_says_so_once(), test_head_audio_with_the_head_already_connected_does_not_wait(), test_mic_mode_listens_prints_and_speaks(), test_without_the_model_default_vision_is_switched_off_with_a_message()

### Community 132 - "test_brain_sim.py"
Cohesion: 0.18
Nodes (13): make_robot(), make_session(), run_until(), ScriptedBrain, test_brain_going_down_mid_way_does_not_stop_the_walk(), test_emote_shows_in_events(), test_fast_never_sleeps(), test_goal_home_walks_to_the_station_and_docks() (+5 more)

### Community 134 - "HeadServer"
Cohesion: 0.16
Nodes (7): Review Focus, Task 1: ThreadedBrain, Task 2: Живая сцена и цикл, Task 3: Запуск, окно, мозг в своём окне, HeadServer, main(), FakePopen

### Community 136 - "test_drivers.py"
Cohesion: 0.07
Nodes (19): BMI270, init_chunks(), s16(), calibration(), imu(), FakeBMI270, test_bmi270_loads_config_and_starts(), test_bmi270_missing_raises() (+11 more)

### Community 137 - "test_assistant.py"
Cohesion: 0.26
Nodes (23): at(), make(), reload(), say(), test_cancel_all(), test_cancel_nearest_and_says_what_remains(), test_cancel_two_timers_names_the_remaining(), test_how_much_left() (+15 more)

### Community 138 - "MicListener"
Cohesion: 0.12
Nodes (7): MicListener, FakeMicSD, FakeSD, FakeStream, test_mic_listener_drops_blocks_while_paused_and_marks_resume(), test_mic_listener_skips_empty_text(), test_mic_listener_yields_text_for_vad_segment_and_stops_on_close()

### Community 139 - "leg_check.py"
Cohesion: 0.13
Nodes (11): coxa_case(), coxa_metal(), leg(), s15_case_y(), s15_metal_y(), tower(), coxa_servo(), ik() (+3 more)

### Community 140 - "test_brain_link.py"
Cohesion: 0.20
Nodes (7): RetryLink, collect(), test_connects_and_reports_link_up(), test_goal_from_brain_arrives_in_poll(), test_offer_reaches_server_inbox(), test_retry_pause_is_capped_at_five_seconds(), wait_for()

### Community 141 - "RemoteSpeaker"
Cohesion: 0.15
Nodes (8): Review Focus, Task 1: Формат кадров, Task 3: Мозг — MediaServer, звук головы, Звук и картинка между головой и ПК — план реализации, Формат кадра (media.py), RemoteSpeaker, Звук и картинка головы (`--head-audio`), test_remote_speaker_sends_int16_pcm_with_its_rate()

### Community 142 - "FE-URT-1 — адаптер шины (таблица, конвертирована)"
Cohesion: 0.70
Nodes (5): FE-URT-1 — адаптер шины (таблица, конвертирована), FE-URT-1 — USB → TTL/RS485 программатор шины Feetech, Аппаратное автоматическое переключение направления полудуплекса, Драйвер CH340C, Порты SMS (RS485, 5264-4AW) и SCS (TTL, 5264-3AW)

### Community 143 - "BoundaryTest"
Cohesion: 0.16
Nodes (10): require(), valid_quantity(), valid_revision(), validate_print(), validate_purchase(), validate_purchase_numbers(), validate_purchase_text(), validate_stage() (+2 more)

### Community 144 - "SimBus"
Cohesion: 0.13
Nodes (12): Global Constraints, Review Focus, Task 2: имитации датчиков и шин для настоящего `Spine`, Task 3: робот в симуляции целиком, Task 4: поведение (голова), Task 5: сценарии с нормами, Task 6: документы и проверка качества, Итог выполнения (03.11.2026) — что пошло не по плану (+4 more)

### Community 146 - "sts.py"
Cohesion: 0.08
Nodes (21): checksum(), make_packet(), parse_status(), Servo, State, to_signed(), u16(), _status() (+13 more)

### Community 147 - "split_wake"
Cohesion: 0.27
Nodes (9): _is_name(), normalize(), sound_key(), split_wake(), test_name_by_sound(), test_normalize(), test_not_the_name(), test_sound_key() (+1 more)

### Community 148 - "__main__.py"
Cohesion: 0.10
Nodes (13): deliver(), greeting(), present(), read_lines(), read_speech(), run(), shut_down(), start_background() (+5 more)

### Community 149 - "build_sight"
Cohesion: 0.15
Nodes (5): build_sight(), VisionError, WebcamFrames, FakeCapture, test_webcam_frames_read_and_release_through_the_injected_capture()

### Community 150 - "harvey_mini.py"
Cohesion: 0.21
Nodes (7): build_xml(), dock_xml(), joint_names(), leg_ik(), load_assets(), torso_mass(), _vis()

### Community 151 - "cv2"
Cohesion: 0.18
Nodes (10): decode(), FaceFinder, picture(), test_decode_grey_jpeg(), test_decode_junk_is_none(), test_faces_come_largest_first(), test_finds_the_one_face_in_messi(), test_grey_frame_works_like_colour_and_finder_is_reusable_across_sizes() (+2 more)

### Community 152 - "Sight"
Cohesion: 0.19
Nodes (6): Sight, FakeFinder, FakeFrames, test_sight_close_closes_the_frames(), test_sight_gives_faces_with_camera_matrix_and_size(), test_sight_without_a_frame_sees_nobody_and_does_not_ask_the_finder()

### Community 153 - "place"
Cohesion: 0.18
Nodes (5): fixed_jaw(), front_cut(), front_strips(), yaw_drop(), place()

### Community 154 - "test_vision.py"
Cohesion: 0.21
Nodes (18): direction(), face(), Seen, test_azimuth_matches_pinhole_geometry(), test_bearing_follows_the_face_side(), test_center_of_frame_is_straight_ahead(), test_face_above_centre_has_positive_elevation_and_left_positive_azimuth(), test_face_after_five_minutes_does_not_greet_but_after_eleven_does() (+10 more)

### Community 155 - "check_dock"
Cohesion: 0.20
Nodes (4): check_dock(), dock_cover(), dock_pogo(), leg_pose_for_drop()

### Community 156 - "Rework2Test"
Cohesion: 0.17
Nodes (3): create_server(), PanelServer, Rework2Test

### Community 157 - "Комплектация мини.md"
Cohesion: 0.06
Nodes (36): UART, Waveshare Bus Servo Adapter (A) — проверенные сведения, Питание — почему STS3032 пока не включаем, Харви «Компакт мини», Задачи мини: протереть стол, подать ручку, общаться, сам заряжаться, Зарядка мини: латунные пластины на брюхе + станция с AprilTag и ИК-маяком, Масса мини 893 г (560 г — приводы); цель ≤ 0,8 кг не достигнута, CAD-проверка мини (harvey_mini_parts.py): 0 столкновений, 332 позы клешни (+28 more)

### Community 159 - "Компоновка v2, вид сверху (поза «стоит, клешни поджаты»)"
Cohesion: 0.33
Nodes (6): Компоновка v2, вид сверху (поза «стоит, клешни поджаты»), Глаза-стебельки на передних углах рамы (~x 90, y ±80 мм), Зоны движения: ноги ±20° в основании, клешни поворот ±15°, хвост ±60°, Плечи клешней спереди (x≈105, y≈±30 мм), Хвост позади рамы (x≈−80 мм), Электроника в центре рамы (жёлтые блоки)

### Community 161 - "eye_bracket"
Cohesion: 0.20
Nodes (9): eye_bracket(), Винты M2 (без стебельков глаз, крышки и стенда), Как собрано, Модель привода, Правила движения (проверены, их соблюдают симуляция и прошивка), Проверка, Провода (расчёт, на железе не проверено), Размеры (+1 more)

### Community 162 - "Харви — запуск в Claude Code"
Cohesion: 0.20
Nodes (9): 1. Что сделать сначала, 2. Состояние на момент переноса, 4. Структура проекта, 5. Окружения и внешние ресурсы, 6. Стандартные проверки (PowerShell), 7. Правила безопасности и работы, 8. Первое сообщение для Claude Code, Проверка переноса 2026-12-31 (+1 more)

### Community 163 - "test_gait.py"
Cohesion: 0.16
Nodes (12): project_file(), fk(), legs(), test_a_turn_command_turns_the_feet_the_commanded_way(), test_claws_tucked_grips_and_eyes_straight(), test_geometry_is_the_same_cad_export_the_simulation_uses(), test_leg_ik_puts_the_foot_where_asked(), test_lie_lowers_the_body_13_mm_at_20_mm_per_second() (+4 more)

### Community 164 - "contact_force"
Cohesion: 0.25
Nodes (6): Task 1: общая походка по команде скорости и стол с краями, contact_force(), table_xml(), hand_xml(), world_xml(), test_table_has_edges()

### Community 165 - "SlowListener"
Cohesion: 0.22
Nodes (3): SlowListener, test_head_audio_turns_vision_on_by_default_and_asks_the_head_for_video(), test_stale_head_frame_is_not_a_face_right_now()

### Community 166 - ".move_arm"
Cohesion: 0.22
Nodes (4): arm_ik(), claw_ok(), fn(), test_claw_rules()

### Community 167 - "spine.py"
Cohesion: 0.12
Nodes (9): ImuEvents, magnitude(), tilt(), test_magnitude(), test_thresholds_are_strict(), test_freefall_needs_30_ms(), test_shock_and_tip(), test_tilt() (+1 more)

### Community 168 - "Walker"
Cohesion: 0.31
Nodes (3): feet_q(), Walker, test_walker_stands_still_without_command()

### Community 169 - "Чек-лист: всё для стенда ноги «Компакт мини»"
Cohesion: 0.29
Nodes (7): A. Приводы и связь, B. Питание, C. Измерения, D. Пайка, E. Механика и печать, Итого, Чек-лист: всё для стенда ноги «Компакт мини»

### Community 170 - "Печать и сборка: одна нога на стенд, 3 привода STS3032-C036"
Cohesion: 0.15
Nodes (12): Дальше, Крепёж, Крепёж (нога + стенд), Настройки печати, Перед печатью: проверь привод штангенциркулем, Печать и сборка: одна нога на стенд, 3 привода STS3032-C036, Печать: этап 1 — одна нога на стенд, Примерка (на настоящем приводе) (+4 more)

### Community 175 - "test_dock_tag.py"
Cohesion: 0.13
Nodes (14): camera_matrix(), detect(), locate(), where(), render(), rot_z(), test_camera_matrix_matches_the_lens(), test_dim_light_still_reads_the_tag() (+6 more)

### Community 178 - "Review Focus"
Cohesion: 0.33
Nodes (5): Global Constraints, Review Focus, Task 1: Настройки из окружения и deploy, Task 2: provision.py, Установка головы на Pi Zero 2 W — план реализации

### Community 180 - "Домой без ПК и в темноте — план"
Cohesion: 0.40
Nodes (4): Global Constraints, Tasks, Домой без ПК и в темноте — план, Итог выполнения (03.11.2026)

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
- **78 isolated node(s):** `requirements-extra.txt (pybullet ≥3.2.6)`, `Рычаг 100 мм (harvey_lever_100mm.stl)`, `Включение момента (адрес 40)`, `Порядок байт SMS/STS: младший байт первым`, `Контрольная сумма ~(ID+Len+Instr+Params) & 0xFF` (+73 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1655 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `Pico 2 — шина приводов (README)` (2× useful, score=0.828456088)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Харви — стенд привода и ноги (README)` connect `Харви — этап 1: покупки и стенд одной ноги` to `Харви — главная заметка`, `bench.py`, `Pico 2 — шина приводов (README)`, `test_report.py`, `sts.py`, `стенд привода/tests/conftest.py`, `README.md`, `Комплектация мини.md`, `Харви — детали стенда одной ноги (PDF)`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 53 inferred relationships involving `boxr()` (e.g. with `stalk()` and `base()`) actually correct?**
  _`boxr()` has 53 INFERRED edges - model-reasoned connections that need verification._
- **What connects `requirements-extra.txt (pybullet ≥3.2.6)`, `Рычаг 100 мм (harvey_lever_100mm.stl)`, `Включение момента (адрес 40)` to the rest of the system?**
  _78 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Teleop` be split into smaller, more focused modules?**
  _Cohesion score 0.06493506493506493 - nodes in this community are weakly interconnected._
- **Why does `Reply` connect `Reply` to `test_main.py`, `Mood`, `test_speech.py`, `quick_reply`, `Dialog`, `json`, `BrainLink`, `__main__.py`, `OllamaChat`, `main`, `assistant.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Шинный протокол Feetech STS (TTL, обратная связь по положению, нагрузке, температуре)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Таблица регистров SCS15 (прошивка SCServo1.1)` and `Нужна именно версия C018 (не C001 / C044 / C046), STS, а не SCS`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._