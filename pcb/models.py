import os, pcbnew as p
from pathlib import Path
base=Path(__file__).resolve().parent
dest=base/'models';dest.mkdir(exist_ok=True)
board=p.LoadBoard(str(base/'REI_CS10_RevB.kicad_pcb'))
scale=1/2.54
def box(x,y,z,w,d,h,c):
 t=' '.join(f'{i*scale:.5f}' for i in (x,y,z))
 s=' '.join(f'{i*scale:.5f}' for i in (w,d,h))
 return f'Transform {{ translation {t} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c} }} }} geometry Box {{ size {s} }} }} ] }}'
def cylinder(x,y,z,r,h,c):
 t=' '.join(f'{i*scale:.5f}' for i in (x,y,z))
 return f'Transform {{ translation {t} rotation 1 0 0 1.5707963 children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c} }} }} geometry Cylinder {{ radius {r*scale:.5f} height {h*scale:.5f} }} }} ] }}'
silver='0.68 0.70 0.72'; dark='0.12 0.13 0.15'; green='0.05 0.35 0.20'; beige='0.62 0.49 0.29'; red='0.64 0.06 0.05'
for f in board.GetFootprints():
 ref=f.GetReference(); a=[]
 if ref in ['J1','J2']:
  a+=[box(2.54,0,5,10.2,9.5,10,green)]
  for x in (0,5.08):
   a+=[cylinder(x,0,10.05,1.75,.25,silver),box(x,0,10.2,2.4,.32,.1,dark),box(x,4.8,3.0,3.3,.2,3.1,dark)]
 elif ref=='F1':
  a+=[box(4.65,0,6,19,5,12,red),box(0,0,1.25,5.5,1.2,2.5,silver),box(9.3,0,1.25,5.5,1.2,2.5,silver)]
 elif ref=='RSH1':
  a+=[box(0,0,.7,6.4,3.2,1.4,dark)]
  for x in (-2.7,2.7):a+=[box(x,0,.73,1.0,3.2,1.45,silver)]
 elif ref=='U1':
  a+=[box(0,0,.85,3.9,4.9,1.5,dark),cylinder(-1.2,1.65,1.61,.30,.03,'0.5 0.5 0.5')]
  for x in (-2.45,2.45):
   for y in (-1.905,-.635,.635,1.905):a+=[box(x,y,.35,1.45,.40,.22,silver)]
 elif ref=='J3':
  a+=[box(0,-2.54,1.3,2.5,7.6,2.6,dark)]
  for y in (0,-2.54,-5.08):a+=[box(0,y,3.7,.65,.65,5.0,'0.75 0.60 0.22')]
 else:
  a+=[box(0,0,.50,2.0,1.25,1.0,beige if ref.startswith('C') else dark)]
  for x in (-.82,.82):a+=[box(x,0,.51,.4,1.25,1.02,silver)]
 path=dest/(ref+'.wrl');path.write_text('#VRML V2.0 utf8\n'+'\n'.join(a))
 # Replace model references with portable approximate geometry.
 f.Models().clear()
 model=p.FP_3DMODEL();model.m_Filename='${KIPRJMOD}/models/'+path.name;f.Add3DModel(model)
p.SaveBoard(str(base/'REI_CS10_RevB.kicad_pcb'),board)
