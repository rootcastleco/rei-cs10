import pcbnew as p, os
b=p.BOARD()
b.SetCopperLayerCount(2)
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(x),mm(y))
def fxy(v):return (p.ToMM(v.x),p.ToMM(v.y))
nets={}
for name in ['BUS_IN','BUS_FUSED','LOAD_PLUS','SENSE_P','SENSE_N','GND','3V3','OUT_RAW','ADC']:
 n=p.NETINFO_ITEM(b,name);b.Add(n);nets[name]=n
def fp(ref,lib,part,value,x,y,angle,mapping):
 f=p.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',part)
 assert f,part
 f.SetReference(ref);f.SetValue(value);f.SetFPID(p.LIB_ID(lib,part));f.SetPosition(xy(x,y));f.SetOrientationDegrees(angle);b.Add(f)
 for pad in f.Pads():
  if pad.GetNumber() in mapping:pad.SetNet(nets[mapping[pad.GetNumber()]])
  print(ref,pad.GetNumber(),fxy(pad.GetPosition()),pad.GetNetname())
 f.Value().SetVisible(False)
 return f
term='TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal'
J1=fp('J1','TerminalBlock_Phoenix',term,'BUS IN',104,114,-90,{'1':'BUS_IN','2':'GND'})
J2=fp('J2','TerminalBlock_Phoenix',term,'LOAD OUT',145,104,0,{'1':'LOAD_PLUS','2':'GND'})
F1=fp('F1','Fuse','Fuse_Blade_ATO_directSolder','10A provisional',113,104,0,{'1':'BUS_IN','2':'BUS_FUSED'})
RSH=fp('RSH1','Resistor_SMD','R_Shunt_Vishay_WSK2512_6332Metric_T1.19mm','5mR 1W WSK2512',134,104,0,{'1':'BUS_FUSED','2':'SENSE_P','3':'SENSE_N','4':'LOAD_PLUS'})
U1=fp('U1','Package_SO','SOIC-8_3.9x4.9mm_P1.27mm','INA240A1D',134,116,0,{'1':'SENSE_N','2':'GND','3':'GND','5':'OUT_RAW','6':'3V3','7':'3V3','8':'SENSE_P'})
C1=fp('C1','Capacitor_SMD','C_0805_2012Metric','100n',141,115,0,{'1':'3V3','2':'GND'})
R2=fp('R2','Resistor_SMD','R_0805_2012Metric','1k',140,121,0,{'1':'OUT_RAW','2':'ADC'})
C2=fp('C2','Capacitor_SMD','C_0805_2012Metric','100n',146,121,0,{'1':'ADC','2':'GND'})
J3=fp('J3','Connector_PinHeader_2.54mm','PinHeader_1x03_P2.54mm_Vertical','3V3 GND ADC',147,130,90,{'1':'3V3','2':'GND','3':'ADC'})
def track(net,pts,width=.3,layer=p.F_Cu):
 for a,z in zip(pts,pts[1:]):
  if a==z:continue
  tr=p.PCB_TRACK(b);tr.SetStart(xy(*a));tr.SetEnd(xy(*z));tr.SetWidth(mm(width));tr.SetLayer(layer);tr.SetNet(nets[net]);b.Add(tr)
def via(net,x,y,d=.65,dr=.3):
 v=p.PCB_VIA(b);v.SetPosition(xy(x,y));v.SetWidth(mm(d));v.SetDrill(mm(dr));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[net]);b.Add(v)
def pad(f,num):return fxy(next(q for q in f.Pads() if q.GetNumber()==str(num)).GetPosition())
def edge(a,z):
 s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(xy(*a));s.SetEnd(xy(*z));s.SetLayer(p.Edge_Cuts);s.SetWidth(mm(.05));b.Add(s)
for a,z in zip([(97,95),(158,95),(158,135),(97,135)],[(158,95),(158,135),(97,135),(97,95)]):edge(a,z)
def label(s,x,y,size=1):
 t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(xy(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(xy(size,size));t.SetTextThickness(mm(.15));b.Add(t)
label('ROOTCASTLE  REI-CS10  REV B',118,130,1.2)
label('6-36V DC   +/-10A',118,132,.9)
label('BUS IN',110,123)
label('OUT + GND',147.5,111)
label('3V3  GND  ADC',147,126.7,.85)
# ROUTES
# High-current copper path, two layers for return.
track('BUS_IN',[pad(J1,1),(107,111),(113,105),pad(F1,1)],2.5)
track('BUS_FUSED',[pad(F1,2),(126.5,104),(129.0,103.365),pad(RSH,1)],2.5)
track('LOAD_PLUS',[pad(RSH,4),(141,104.635),(142,104),pad(J2,1)],2.5)
# Separate sense traces: positive top; negative bottom via pair.
track('SENSE_P',[pad(RSH,2),(130.57,108),(133,110.43),(136.475,110.43),pad(U1,8)],.25)
track('SENSE_N',[pad(RSH,3),(137.43,100.8),(138.5,99.73)],.25)
via('SENSE_N',138.5,99.73)
track('SENSE_N',[(138.5,99.73),(128.5,109.73),(128.5,114.095)],.25,p.B_Cu)
via('SENSE_N',128.5,114.095)
track('SENSE_N',[(128.5,114.095),pad(U1,1)],.25)
# Local analog ground, bottom return connection through vias
track('GND',[pad(U1,2),pad(U1,3)],.3)
track('GND',[pad(U1,3),(129.5,116.635),(128.6,117.535)],.4)
via('GND',128.6,117.535)
for f,n,x,y in [(C1,2,143.3,115),(C2,2,148.3,121)]:
 track('GND',[pad(f,n),(x,y)],.4);via('GND',x,y)
track('GND',[pad(J1,2),(104,124),(109,130),(127,130),(138,124),(150.08,124),pad(J2,2)],2.5,p.B_Cu)
track('GND',[(128.6,117.535),(128.6,125),(127,126.6),(127,130)],.5,p.B_Cu)
track('GND',[(143.3,115),(150.08,115)],.5,p.B_Cu)
track('GND',[(148.3,121),(148.3,124)],.5,p.B_Cu)
track('GND',[pad(J3,2),(149.54,124)],.5,p.B_Cu)
# Power and ADC signals
track('3V3',[pad(U1,6),pad(U1,7),(138,115.365),(138.365,115),pad(C1,1)],.35)
track('3V3',[pad(U1,6),(138.1,116.635),(138.5,117.035),(141,117.035)],.3)
via('3V3',141,117.035)
track('3V3',[(141,117.035),(141,119),(142,120),(142,122.2)],.35,p.B_Cu)
via('3V3',142,122.2)
track('3V3',[(142,122.2),(142,125),pad(J3,1)],.35)
track('OUT_RAW',[pad(U1,5),(137,117.905),(139.0875,119.9925),pad(R2,1)],.3)
track('ADC',[pad(R2,2),pad(C2,1)],.35)
track('ADC',[pad(C2,1),(145.05,122.3),(148,125.25),(152.08,125.25),pad(J3,3)],.35)

p.SaveBoard(os.path.join(os.path.dirname(__file__),'REI_CS10_RevB.kicad_pcb'),b)
