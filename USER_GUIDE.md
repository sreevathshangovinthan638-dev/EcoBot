# EcoBot in VS Code
Open D:\new ecobot\EcoBot. Select venv\Scripts\python.exe for Python and the Jupyter kernel. Run from the project root. All commands below use that interpreter.

## Latest experiment
Use main.py ai-world --model verify3 --image dataset/images/val/43.jpg to inspect a real classification error in simulation. Use main.py replay --model verify3 --show for all 225 validation photos. See reports/VERIFICATION.md. Longer runs are on hold until new approval.

## Local simulation
- main.py world runs a scripted six-target grid. Add --planner Dijkstra for the alternative. Red is a moving obstacle. The ring is the robot. Colored dots are targets and numbered squares are compartments.
- Space pauses, A changes the planner, clicking an empty cell toggles a wall, R recharges, B empties bins and Esc closes the window. Clear a wall if the robot cannot reach a goal. Add --headless for automated runs.
- main.py ai-world --image dataset/smoke/images/val/25.jpg --model smoke runs real inference and projects normalized centres into a virtual grid. Inspect results/targets.jpg and targets.json. Confidence must exceed 0.75 to simulate collection. This is a demonstration threshold, not a calibrated probability.
- main.py replay --show processes independent validation photos. main.py camera --model smoke uses an optional webcam only when explicitly launched. Q or Esc exits. ByteTrack suppresses repeat IDs within a session. Occlusions may reassign IDs. main.py demo --show uses generic stock labels and places accepted candidates in review only.
- main.py simulate runs ten scripted fault and sorting scenarios. main.py report summarizes this database. No motors, controller or web service are involved.

## Analytics
Each run appends events. logs/events.db stores scripted scenarios and optional camera observations. logs/world.db and logs/ai_world.db separate scripted and prediction-driven grid events. logs/demo.db holds the stock demo. Times in grid records are virtual seconds. A repeated replay is a new experiment. Do not combine these records to infer detection accuracy.

## Notebooks
Run 01_dataset_analysis for inventory and latest audit, 02_dataset_preprocessing for split checks, 03_model_training for curves, 04_model_evaluation for measured metrics, 05_realtime_detection for preview and 06_waste_analytics for reports. The two old empty notebooks remain untouched. Rebuild, training, final evaluation and camera switches default off. Avoid concurrent rebuilds or fitting while jobs are active.

## Recovery
Check status.py and logs before restarting. Never launch duplicate workers. If interrupted with no active worker, use src/download.py to resume missing photos, then -m src.prepare to validate and convert. Only after fresh approval and a clean audit use -m src.full_run for the approved experiments. It skips finished markers and resumes interrupted last.pt checkpoints. Keep the PC awake and supplied with power. A stopped incomplete directory without a valid checkpoint requires inspection. Never remove original files to force a restart.

## Tests
Run -m unittest discover -s tests -v. The conversion test needs the first 100 original images. Check TESTING_REPORT.md for scope.

Run notebooks/07_experiment_monitor.ipynb for current memory, training and session summaries. Re-run cells to refresh during training. See reports/EXPERIMENT_PROTOCOL.md for approved 30-epoch settings.
