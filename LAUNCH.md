# EcoBot desktop demonstration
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
Shortcut from the project root: python main.py world. On Windows the launcher automatically uses the existing project venv, including when the default Python is 3.14.
