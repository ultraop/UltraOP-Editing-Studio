"""Nondestructive RGBA PNG editor. Pillow required; writes a separate file only."""
from pathlib import Path

def edit_png(source,output,width,height,rotation=0,opacity=1,tint=None,tint_amount=0):
 from PIL import Image,ImageOps
 source,output=Path(source),Path(output)
 if source.resolve()==output.resolve() or output.exists():raise FileExistsError('Choose a new output filename.')
 if not 1<=width<=8192 or not 1<=height<=8192 or width*height>32_000_000:raise ValueError('Invalid dimensions.')
 if not 0<=opacity<=1 or not 0<=tint_amount<=1:raise ValueError('Opacity and tint must be 0–1.')
 with Image.open(source) as img:
  im=img.convert('RGBA').resize((width,height),Image.Resampling.LANCZOS)
 if tint:
  rgb=Image.blend(im.convert('RGB'),Image.new('RGB',im.size,tint),tint_amount);rgb.putalpha(im.getchannel('A'));im=rgb
 im.putalpha(im.getchannel('A').point(lambda a:round(a*opacity)));im=im.rotate(rotation,resample=Image.Resampling.BICUBIC,expand=True)
 with output.open('xb') as f:im.save(f,format='PNG')
 return output

def dialog(parent,source):
 import tkinter as tk
 from tkinter import ttk,filedialog,messagebox
 from PIL import Image
 with Image.open(source) as im:w,h=im.size
 win=tk.Toplevel(parent);win.title('Edit PNG — save a new copy');win.transient(parent);win.grab_set();frame=ttk.Frame(win,padding=16);frame.pack(fill='both',expand=True)
 fields=[('Width (px)',str(w)),('Height (px)',str(h)),('Rotation (degrees)','0'),('Opacity (0–1)','1'),('Tint color (#RRGGBB)','#6486e4'),('Tint strength (0–1)','0')];values=[]
 for i,(label,v) in enumerate(fields):
  ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w',pady=4);var=tk.StringVar(value=v);values.append(var);ttk.Entry(frame,textvariable=var).grid(row=i,column=1,pady=4)
 def save():
  try:
   w,h,rot,op,tint,strength=[v.get() for v in values];out=filedialog.asksaveasfilename(parent=win,defaultextension='.png',initialfile=Path(source).stem+' custom.png',filetypes=[('PNG','*.png')]);
   if not out:return
   edit_png(source,out,int(w),int(h),float(rot),float(op),tint,float(strength));messagebox.showinfo('Saved',out,parent=win);win.destroy()
  except Exception as e:messagebox.showerror('Edit failed',str(e),parent=win)
 ttk.Button(frame,text='Save as new PNG',command=save).grid(row=len(fields),columnspan=2,pady=10)
