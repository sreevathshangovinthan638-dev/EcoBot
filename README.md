# EcoBot
AI-Powered Waste Detection, Intelligent Segregation and Autonomous Robot Simulation with Real-Time Data Analytics

## From a photo to a virtual bin

**Open a photo → detect materials → check the score → simulate sorting → inspect the record**

| Python | OpenCV | PyTorch | SQLite | Jupyter | VS Code |
| --- | --- | --- | --- | --- | --- |
| ![Python](assets/python.png) | ![OpenCV](assets/opencv.png) | ![PyTorch](assets/pytorch.png) | ![SQLite](assets/sqlite.png) | ![Jupyter](assets/jupyter.png) | ![VS Code](assets/vscode.png) |
| App logic | Camera frames | YOLOv8 inference | Event history | Analysis | Development |

Tool logos from [Devicon v2.16.0](https://github.com/devicons/devicon/tree/v2.16.0) are used for identification. [License](assets/DEVICON-LICENSE.txt).

## Run the desktop

Run python main.py for the unified Tkinter desktop, with image and camera detection, model selection, animated virtual sorting, route comparison, SQLite history, CSV export, analytics and preferences. See LAUNCH.md. The standalone Pygame simulator remains available. No electronics or server required. Open this directory in VS Code, select the existing Python 3.11 venv, then run in PowerShell.

    .\venv\Scripts\python main.py world
    .\venv\Scripts\python main.py ai-world --image dataset/images/val/43.jpg --model verify3
    .\venv\Scripts\python main.py replay --model verify3 --show
    .\venv\Scripts\python status.py

World uses scripted objects. AI-world uses real predictions as virtual targets. The earlier three-epoch verify3 checkpoint achieved 11.29% validation mAP50 on 225 images. See reports/VERIFICATION.md. The smoke model is an earlier subset experiment. Model confidence does not guarantee correct identification. All movement, storage and sensor values are simulated.

See USER_GUIDE.md for controls, PROJECT_PROGRESS.md for training status and reports/RESEARCH_REPORT.md for the experiment. Notebooks 07–09 cover training, desktop activity and the routing audit. No datasets, weights or private logs are published.


## Fresh clone
Run from the repository root using Python 3.11. Original datasets, trained checkpoints and generated reports are local artifacts. A fresh clone can run the scripted simulator without downloading TACO.

    py -3.11 -m venv venv
    .\venv\Scripts\python -m pip install -r requirements.txt
    .\venv\Scripts\python main.py world

For detector training, obtain the official TACO annotations described in DATASET_DESCRIPTION.md, save as dataset/TACO/annotations.json and use src/download.py. Allow several GB. Run the interpreter with -m src.prepare to regenerate data.yaml for your local path. Review reports/EXPERIMENT_PROTOCOL.md before starting long CPU jobs. Open notebooks/07_experiment_monitor.ipynb after training starts. Some notebook outputs are snapshots from development.

The test suite uses local photos and trained checkpoints for integration checks. For standalone navigation tests run python -m unittest discover -s tests -p test_world.py.
