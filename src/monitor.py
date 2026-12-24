"""Sample the specified training process. Never control unrelated programs."""
import sys,time,csv,psutil,datetime
from pathlib import Path

def watch(pid):
    proc=psutil.Process(pid)
    if 'src.full_run' not in proc.cmdline(): raise RuntimeError('Not the EcoBot runner')
    proc.cpu_percent()
    log=Path('logs/resources.csv')
    fresh=not log.exists()
    with log.open('a',newline='') as f:
        rows=csv.writer(f)
        if fresh: rows.writerow(['time','pid','elapsed_s','rss_mb','available_mb','cpu_pct_total'])
        while proc.is_running():
            try:
                available=psutil.virtual_memory().available/2**20
                rows.writerow([datetime.datetime.now().isoformat(timespec='seconds'),pid,
                    round(time.time()-proc.create_time()),round(proc.memory_info().rss/2**20),round(available),
                    round(proc.cpu_percent()/psutil.cpu_count(),1)])
                f.flush()
                if available<768:
                    Path('logs/pause.request').write_text('Available RAM under 768 MiB')
                time.sleep(10)
            except psutil.NoSuchProcess: break
if __name__=='__main__': watch(int(sys.argv[1]))
