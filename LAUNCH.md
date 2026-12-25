# EcoBot desktop application
Open PowerShell and run these commands.

    Set-Location 'D:\new ecobot\EcoBot'
    python main.py

The launcher uses the local Python 3.11 venv. No training, camera or network starts automatically.

## One-click demo

Choose **Run AI demo** on Home. This selects baseline_10 for local photo 839 and uses your current threshold. The robot starts automatically after the preview. Leave the image page to cancel. The camera stays off. Without the local weights or image, choose **Run simulation** for the scripted route.

## Quick presentation
The Home guide highlights each stage in order. Select a stage to explore it, or use Pause guide to keep the diagram still. The guide never activates the camera.

1. Choose baseline_10 in the header. Open Image detection and select Example 839 or choose your own image. The example is a real TACO validation image available only on the original laptop.
2. Select Simulate these detections, then Start. The two example scores are about 91.5% and 39.9%. The default 75% rule accepts the first and rejects the second. This demonstrates routing and does not verify the predicted material.
3. Open Bins & battery to check virtual charge and fill. Return to the robot to resume. Navigation pauses when you switch pages. Switching between scripted and AI runs replaces the active simulation.
4. In Robot simulation, run the scripted scenario. Click a free cell to add or remove a wall. The orange cone moves. The robot replans its path. Route comparison performs two isolated runs on the standard map.
5. Use Collection history to inspect SQLite events. Double-click a row for details. Filter AI simulation or Scripted before exporting CSV. Analytics counts virtual outcomes, including application verification runs.
6. Models & results reads local validation CSV files. The final independent test remains pending. Settings changes the planner, threshold, camera index and animation speed. Saving settings starts a fresh simulation on the next visit.
7. Live camera starts only on request. The app keeps track IDs, scores and positions locally, without recording camera frames. Stop the preview before switching detectors. Camera hardware availability was not tested.

## Original Pygame mode
Open PowerShell and run the following two commands.

    Set-Location 'D:\new ecobot\EcoBot'
    .\venv\Scripts\python.exe main.py world

This opens Pygame using scripted targets. It does not require a live camera, network connection or electronics. Space pauses. N restarts, A changes the planner and Esc exits. S saves the current frame to results/screenshots. Click an empty cell to add or remove an obstacle. R recharges and B resets bin levels.

## Dijkstra comparison
    .\venv\Scripts\python.exe main.py world --planner Dijkstra

## Real photograph with virtual routing
    .\venv\Scripts\python.exe main.py ai-world --model verify3 --image dataset/images/val/43.jpg

The example uses a real prediction and intentionally illustrates a classification error. Results are written to results/targets.jpg and results/targets.json. The left plastic object was predicted as other. Only the movements and bin operations are simulated.

## Analytics
Open notebooks/08_desktop_demo.ipynb in VS Code with the existing Python 3.11 kernel. Choose Run All to read current SQLite data and saved validation results. Notebook 07 displays training and memory information. Run the following command for a quick status check.

    .\venv\Scripts\python.exe status.py

The two long experiments use 30-epoch schedules. Ten-epoch results are provisional and use validation images. The independent test is reserved for comparison after both 30-epoch runs. Do not launch duplicate trainers.

## Ten-epoch baseline demonstration
    .\venv\Scripts\python.exe main.py ai-world --model baseline_10 --image dataset/images/val/839.jpg

This validation example was selected to illustrate a high-confidence detection, not as evidence of general accuracy. The run produced one simulated metal delivery and one rejection. To show confidence rejection on another real photograph, replace 839.jpg with 43.jpg. Both predictions were below the threshold there.
Shortcut from the project root: python main.py world. On Windows the launcher automatically uses the existing project venv.

## Live auto-collect
Restart the desktop with python main.py after updates. Open Live camera, select baseline_10, and click Live auto-collect. This mode requests autofocus when supported and adjusts luminance on usable low-light frames. Fully dark, washed-out or severely blurred frames are withheld. Keep an item in view against a plain background. Two consecutive detections must have the same category, nearby centres and confidence above the configured gate. The camera then stops and the desktop simulates routing one item. No photo fallback or camera frame recording is used. The desktop setting defaults to 75%, a demonstration rule, not a calibrated threshold.
Live camera > 45% demo starts a one-time virtual pickup after two consistent readings above 45%. The camera stops after acceptance or 90 seconds. Normal collection uses the saved threshold. No automatic camera launch.
Double-click Launch EcoBot.cmd in the project folder to start the desktop. Open Analytics > Baseline route audit for the saved ten-epoch centre check. Run notebooks/09_routing_audit.ipynb to regenerate it after a complete baseline_10 validation replay.
