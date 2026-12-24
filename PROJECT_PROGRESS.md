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
