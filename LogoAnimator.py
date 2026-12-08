"""Export a transparent PNG as a simple alpha MOV overlay. Requires Pillow and FFmpeg."""
from pathlib import Path
import math, shutil, subprocess, tempfile, os

def render_logo(source,output,style='pop',fps=30,seconds=3):
 from PIL import Image
 if style not in ('pop','slide','fade'):raise ValueError('Unknown animation style')
 ff=shutil.which('ffmpeg')
 if not ff:raise RuntimeError('Install FFmpeg and add it to PATH.')
 source,output=Path(source),Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 if output.exists():raise FileExistsError(str(output))
 with Image.open(source) as src:
  src=src.convert('RGBA');src.thumbnail((440,240),Image.Resampling.LANCZOS)
  fd,temp=tempfile.mkstemp(suffix='.mov',dir=output.parent);os.close(fd)
  try:
   cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','640x360','-framerate',str(fps),'-i','-','-an','-c:v','prores_ks','-profile:v','4','-pix_fmt','yuva444p10le',temp]
   proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
   try:
    count=round(fps*seconds)
    for i in range(count):
     t=i/fps;u=min(1,t/.45);v=min(1,(count-1-i)/fps/.4);e=(1-(1-u)**3)*v
     scale=(.25+.75*e+.12*math.sin(math.pi*u)*v) if style=='pop' else 1
     im=src.resize((max(1,round(src.width*scale)),max(1,round(src.height*scale))),Image.Resampling.LANCZOS);im.putalpha(im.getchannel('A').point(lambda a:round(a*e)))
     x=(640-im.width)//2; y=(360-im.height)//2
     if style=='slide':x-=round(380*(1-e))
     frame=Image.new('RGBA',(640,360));frame.paste(im,(x,y));proc.stdin.write(frame.tobytes())
    proc.stdin.close();error=proc.stderr.read();code=proc.wait()
    if code:raise RuntimeError(error.decode(errors='replace'))
   except BaseException:
    if proc.poll() is None:proc.kill();proc.wait()
    raise
   os.replace(temp,output)
  finally:Path(temp).unlink(missing_ok=True)
 return output
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');p.add_argument('--style',choices=['pop','slide','fade'],default='pop');a=p.parse_args();print(render_logo(a.source,a.output,a.style))
