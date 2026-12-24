import os
from pathlib import Path
import subprocess
import sys

def use_project_environment():
    root=Path(__file__).resolve().parent
    os.chdir(root)
    venv=root/'venv'
    interpreter=venv/'Scripts'/'python.exe'
    if interpreter.is_file() and Path(sys.prefix).resolve()!=venv.resolve():
        print('EcoBot is using the project Python environment.',flush=True)
        raise SystemExit(subprocess.call([str(interpreter),str(root/'main.py'),*sys.argv[1:]]))
    for folder in ['results','logs','models']:
        (root/folder).mkdir(exist_ok=True)
import argparse
if __name__=='__main__':
    use_project_environment()
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['desktop','simulate','report','camera','demo','replay','world','ai-world'],default='desktop',nargs='?')
    parser.add_argument('--show',action='store_true')
    parser.add_argument('--obstacle',action='store_true')
    parser.add_argument('--image',default='dataset/TACO/batch_1/000048.jpg')
    parser.add_argument('--model',choices=['stock','baseline','improved','smoke','verify3','baseline_10','improved_10'],default='stock')
    parser.add_argument('--headless',action='store_true')
    parser.add_argument('--planner',choices=['A*','Dijkstra'],default='A*')
    args=parser.parse_args()
    if args.mode=='desktop':
        from src.studio import Studio
        Studio().mainloop()
    if args.mode=='replay':
        from src.replay import replay
        replay('smoke' if args.model=='stock' else args.model,args.show)
    if args.mode in ('world','ai-world'):
        from src.pygame_sim import run
        items=None
        if args.mode=='ai-world':
            from src.targets import targets
            items=targets(args.image,'smoke' if args.model=='stock' else args.model)
        run(args.headless,args.planner,items,('smoke' if args.model=='stock' else args.model) if items is not None else 'scripted')
    if args.mode=='demo':
        from src.demo import demo
        demo(args.image,args.model,args.show,args.obstacle)
    if args.mode=='simulate':
        from src.simulation import run
        run()
    if args.mode=='report':
        from src.waste_analytics import report
        print(report())
    if args.mode=='camera':
        from src.detect_waste import camera
        camera(name='smoke' if args.model=='stock' else args.model)
