# EcoBot | software-only progress
25 December 2026. Verified 11 of 14 milestones (78.6%). Counts indicate coverage, not effort. Both runs approved at 03:09. See the live experiment journal below.

| Phase | State | Evidence |
|---|---|---|
|1 Inventory|Complete|Starter preserved in local Git|
|2 Environment|Complete|Python 3.11, CPU Torch, pip check, lap and Pygame|
|3 Acquisition|Complete|1,500 TACO originals, 4,749,900,794 bytes|
|4 Preprocessing|Complete|1,499 unique images, 4,782 boxes and split audit|
|5 Training|Partial|Three-epoch full-data verification complete. Longer runs pending|
|6 Evaluation|Partial|Best checkpoint validation complete. Independent full test reserved|
|7 Real-time preview|Partial|Replay and simulated camera passed. Live webcam untested|
|8 Quality and confidence|Complete|Frame filters and provisional rejection gate|
|9 Simulation|Complete|Five bins, virtual battery, collection and dynamic obstacles|
|10 Path planning|Complete|A* and Dijkstra headless checks|
|11 AI integration|Complete|Real YOLO predictions drive Pygame grid|
|12 Analytics|Complete|SQLite, charts and six active notebooks|
|13 Testing|Complete|13 automated tests passed|
|14 Documentation|Complete|Guide, research report, limitations, five DOI records|

## Verification journal
- Starter contained placeholder Python and empty notebooks. Git history records additions and changes. Model weights and raw images remain local.
- Installed lap and pygame. Network interruption caused DNS failures and a notebook timeout. Retried missing downloads and reran notebooks successfully.
- Initial 100-image experiment and real photos verified the pipeline. Scripted robot trials and automated camera tests ran separately.
- Full training queue cancelled on updated instructions. No baseline or improved training started.
- Decoded 1,500 files. No missing or corrupt images. Excluded repeated ID 1305 matching 1173. Clipped seven boxes and retained original annotations.
- Verified normalized coordinates and all split counts. Train 1049, validation 225, test 225. Entire earlier development sample excluded from final test.
- 03:07 local time. Three full-data verification epochs completed in 671.94 seconds including setup and final training validation. Best weights in models/verify3/weights/best.pt. See results/verify3/metrics.csv and timing.json.
- Replayed 225 validation images. An end-to-end example on image 43 routed a plastic object to other in simulation. The detector is unreliable even at high confidence. See TESTING_REPORT.md.
- Baseline and improved comparison approved, up to 30 epochs each. Public source publication approved. Dataset, weights and local logs excluded.


- 2026-12-25 03:09 | Full preprocessing verified. {'train': 1049, 'val': 225, 'test': 225}

- 2026-12-25 03:09 | baseline training, 30 epoch limit with early stopping.

## Controlled training, 25 December
Approved 30 epochs per model on CPU. Full baseline started at 03:09:56 local time. Selection uses validation mAP50-95 before any independent test scores. See reports/EXPERIMENT_PROTOCOL.md for the exact changes, resume policy, timing and selection rule.
- Verified input manifest, shared splits and starting weights. Memory monitoring samples every ten seconds.
- Added SQLite session summaries, planner and model provenance, battery and remaining target counts. Scripted runs of both planners each completed 5 sorts and 1 rejection. Notebook 07 executed. No measured winner available until selection.json exists.

- 2026-12-25 03:14 | Full preprocessing verified. {'train': 1049, 'val': 225, 'test': 225}

- 2026-12-25 03:14 | baseline split and initialization SHA256 59277ba5806d911720df93ec814e604e2c6534e4fc711ac22adb943d3b5592e0

- 2026-12-25 03:14 | baseline training, 30 epochs, resume=True


## Desktop demonstration verified at 03:40
- Windows Pygame display opened through main.py. Exercised pause, planner switch, recharge, empty bins, restart and clean exit. Screenshots in results/screenshots. Commands in LAUNCH.md.
- 15 regression tests passed. SQLite integrity_check returned ok. Session counts match recorded events. Both scripted planners sorted five, rejected one and completed in 117 ticks. Notebook 08 executed.
- Baseline epoch 8 in progress. Per revised instructions, retain both 10-epoch snapshots and compare on validation before resuming toward 30. No independent test results yet.

- 2026-12-25 03:49 | Full preprocessing verified. {'train': 1049, 'val': 225, 'test': 225}

- 2026-12-25 03:49 | baseline ten epochs complete. Preserved checkpoints in models\baseline_10

- 2026-12-25 03:49 | Starting improved to epoch 10 with the same 30-epoch schedule.
Baseline_10 replay covered 225 validation photographs. Seven images had a prediction above 0.75. Pygame processed image 839 with one virtual delivery and one rejection. Image 43 produced two rejections.
03:58. Fixed system Python 3.14 missing pygame by selecting the existing Python 3.11 venv in main.py. Verified both desktop window response and headless outcomes with plain python.
Thermal pause requested due to laptop overheating. CPU training suspended during improved epoch 2. Baseline 10 and improved 1 completed. Do not resume without user confirmation after cooling.

## Current verified state at 04:08
The desktop, Windows launcher, SQLite integration and eight active notebooks are available. The 10-epoch baseline is preserved in models/baseline_10/weights. The augmented run completed one epoch. Training remains suspended during epoch 2 following an overheating report. No model winner has been selected. The 10-vs-10 and 30-vs-30 comparisons and independent test are outstanding.
- Epoch-one validation mAP50-95 was 0.04912 baseline and 0.05471 augmented. Baseline epoch ten alone reached 0.10078. Do not compare these as equal-budget final scores.
- Thirty paired simulated scenarios completed. Each planner reached five virtual bins and rejected one target per scenario. Mean expansions were 2020.80 for A* and 7937.27 for Dijkstra. Completion ticks matched in 29 pairs.
- Four academic Word documents saved locally in reports/academic. Their results are limited to completed experiments. Original TACO images and weights remain local.
- Do not start a second worker while the suspended worker exists. After a shutdown the augmented last.pt contains the first completed epoch. Check the thermal condition before restoring any workload.

## Unified desktop update, 04:18
- Complete: main.py opens the Tkinter desktop. Eleven navigation pages cover the dashboard, image selection, live camera controls, model selection, two simulation modes, planner comparison, bin and battery controls, SQLite event inspection, CSV export, analytics, validation history and settings. The original Pygame commands are preserved.
- The robot interpolates movement between grid cells, displays a gripper and payload and follows a visible route past a moving obstacle to labelled compartments. The displayed fill and charge remain simulated.
- Verified on the baseline_10 checkpoint with real validation photo 839. Two retained detections drove one virtual delivery and one rejection, verified against SQLite. The controls audit covered model selection, charge and bin reset, settings persistence, CSV filtering and a 950 by 585 layout.
- 15 regression tests passed in 17.781 seconds. Camera controls were exercised using a simulated camera with a real photo and disconnect event. Physical webcam not tested. Development and test runs contribute to the local demonstration database.
- Training remains suspended per instruction. No retraining or changes to stored checkpoints. The 10-epoch and 30-epoch paired comparisons are still pending.
Live camera update: physical webcam opened at 640 x 480. Luminance correction produced usable frames and real plastic predictions up to 54.9%. SQLite recorded camera observations. No confirmed live collection at 75% in this attempt. Four focused quality and stability tests passed. Training remains paused.
One-time 45% demo added. Verified reset to 75% with a simulated input test. Physical trial awaits manual start. No successful live pickup claimed.

## Reduced-load continuation and routing check
- After cooling confirmation, the existing augmented epoch 2 worker resumed at 04:31 on one logical CPU with below-normal priority and two-minute scheduled rests after ten minutes of work. These limits do not measure temperature. A system clock gap from 04:32 to 09:02 did not contribute useful training. Elapsed logs include paused time.
- The separate 75% routing diagnostic uses the saved ten-epoch validation replay on 225 images. Of seven projected deliveries, two matched a unique reference material, three differed and two were ambiguous. Centre containment is a diagnostic, not AP or proof of correctness. No independent test images were used.
- Launch EcoBot.cmd opens the desktop. Analytics > Baseline route audit and notebook 09 display the check. Three routing tests passed. The final comparison is pending.
