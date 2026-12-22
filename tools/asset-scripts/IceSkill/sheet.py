import sys,glob
from PIL import Image,ImageDraw
src,out=sys.argv[1],sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 4
fs=sorted(glob.glob(src+'/*.png'));ims=[Image.open(f) for f in fs];w,h=ims[0].size
rows=(len(fs)+cols-1)//cols
c=Image.new('RGB',(w*cols,h*rows));d=ImageDraw.Draw(c)
for i,(f,im) in enumerate(zip(fs,ims)):
  x,y=(i%cols)*w,(i//cols)*h;c.paste(im,(x,y));d.text((x+6,y+6),f.split('_')[-1][:-4],fill=(255,255,0))
c.save(out,quality=85)
