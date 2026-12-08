import math
for i in [-10,-5,0,5,10]:
 v=1.65+20*0.005*i
 assert 0.05 < v < 3.1
 print(f'{i:+3} A  {v:.3f} V  ADC={round(v/3.3*4095)}  P={i*i*.005:.3f} W')
assert math.isclose(10**2*.005,.5)
print('RC fc =',1/(2*math.pi*1000*100e-9),'Hz')
print('Ideal transfer: PASS; hardware: NOT VERIFIED')
