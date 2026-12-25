"""EcoBot desktop. UI updates run on Tk's thread. Detection uses one background worker."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from PIL import Image,ImageTk
from collections import Counter
import threading,queue,csv,time,json
from . import studio_data as data
from .world import World
from .studio_guide import brand, tools, Guide
from .run_stats import save
from .studio_map import Floor,PALETTE,NAMES

BG='#f1f5f6'
INK='#153239'
MUTED='#536d76'
ACC='#087961'
NAV='#102d32'
WHITE='#ffffff'
FONT='Segoe UI'
def frame(parent,bg=WHITE,**kw):return tk.Frame(parent,bg=bg,**kw)
def label(parent,text,size=10,color=INK,bold=False,**kw):
    return tk.Label(parent,text=text,font=(FONT,size,'bold' if bold else 'normal'),fg=color,bg=parent['bg'],anchor='w',bd=0,**kw)
def line(parent,text,size=10,color=INK,bold=False,**kw):
    x=label(parent,text,size,color,bold,**kw);x.pack(fill='x',pady=2);return x
def button(parent,text,command,primary=False):
    return tk.Button(parent,text=text,command=command,relief='flat',bd=0,cursor='hand2',padx=12,pady=7,
        bg=ACC if primary else '#e0eeeb',fg=WHITE if primary else ACC,font=(FONT,10,'bold'),
        activebackground='#bce6d8',activeforeground=INK)
def strip(parent):
    t=frame(parent,parent['bg']);t.pack(fill='x',pady=(0,10));return t
def card(parent):
    return frame(parent,padx=15,pady=12,highlightthickness=1,highlightbackground='#dbe6e6')
def combo(parent,var,values,width=16,change=None):
    c=ttk.Combobox(parent,textvariable=var,values=values,state='readonly',width=width,font=(FONT,10))
    if change:c.bind('<<ComboboxSelected>>',lambda e:change())
    return c
def table(parent,headers,rows,height=8):
    area=frame(parent);area.pack(fill='both',expand=True)
    view=ttk.Treeview(area,columns=list(range(len(headers))),show='headings',height=height)
    sy=ttk.Scrollbar(area,orient='vertical',command=view.yview)
    sx=ttk.Scrollbar(area,orient='horizontal',command=view.xview)
    view.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
    for i,(title,size) in enumerate(headers):
        view.heading(i,text=title,anchor='w')
        view.column(i,width=size,minwidth=min(70,size),anchor='w',stretch=True)
    view.tag_configure('alt',background='#f1f7f6')
    for i,row in enumerate(rows):view.insert('','end',values=row,tags=('alt',) if i%2 else ())
    sy.pack(side='right',fill='y');sx.pack(side='bottom',fill='x');view.pack(fill='both',expand=True)
    return view

class Studio(tk.Tk):
    pages=[('Home','home'),('Image detection','image'),('Live camera','camera'),('Robot simulation','robot'),
           ('AI collection','ai'),('Route comparison','compare'),('Bins & battery','bins'),
           ('Collection history','history'),('Analytics','analytics'),('Models & results','models'),('Settings','settings')]
    def __init__(self):
        super().__init__()
        self.title('EcoBot  |  Waste detection and sorting')
        self.geometry(f'{min(1220,self.winfo_screenwidth()-40)}x{min(770,self.winfo_screenheight()-78)}+15+12')
        self.minsize(950,585)
        self.configure(bg=BG)
        self.cfg=data.options()
        self.available=data.models()
        self.model=tk.StringVar(value=self.cfg['model'] if self.cfg['model'] in self.available else next(iter(self.available),''))
        self.origin=tk.StringVar(value='All')
        self.planner=tk.StringVar(value=self.cfg['planner'])
        self.stop=threading.Event()
        self.jobs=queue.Queue()
        self.worker=None
        self.demo45=False
        self.auto=False
        self.generation=0
        self.pred=None
        self.world=None
        self.playing=False
        self.kind=None
        self.raw=None
        self.serial=0
        self.net=None
        self.netname=None
        st=ttk.Style(self);st.theme_use('clam')
        st.configure('Treeview',rowheight=29,font=(FONT,10),foreground=INK,background=WHITE,fieldbackground=WHITE,borderwidth=0)
        st.configure('Treeview.Heading',background='#e5eeef',font=(FONT,9,'bold'),foreground=MUTED,relief='flat',padding=6)
        st.configure('TCombobox',padding=5)
        self.side=frame(self,NAV,width=188);self.side.pack(side='left',fill='y');self.side.pack_propagate(False)
        brand(self.side)
        self.nav={}
        for i,(title,k) in enumerate(self.pages):
            b=tk.Button(self.side,text=title,anchor='w',bd=0,relief='flat',cursor='hand2',padx=15,pady=7,
                activebackground='#225850',activeforeground=WHITE,font=(FONT,10),command=lambda k=k:self.show(k))
            b.pack(fill='x',padx=9,pady=1);self.nav[k]=b
        button(self.side,'Exit EcoBot',self.close).pack(side='bottom',fill='x',padx=14,pady=14)
        right=frame(self,BG);right.pack(fill='both',expand=True)
        top=frame(right,padx=21,pady=11);top.pack(fill='x')
        self.titlebar=label(top,'',17,INK,True);self.titlebar.pack(side='left')
        combo(top,self.model,self.available,17,self.switch).pack(side='right')
        label(top,'Detector   ',10,MUTED).pack(side='right')
        self.note=label(right,'',9,MUTED);self.note.pack(side='bottom',padx=20,pady=6,fill='x')
        self.body=frame(right,BG);self.body.pack(fill='both',expand=True,padx=19,pady=(16,0))
        self.protocol('WM_DELETE_WINDOW',self.close)
        self.show('home')
        self.after(80,self.poll)
    def switch(self):
        self.cfg['model']=self.model.get()
        self.persist()
        self.pred=None
        if self.kind=='ai':self.world=None;self.kind=None
        self.show(self.page)
    def persist(self):
        data.SETTINGS.write_text(json.dumps(self.cfg,indent=2))
    def close(self):
        self.stop.set()
        self.playing=False
        if self.world:save(self.world,self.source)
        for timer in self.tk.splitlist(self.tk.call('after','info')):
            self.tk.call('after','cancel',timer)
        self.destroy()
    def show(self,key):
        self.stop.set()
        self.serial+=1
        self.generation+=1
        if self.world and self.kind=='ai':self.world.threshold=self.cfg['threshold']/100
        if self.playing and self.world:save(self.world,self.source)
        self.playing=False
        self.demo45=False
        self.auto=False
        self.page=key
        for widget in self.body.winfo_children():widget.destroy()
        for title,k in self.pages:
            self.nav[k].configure(bg='#21564e' if key==k else NAV,fg=WHITE if key==k else '#bdd3d2')
            if k==key:self.titlebar.configure(text=title)
        self.note.configure(text='Local desktop    /    All robot movements, battery readings and bin levels are simulated.')
        getattr(self,'view_'+key)()
    def metrics(self,items):
        row=strip(self.body)
        for i,(name,value) in enumerate(items):
            row.columnconfigure(i,weight=1,uniform='cards')
            box=card(row);box.grid(row=0,column=i,sticky='nsew',padx=(0,8 if i<len(items)-1 else 0))
            line(box,name,10,MUTED);line(box,value,19,INK,True)
    def home_counts(self):
        return data.records('Scripted'),data.records('AI simulation')
    def view_home(self):
        a,b=self.home_counts()
        hero=frame(self.body,'#174942',padx=14,pady=10);hero.pack(fill='x',pady=(0,10))
        heading=strip(hero)
        label(heading,'How EcoBot sorts waste',17,WHITE,True).pack(side='left')
        guide=Guide(hero,self.cfg['threshold'],self.show)
        def toggle():
            if guide.timer is None:
                guide.play();control.configure(text='Pause guide')
            else:
                guide.pause();control.configure(text='Play guide')
        control=button(heading,'Pause guide',toggle)
        control.pack(side='right')
        guide.pack(fill='x')
        bar=frame(hero,hero['bg']);bar.pack(fill='x',pady=(0,4))
        button(bar,'Run AI demo',self.photo_demo,True).pack(side='left',padx=(0,8))
        for title,key in [('Open image detector','image'),('Live camera','camera'),('Run simulation','robot'),('Route comparison','compare')]:
            button(bar,title,lambda k=key:self.show(k)).pack(side='left',padx=(0,8))
        self.metrics([('Scripted deliveries',sum(r['status']=='collected' for r in a)),('AI virtual deliveries',sum(r['status']=='collected' for r in b)),('Local checkpoints',len(self.available))])
        box=card(self.body);box.pack(fill='both',expand=True)
        line(box,'Tools behind EcoBot',12,INK,True)
        shelf=frame(box);shelf.pack(fill='both',expand=True,pady=(4,0))
        tools(shelf)
        self.note.configure(text='Select a stage to explore it. Photos use real model predictions. Robot movement and sorting are simulated.')

    def photo_demo(self):
        photo=Path('dataset/images/val/839.jpg')
        if not photo.is_file() or 'baseline_10' not in self.available:
            self.note.configure(text='AI demo needs local photo 839 and baseline_10. Choose Run simulation for the scripted example.')
            return
        if self.worker and self.worker.is_alive():
            self.note.configure(text='Waiting for the previous detector to stop. Please retry shortly.')
            return
        self.model.set('baseline_10')
        self.pred=None
        self.show('image')
        self.note.configure(text='AI demo  /  Analysing validation photo 839. Choose another page to cancel.')
        self.detect(str(photo),auto=True)

    def view_image(self):self.detector(False)
    def view_camera(self):self.detector(True)
    def detector(self,live):
        bar=strip(self.body)
        if live:
            button(bar,'Start camera',lambda:self.detect(None),True).pack(side='left')
            button(bar,'Stop camera',self.halt).pack(side='left',padx=8)
            button(bar,'Auto-collect',self.auto_start,True).pack(side='left')
            button(bar,'45% demo',lambda:self.auto_start(True)).pack(side='left',padx=6)
            self.note.configure(text='Local preview only. Track scores and positions are logged once per ID in SQLite. No camera frames are saved.')
        else:
            button(bar,'Choose photo',self.pick,True).pack(side='left')
            button(bar,'Example 839',lambda:self.detect('dataset/images/val/839.jpg')).pack(side='left',padx=8)
        self.route_button=button(bar,'Simulate these detections',self.transfer)
        self.route_button.pack(side='right')
        self.route_button.configure(state='disabled')
        details=card(self.body);details.configure(width=239);details.pack(side='right',fill='y',padx=(12,0));details.pack_propagate(False)
        line(details,'Detection results',12,INK,True)
        self.hint=line(details,'Waiting for input',10,MUTED,wraplength=197,justify='left')
        self.boxlist=tk.Listbox(details,font=(FONT,10),fg=INK,bg=WHITE,relief='flat',highlightthickness=0)
        self.boxlist.pack(fill='both',expand=True,pady=8)
        self.gate_label=line(details,'Accept above '+str(self.cfg['threshold'])+'%   /   virtual only',9,ACC)
        self.preview=tk.Canvas(self.body,bg='#172c34',highlightthickness=0,width=360,height=200)
        self.preview.pack(fill='both',expand=True)
        self.preview.bind('<Configure>',lambda e:self.paint())
        self.raw=None
        if self.pred and self.pred[3]==('camera' if live else 'photo'):
            self.present(*self.pred)
    def paint(self):
        c=self.preview
        c.delete('all')
        W,H=c.winfo_width(),c.winfo_height()
        if W<10 or H<10:return
        if self.raw is None:
            c.create_text(W/2,H/2,text='Start the camera to preview frames' if self.page=='camera' else 'Choose a photo to detect waste',font=(FONT,13),fill='#cef0e5')
            return
        im=self.raw.copy()
        im.thumbnail((W-4,H-4))
        self.preview_image=ImageTk.PhotoImage(im)
        c.create_image(W/2,H/2,image=self.preview_image)
    def pick(self):
        f=filedialog.askopenfilename(filetypes=[('Images','*.png *.jpg *.jpeg *.bmp *.webp'),('All files','*.*')])
        if f:self.detect(f)
    def auto_start(self,demo=False):
        from .live_quality import Stable
        self.stable=Stable()
        self.detect(None,auto=True,demo=demo)
    def normal_gate(self):
        self.demo45=False
        self.auto=False
        self.gate_label.configure(text=f"Accept above {self.cfg['threshold']}%   /   virtual only")
    def halt(self):
        self.normal_gate()
        self.stop.set();self.generation+=1
        self.note.configure(text='Preview stopped. Last completed frame retained.')
    def detect(self,path,auto=False,demo=False):
        if self.worker and self.worker.is_alive():
            self.note.configure(text='Finishing previous frame. Please retry in a moment.');return
        name=self.model.get()
        if not name:
            self.note.configure(text='No local best.pt checkpoint available.');return
        self.normal_gate()
        self.demo45=demo
        self.auto=auto
        self.generation+=1
        token=self.generation
        if demo:
            self.gate_label.configure(text="45% demo • one pickup")
            self.note.configure(text="Demo only. Show one object. Stops after one stable prediction or 90 seconds.")
            def timeout():
                if self.generation==token and self.demo45:
                    self.halt()
                    self.note.configure(text="Demo timed out. Regular threshold restored.")
            self.after(90000,timeout)
        self.stop=stop=threading.Event()
        index=self.cfg['camera']
        self.pred=None;self.raw=None;self.paint()
        if self.kind=='ai':self.kind=None;self.world=None
        self.boxlist.delete(0,'end')
        self.route_button.configure(state='disabled')
        self.hint.configure(text='Loading '+name+' …')
        def job():
            cap=None
            try:
                import cv2,numpy as np,torch
                torch.set_num_threads(1)
                cv2.setNumThreads(1)
                from .model import load
                if self.netname!=name:
                    self.net=load(name);self.netname=name
                if stop.is_set():return
                tracker=None
                if path is None:
                    from uuid import uuid4
                    from .object_tracking import Tracks
                    from .data_logger import record
                    seen=Tracks()
                    session=uuid4().hex
                    def tracker(key,x,y,k,c):
                        if seen.first(key):
                            record(f'{session}-{key}',k,c,x,y,'observed',0,None,None,'','camera')
                    cap=cv2.VideoCapture(index)
                    if not cap.isOpened():raise RuntimeError('Camera unavailable. Check permissions or camera index.')
                    from .live_quality import setup
                    setup(cap)
                while not stop.is_set():
                    if path is None:
                        ok,frame=cap.read()
                        if not ok or frame is None:raise RuntimeError('Camera disconnected')
                    else:
                        frame=cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_COLOR)
                        if frame is None:raise ValueError('Unreadable photograph')
                    rendered,boxes,q=data.infer(frame,self.net,name,tracker)
                    im=Image.fromarray(cv2.cvtColor(rendered,cv2.COLOR_BGR2RGB))
                    self.jobs.put((token,(im,boxes,q,'photo' if path else 'camera',name),None))
                    if path or stop.wait(.12):break
            except Exception as e:self.jobs.put((token,None,str(e)))
            finally:
                if cap is not None:
                    cap.release()
                    self.net=None;self.netname=None
        self.worker=threading.Thread(target=job,daemon=True)
        self.worker.start()
    def poll(self):
        while not self.jobs.empty():
            token,result,error=self.jobs.get()
            if token!=self.generation:continue
            if error:
                self.normal_gate()
                self.hint.configure(text=error[:170]);self.note.configure(text='Detection stopped.')
                self.pred=None;self.route_button.configure(state='disabled')
            else:self.present(*result)
        self.after(90,self.poll)
    def present(self,im,boxes,q,source,name):
        self.pred=(im,boxes,q,source,name)
        self.raw=im;self.paint()
        self.hint.configure(text=f'{name} • {source}\nFrame quality: {q}\n{len(boxes)} candidates')
        self.boxlist.delete(0,'end')
        gate=.45 if self.demo45 else self.cfg['threshold']/100
        for x,y,k,c in boxes:
            self.boxlist.insert('end',f'{k.title()}  {c:.1%}  '+('Route' if c>gate else 'Reject'))
        self.route_button.configure(state='normal' if boxes else 'disabled')
        if source=='photo' and self.auto:
            self.auto=False
            if not boxes:
                self.note.configure(text='No candidates found. No virtual trip started.')
                return
            token=self.generation
            self.note.configure(text='Real predictions on photo 839. Virtual sorting starts in 4 seconds. Leave this page to cancel.')
            def start_route():
                if self.page=='image' and token==self.generation and self.pred:
                    self.transfer()
                    self.toggle()
            self.after(4000,start_route)
        if source=='camera' and getattr(self,'auto',False) and not self.stop.is_set():
            match=self.stable.update(boxes,gate)
            self.route_button.configure(state='disabled')
            self.note.configure(text='Live auto-collect: waiting for two consecutive confident detections of the same material and position.')
            if match:
                self.halt()
                self.pred=(im,[match],q,source,name)
                self.hint.configure(text=f'Accepted {match[2]} at {match[3]:.1%}. Starting virtual pickup.')
                current=self.generation
                def begin():
                    if self.page=='camera' and self.generation==current:
                        self.transfer()
                        self.world.threshold=gate
                        if gate==.45:
                            self.source=name+' live demo 45%'
                            save(self.world,self.source)
                            self.note.configure(text='One live pickup at 45% • virtual only. Regular threshold restored for subsequent runs.')
                        self.toggle()
                self.after(1600,begin)
    def transfer(self):
        if self.pred and self.pred[1]:
            self.world=None;self.kind=None;self.show('ai')
    def view_robot(self):self.floor_view('robot')
    def view_ai(self):self.floor_view('ai')
    def floor_view(self,kind):
        if kind=='ai' and (not self.pred or not self.pred[1]):
            box=card(self.body);box.pack(fill='x')
            line(box,'Choose an actual detection first',15,INK,True)
            line(box,'Use an image or a camera frame. The model supplies the targets and the robot moves virtually.',10,MUTED)
            button(box,'Detect an image',lambda:self.show('image'),True).pack(anchor='w',pady=10)
            return
        if self.kind!=kind or self.world is None:
            self.kind=kind
            self.source=(self.pred[4]+(' live' if self.pred[3]=='camera' else '')) if kind=='ai' else 'scripted'
            items=data.grid(self.pred[1]) if kind=='ai' else None
            self.world=World(self.planner.get(),items,'logs/ai_world.db' if kind=='ai' else 'logs/world.db')
            self.world.planners={self.planner.get()}
            self.world.threshold=self.cfg['threshold']/100
            save(self.world,self.source)
        w=self.world
        self.planner.set(w.algo)
        bar=strip(self.body)
        self.play=button(bar,'Start',self.toggle,True);self.play.pack(side='left')
        button(bar,'Restart',self.reset).pack(side='left',padx=7)
        combo(bar,self.planner,['A*','Dijkstra'],10,self.change_algo).pack(side='left')
        label(bar,('AI predictions  /  '+self.source if kind=='ai' else 'Scripted targets')+'   •   Virtual robot',10,ACC,True).pack(side='right')
        panel=card(self.body);panel.configure(width=230);panel.pack(side='right',fill='y',padx=(12,0));panel.pack_propagate(False)
        self.state_label=line(panel,'Ready',11,INK,True)
        self.progress=line(panel,'',10,MUTED)
        self.power=line(panel,'',10,ACC,True)
        self.stats=line(panel,'',9,MUTED)
        line(panel,'Compartment levels',10,INK,True)
        self.levels=[]
        for k in NAMES:
            self.levels.append(line(panel,k,10))
        self.candidate=line(panel,'',9,MUTED)
        button(panel,'Bins & battery',lambda:self.show('bins')).pack(anchor='w',pady=7)
        self.floor=Floor(self.body,w);self.floor.pack(fill='both',expand=True)
        self.note.configure(text='Click a free cell to toggle a wall. Orange cone = moving obstacle. Red dot = low confidence. Navigation pauses when leaving this view.')
        self.update_world()
    def change_algo(self):
        self.world.algo=self.planner.get();self.world.planners.add(self.world.algo)
    def reset(self):
        self.world=None;self.show(self.page)
    def toggle(self):
        if not self.world.items:self.reset()
        self.playing=not self.playing
        self.play.configure(text='Pause' if self.playing else 'Resume')
        self.serial+=1
        if self.playing:self.tick(self.serial,True)
    def tick(self,serial,step=False):
        if serial!=self.serial or not self.playing:return
        w=self.world;floor=self.floor
        if step:
            floor.previous=w.pos;floor.last_obstacle=w.moving
            before=len(w.items)
            w.step()
            if len(w.items)!=before or not w.items:save(w,self.source)
            self.update_world()
            self.started=time.monotonic()
        duration=self.cfg['speed']*(2 if w.status.startswith(('Gripped','Sorted')) else 1)
        floor.fraction=min(1,(time.monotonic()-self.started)*1000/duration)
        floor.draw()
        if floor.fraction==1 and (not w.items or w.energy<=15):
            self.playing=False
            w.threshold=self.cfg['threshold']/100
            self.play.configure(text='Run again' if not w.items else 'Resume')
            self.state_label.configure(text='Complete' if not w.items else 'Recharge required')
            return
        self.after(32,self.tick,serial,floor.fraction==1)
    def update_world(self):
        w=self.world
        self.state_label.configure(text=w.status if w.items else 'Complete')
        self.progress.configure(text=f'Sorted {w.done}    Rejected {w.failed}')
        self.power.configure(text=f'Battery   {w.energy:.1f}%')
        self.stats.configure(text=f'{w.expanded:,} nodes  •  {w.tick} ticks')
        for k,v in zip(NAMES,self.levels):v.configure(text=f'{k.title()}     {w.fill[k]}%')
        self.candidate.configure(text=(f'{w.items[0][1].title()}   {w.items[0][2]:.1%}' if w.items else 'No pending items'))

    def view_bins(self):
        w=self.world
        if w is None:
            line(self.body,'Start a simulation to monitor virtual bins and charge.',12)
            button(self.body,'Open simulation',lambda:self.show('robot'),True).pack(anchor='w')
            return
        self.metrics([('Battery',f'{w.energy:.1f}%'),('Sorted',w.done),('Rejected',w.failed),('Remaining',len(w.items))])
        box=card(self.body);box.pack(fill='both',expand=True)
        line(box,f'Virtual storage   /   {self.source}   /   paused',13,INK,True)
        self.bars(box,list(w.fill.values()),100,'%')
        row=strip(box)
        def service(charge):
            if charge:w.energy=100
            else:w.fill=dict.fromkeys(NAMES,0)
            save(w,self.source);self.show('bins')
        button(row,'Recharge',lambda:service(True)).pack(side='left')
        button(row,'Empty bins',lambda:service(False)).pack(side='left',padx=8)
        button(row,'Return to robot',lambda:self.show(self.kind),True).pack(side='right')
        self.note.configure(text='Pause at 15% charge. Stop sorting into a bin at 90% fill. All readings are simulated.')
    def bars(self,parent,values,total,suffix=''):
        for name,color,n in zip(NAMES,PALETTE,values):
            row=frame(parent);row.pack(fill='x',pady=7)
            label(row,name.title(),10,INK,True,width=12).pack(side='left')
            label(row,str(n)+suffix,10,INK,True,width=6).pack(side='right')
            track=frame(row,'#e6efef',height=13);track.pack(side='left',fill='x',expand=True,padx=12)
            frame(track,color).place(x=0,y=0,relheight=1,relwidth=n/max(total,1))
    def view_compare(self):
        rows=data.compare()
        self.metrics([('A* nodes',f'{rows[0][1]:,}'),('Dijkstra nodes',f'{rows[1][1]:,}'),('Expansion reduction',f'{1-rows[0][1]/rows[1][1]:.1%}')])
        box=card(self.body);box.pack(fill='both',expand=True)
        line(box,'Paired trial on the standard map',14,INK,True)
        line(box,'Same targets, same moving obstacle and starting battery. Isolated simulation, excluded from history.',10,MUTED)
        for n,count,*_ in rows:
            r=frame(box);r.pack(fill='x',pady=8)
            label(r,n,11,INK,True,width=11).pack(side='left')
            track=frame(r,'#e3eded',height=18);track.pack(side='left',expand=True,fill='x')
            frame(track,ACC if n=='A*' else '#537eb2').place(relheight=1,relwidth=count/max(t[1] for t in rows))
        table(box,[('Planner',124),('Nodes',110),('Ticks',100),('Sorted',100),('Rejected',110),('Charge %',100)],rows,3)
        self.note.configure(text='Expanded nodes measure search effort. Ticks measure virtual actions. Neither is a wall-clock benchmark.')
    def filter_bar(self):
        row=strip(self.body)
        label(row,'Source   ',10,MUTED).pack(side='left')
        combo(row,self.origin,['All','Scripted','AI simulation','Scenarios','Camera'],16,lambda:self.show(self.page)).pack(side='left')
        button(row,'Refresh',lambda:self.show(self.page)).pack(side='right')
        rows=[{k:v for k,v in row.items() if k not in ('date','time')} for row in data.records(self.origin.get())]
        def export():
            f=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')])
            if f:
                with open(f,'w',encoding='utf-8-sig',newline='') as dst:
                    writer=csv.DictWriter(dst,fieldnames=list(rows[0]))
                    writer.writeheader();writer.writerows(rows)
                self.note.configure(text=f'Saved {len(rows)} rows')
        if rows:button(row,'Export CSV',export).pack(side='right',padx=8)
        return rows
    def event_table(self,parent,rows,height=8):
        values=[(r['source'],r['category'].title(),f"{r['confidence']:.1%}",r['status'].title(),('Below routing threshold' if r['reason']=='Low confidence' else r['reason']) or r['model'] or '—') for r in rows]
        t=table(parent,[('Source',121),('Material',100),('Score',73),('Outcome',100),('Reason / model',145)],values,height)
        def detail(e):
            if t.selection():
                r=rows[t.index(t.selection()[0])]
                messagebox.showinfo('SQLite event','\n'.join(f'{k}   {v}' for k,v in r.items()),parent=self)
        t.bind('<Double-1>',detail)
    def view_history(self):
        rows=self.filter_bar()
        box=card(self.body);box.pack(fill='both',expand=True)
        line(box,f'SQLite records   /   {len(rows):,} events',13,INK,True)
        self.event_table(box,rows)
        self.note.configure(text='Double-click a row for its identifier, coordinates, duration, model and telemetry. Camera observations are separate from simulated actions.')
    def view_audit(self):
        window=tk.Toplevel(self)
        window.title("Baseline 10  |  Validation routing audit")
        window.geometry("860x430")
        box=card(window);box.pack(fill="both",expand=True)
        line(box,"Accepted virtual routes on validation photos",14,INK,True)
        line(box,"Baseline 10, above 75%. Centre matching is a diagnostic, not object detection accuracy.",10,MUTED)
        with open("results/routing_audit.csv",encoding="utf8") as f: rows=list(csv.DictReader(f))
        table(box,[("Photo",100),("Score",90),("Prediction",120),("Virtual bin",115),("Reference",110),("Centre check",130)],[[r["image"],format(float(r["score"]),".1%"),r["prediction"],r["virtual_bin"],r["reference"],r["centre_check"]] for r in rows])
        line(box,"Ambiguous means multiple annotated boxes contain the same predicted centre.",10,MUTED)
    def view_analytics(self):
        rows=self.filter_bar()
        attempts=[r for r in rows if r['status']!='observed']
        done=[r for r in rows if r['status']=='collected']
        self.metrics([('Records',len(rows)),('Virtual sorts',len(done)),('Rejected',len(attempts)-len(done)),('Delivery rate',f'{len(done)/len(attempts):.1%}' if attempts else '—')])
        c=card(self.body);c.pack(fill='both',expand=True)
        heading=strip(c)
        label(heading,'Virtual deliveries by material',12,INK,True).pack(side='left')
        if Path('results/routing_audit.csv').is_file():button(heading,'Baseline route audit',self.view_audit).pack(side='right')
        counts=Counter(r['category'] for r in done)
        self.bars(c,[counts[k] for k in NAMES],max(counts.values(),default=1))
        if rows:line(c,f"Mean detection score   {sum(r['confidence'] for r in rows)/len(rows):.1%}",10,MUTED)
        self.note.configure(text='Rate = virtual deliveries divided by simulated attempts. This is not detector accuracy. Source filter applies to charts and export.')
    def view_models(self):
        name=self.model.get()
        rows=data.history(name)
        r=rows[-1] if rows else {}
        def val(k):return f'{float(r[k]):.2%}' if k in r else '—'
        self.metrics([('Epochs logged',len(rows)),('Precision',val('metrics/precision(B)')),('Recall',val('metrics/recall(B)')),('mAP50–95',val('metrics/mAP50-95(B)'))])
        box=card(self.body);box.pack(fill='both',expand=True)
        line(box,'Validation history   /   '+name,13,INK,True)
        line(box,'Latest logged epoch above. Inference loads best.pt. Choose a local checkpoint in the header.',10,MUTED)
        if rows:
            chart=tk.Canvas(box,height=105,bg=WHITE,highlightthickness=0)
            chart.pack(fill='x',pady=6)
            def draw(e):
                chart.delete('all')
                peak=max(float(row[key]) for row in rows for key in ['metrics/mAP50(B)','metrics/mAP50-95(B)'])
                top=min(1,max(.1,(int(peak*10)+1)/10))
                for y in (10,52,95):chart.create_line(110,y,e.width-10,y,fill='#dbe6e6')
                for i,k in enumerate(['metrics/mAP50(B)','metrics/mAP50-95(B)']):
                    color=[ACC,'#547acf'][i]
                    chart.create_text(10,20+i*23,anchor='w',text=['mAP50','mAP50–95'][i],fill=color)
                    pts=[(110+j*(e.width-125)/max(1,len(rows)-1),95-85*float(row[k])/top) for j,row in enumerate(rows)]
                    if len(pts)>1:chart.create_line(*[a for pt in pts for a in pt],fill=color,width=2)
                    for x,y in pts:chart.create_oval(x-3,y-3,x+3,y+3,fill=color,outline='')
                chart.create_text(10,77,anchor='w',text=f'0–{top:.0%}',fill=MUTED)
            chart.bind('<Configure>',draw)
            table(box,[('Epoch',70),('Elapsed (s)',98),('Box loss',98),('Precision',100),('Recall',95),('mAP50',100),('mAP50–95',115)],[[v[k] for k in ['epoch','time','train/box_loss','metrics/precision(B)','metrics/recall(B)','metrics/mAP50(B)','metrics/mAP50-95(B)']] for v in reversed(rows)],4)
        else:line(box,'No completed epoch records.')
        self.note.configure(text='Training is paused. Only completed epochs shown. Run timers restart when a checkpoint is resumed.' if Path('logs/pause.request').exists() else 'Local validation logs. Refresh by reopening this page.')
    def view_settings(self):
        c=card(self.body);c.pack(fill='both',expand=True)
        line(c,'Desktop preferences',15,INK,True)
        line(c,'Changes apply to new sessions. No training or camera starts automatically.',10,MUTED)
        fields={}
        for key,title,values in [('threshold','Collection threshold (%)',list(range(100))),('speed','Movement interval (ms)',[100,200,350,500]),('camera','Camera index',list(range(5))),('planner','Default planner',['A*','Dijkstra'])]:
            r=frame(c);r.pack(fill='x',pady=10)
            label(r,title,11,width=30).pack(side='left')
            fields[key]=tk.StringVar(value=str(self.cfg[key]))
            combo(r,fields[key],values,15).pack(side='left')
        def apply():
            for k,v in fields.items():self.cfg[k]=v.get() if k=='planner' else int(v.get())
            self.planner.set(self.cfg['planner'])
            self.persist()
            self.world=None;self.kind=None
            self.note.configure(text='Preferences saved. Start a new simulation to use them.')
        button(c,'Save preferences',apply,True).pack(anchor='w',pady=12)
        line(c,'The confidence threshold is a demonstration setting. Lower values can increase incorrect sorting.',10,MUTED,wraplength=650,justify='left')




