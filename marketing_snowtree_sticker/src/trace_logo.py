"""แปลงโลโก้ icons/icon-512.png เป็นเวกเตอร์ (ไม่วาดใหม่ — trace จากไฟล์ต้นฉบับตรง ๆ)
ผลลัพธ์ logo_paths.json : [{color:'#rrggbb', d:'M..Z'}], viewBox = bbox ของโลโก้"""
import json, numpy as np
from PIL import Image
from skimage import measure
from scipy.ndimage import gaussian_filter, zoom
import os
ROOT=os.path.dirname(os.path.abspath(__file__))
im=np.asarray(Image.open(os.path.join(ROOT,'../../icons/icon-512.png')).convert('RGB')).astype(float)
pal=[(246,241,235),(201,122,83),(180,102,63),(168,94,59),(154,87,55),(124,72,48),(94,58,42),(67,45,36),(182,106,67)]
P=np.array(pal,float)
d=((im[:,:,None,:]-P[None,None])**2).sum(-1); lab=d.argmin(-1)
fg=lab>0; ys,xs=np.where(fg); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
print('bbox',x0,y0,x1,y1)
S=8
out=[]
for k in range(1,len(pal)):
    m=(lab==k).astype(float)
    if m.sum()<30: continue
    m=np.pad(m,4)
    mz=zoom(m,S,order=1); mz=gaussian_filter(mz,S*0.7)
    cs=measure.find_contours(mz,0.5)
    parts=[]
    for c in cs:
        c=measure.approximate_polygon(c,tolerance=S*0.55)
        if len(c)<4: continue
        pts=[((x/S-4+0.5/S)-x0,(y/S-4+0.5/S)-y0) for y,x in c]
        parts.append('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'Z')
    out.append({'color':'#%02x%02x%02x'%pal[k],'d':' '.join(parts)})
json.dump({'w':int(x1-x0),'h':int(y1-y0),'paths':out},open(os.path.join(ROOT,'logo_paths.json'),'w'))
print([ (o['color'],len(o['d'])) for o in out])
