"""Native cross-platform Tk desktop interface; Windows executable entry point."""
import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from agent.core import DeepSeek, generate, MODEL

class App:
    def __init__(self, window):
        self.window = window
        window.title("Architecture Code Agent")
        window.geometry("840x660")
        window.minsize(690, 560)
        window.configure(bg="#f4f6f8")
        self.events = queue.Queue()
        self.cancel = threading.Event()
        self.worker = None
        self.folder = None
        style = ttk.Style(window)
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f6f8")
        style.configure("TLabel", background="#f4f6f8", foreground="#25324a", font=("Segoe UI",10))
        style.configure("Heading.TLabel", font=("Segoe UI",23,"bold"), foreground="#172c45")
        style.configure("Sub.TLabel", foreground="#52667a")
        style.configure("Primary.TButton", foreground="white", background="#196f73", padding=9, font=("Segoe UI",10,"bold"))
        style.map("Primary.TButton", background=[("active","#135b60"),("disabled","#9cabad")])
        frame = ttk.Frame(window,padding=24)
        frame.pack(fill="both",expand=True)
        frame.columnconfigure(0,weight=1)
        frame.rowconfigure(11,weight=1)
        ttk.Label(frame,text="Architecture Code Agent",style="Heading.TLabel").grid(row=0,column=0,sticky="w")
        ttk.Label(frame,text=f"Generate a software project from architectural documents · {MODEL}",style="Sub.TLabel").grid(row=1,column=0,sticky="w",pady=(2,20))
        self.key = tk.StringVar(value=os.environ.get("DEEPSEEK_API_KEY",""))
        self.doc = tk.StringVar()
        self.views = tk.StringVar()
        self.output = tk.StringVar(value=str(Path.home()/"Documents"/"GeneratedProjects"))
        self.entry_widgets = []
        ttk.Label(frame,text="DeepSeek API key").grid(row=2,column=0,sticky="w")
        key = ttk.Entry(frame,textvariable=self.key,show="•")
        key.grid(row=3,column=0,sticky="ew",pady=(4,10))
        self.entry_widgets.append(key)
        ttk.Label(frame,text="Documents are sent to the official DeepSeek API; the key is not saved.",style="Sub.TLabel").grid(row=4,column=0,sticky="w",pady=(0,12))
        self.path_row(frame,5,"Architecture documentation (.md)",self.doc,False)
        self.path_row(frame,6,"Architecture views / UML (.md)",self.views,False)
        self.path_row(frame,7,"Output parent directory",self.output,True)
        buttons = ttk.Frame(frame)
        buttons.grid(row=8,column=0,sticky="ew",pady=(16,10))
        self.start = ttk.Button(buttons,text="Generate project",style="Primary.TButton",command=self.run)
        self.start.pack(side="left")
        self.stop = ttk.Button(buttons,text="Cancel",command=self.request_cancel,state="disabled")
        self.stop.pack(side="left",padx=8)
        self.open = ttk.Button(buttons,text="Open output folder",command=self.open_folder,state="disabled")
        self.open.pack(side="right")
        self.status = tk.StringVar(value="Ready")
        ttk.Label(frame,textvariable=self.status).grid(row=9,column=0,sticky="w")
        self.progress = ttk.Progressbar(frame,mode="indeterminate")
        self.progress.grid(row=10,column=0,sticky="ew",pady=(4,10))
        logs = ttk.Frame(frame)
        logs.grid(row=11,column=0,sticky="nsew")
        logs.columnconfigure(0,weight=1)
        logs.rowconfigure(0,weight=1)
        self.log = tk.Text(logs,background="#172c45",foreground="#d7e6ef",font=("Consolas",10),wrap="word",relief="flat",padx=12,pady=10,state="disabled")
        self.log.grid(row=0,column=0,sticky="nsew")
        scroll = ttk.Scrollbar(logs,command=self.log.yview)
        scroll.grid(row=0,column=1,sticky="ns")
        self.log.configure(yscrollcommand=scroll.set)
        window.after(100,self.drain)
        window.protocol("WM_DELETE_WINDOW",self.close)
    def path_row(self,parent,row,label,var,is_dir):
        box = ttk.Frame(parent)
        box.grid(row=row,column=0,sticky="ew",pady=4)
        box.columnconfigure(0,weight=1)
        ttk.Label(box,text=label).grid(row=0,column=0,sticky="w")
        entry = ttk.Entry(box,textvariable=var)
        entry.grid(row=1,column=0,sticky="ew",pady=4)
        browse = ttk.Button(box,text="Browse…",command=lambda:self.browse(var,is_dir))
        browse.grid(row=1,column=1,padx=(8,0))
        self.entry_widgets.extend([entry,browse])
    def browse(self,var,is_dir):
        value = filedialog.askdirectory() if is_dir else filedialog.askopenfilename(filetypes=[("Markdown","*.md"),("All files","*.*")])
        if value:
            var.set(value)
    def run(self):
        try:
            api = DeepSeek(self.key.get())
            inputs = (self.doc.get().strip(), self.views.get().strip(),self.output.get().strip())
            if not all(inputs) or not all(Path(x).is_file() for x in inputs[:2]):
                raise ValueError("Select both Markdown files and an output directory.")
        except ValueError as e:
            messagebox.showerror("Check configuration",str(e))
            return
        self.cancel.clear()
        self.folder = None
        self.open.configure(state="disabled")
        self.start.configure(state="disabled")
        self.stop.configure(state="normal")
        for w in self.entry_widgets:
            w.configure(state="disabled")
        self.progress.start(12)
        self.status.set("Generating…")
        self.log.configure(state="normal")
        self.log.delete("1.0","end")
        self.log.configure(state="disabled")
        def work():
            try:
                result = generate(*inputs,api,lambda s:self.events.put(("log",s)),self.cancel)
                self.events.put(("done",result))
            except Exception as e:
                self.events.put(("error",str(e)))
        self.worker=threading.Thread(target=work,daemon=True)
        self.worker.start()
    def request_cancel(self):
        self.cancel.set()
        self.status.set("Cancelling after current API request…")
        self.stop.configure(state="disabled")
    def drain(self):
        while not self.events.empty():
            kind,data=self.events.get()
            if kind=="log":
                self.log.configure(state="normal")
                self.log.insert("end",data+"\n")
                self.log.see("end")
                self.log.configure(state="disabled")
            else:
                self.progress.stop()
                self.start.configure(state="normal")
                self.stop.configure(state="disabled")
                for w in self.entry_widgets:
                    w.configure(state="normal")
                self.status.set(data["status"].capitalize() if kind=="done" else "Error")
                if kind=="done":
                    self.folder=str(Path(data["project"]).parent)
                    self.open.configure(state="normal")
                else:
                    messagebox.showerror("Generation error",data)
        self.window.after(100,self.drain)
    def open_folder(self):
        if self.folder:
            if os.name=="nt":
                os.startfile(self.folder)
            else:
                import subprocess,sys
                subprocess.Popen(["open" if sys.platform=="darwin" else "xdg-open",self.folder])
    def close(self):
        if self.worker and self.worker.is_alive():
            self.request_cancel()
            messagebox.showinfo("Generation still active","Please wait for the current API request to return so the partial project report can be saved.")
        else:
            self.window.destroy()

if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
