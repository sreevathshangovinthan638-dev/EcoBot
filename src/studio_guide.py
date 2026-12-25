"""Desktop guide. The animated path explains the workflow without running inference."""
from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
TOOLS = [('python','Python','App logic'), ('opencv','OpenCV','Camera frames'),
         ('pytorch','PyTorch','YOLOv8 model'), ('sqlite','SQLite','Event storage'),
         ('jupyter','Jupyter','Data analysis'), ('vscode','VS Code','Development')]


def brand(side):
    c = tk.Canvas(side, bg=side['bg'], height=75, highlightthickness=0)
    c.pack(fill='x')
    mint = '#83e5bf'
    c.create_oval(16,24,56,58,fill=mint,outline='')
    c.create_oval(20,29,52,51,fill='#102d32',outline='')
    for x in (29,42):
        c.create_oval(x-2,36,x+2,43,fill='white',outline='')
    c.create_polygon(35,26,35,16,54,11,48,24,fill=mint,smooth=True)
    c.create_text(66,28,text='EcoBot',font=('Segoe UI',20,'bold'),anchor='w',fill='white')
    c.create_text(68,51,text='SORTING LAB',font=('Segoe UI',9,'bold'),anchor='w',fill=mint)


def tools(parent):
    parent.icons = []
    for i,(key,title,role) in enumerate(TOOLS):
        parent.columnconfigure(i,weight=1,uniform='logos')
        with Image.open(ASSETS / (key+'.png')) as source:
            icon = ImageTk.PhotoImage(source.resize((30,30),Image.Resampling.LANCZOS))
        parent.icons.append(icon)
        tk.Label(parent,image=icon,bg='white').grid(row=0,column=i)
        for row,text,size,color in [(1,title,10,'#153239'),(2,role,9,'#536d76')]:
            tk.Label(parent,text=text,bg='white',fg=color,font=('Segoe UI',size,'bold' if row==1 else 'normal')).grid(row=row,column=i)


class Guide(tk.Canvas):
    def __init__(self, parent, threshold, navigate):
        super().__init__(parent,height=108,highlightthickness=0,bg=parent['bg'],cursor='hand2')
        self.steps = [('Image input','Photo or camera','image'),('YOLOv8 Nano','Predict material','models'),
                      ('Score check',f'Above {threshold}% to route','settings'),
                      ('Virtual robot','Plan, lift and sort','ai'),('History','Inspect the record','history')]
        self.bind('<Button-1>',lambda e:navigate(self.steps[min(4,max(0,5*e.x//self.winfo_width()))][2]))
        self.bind('<Configure>',self.draw)
        self.index = 0
        self.timer = None
        self.bind('<Destroy>',lambda e:self.pause())
        self.play()

    def draw(self,event=None):
        self.delete('all')
        step = self.winfo_width()/5
        self.create_line(step/2,29,4.5*step,29,fill='#57867d',width=2)
        for i,(title,caption,_) in enumerate(self.steps):
            x = step*(i+.5)
            active = i == self.index
            self.create_oval(x-18,11,x+18,47,outline='#84e4be',width=2,
                             fill='#84e4be' if active else '#174942')
            self.create_text(x,29,text=str(i+1),font=('Segoe UI',12,'bold'),fill='#102d32' if active else 'white')
            self.create_text(x,66,text=title,font=('Segoe UI',11,'bold'),fill='white')
            self.create_text(x,86,text=caption,font=('Segoe UI',9),fill='#c5e7df')

    def play(self):
        self.draw()
        self.timer = self.after(2000,self.advance)

    def advance(self):
        self.index = (self.index+1)%5
        self.play()

    def pause(self):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None
