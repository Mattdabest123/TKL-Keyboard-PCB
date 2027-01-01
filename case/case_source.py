# KB84 case. Units mm. X right, Y toward the back (Y = -key y), Z up, Z=0 is the TOP of the main PCB.
import cadquery as cq, csv, math, pickle
P=dict(tilt=5.0, wall=3.0, floor=3.0, bezel_z=12.0, part_z=4.25, pcb_clear=1.5, tab=7.2, pocket=8.0, gasket=2.5, key_gap=0.6, head=33.1, r=6.0)
t=math.tan(math.radians(P['tilt']))
PX0,PX1,PY0,PY1=-2.4,350.2,-2.4,126.2            # main PCB edges in key coordinates
IX0,IX1,IY1=PX0-1.5,PX1+1.5,PY1+1.5              # cavity round the PCB
OX0,OX1,OY1=IX0-9.5,IX1+9.5,IY1+9.5              # outside of the case
IYB=IX0-P['head']; OYB=IYB-P['wall']             # back cavity wall, outside back
FX0,FX1=OX0+3,OX1-3
Zt,Zp=P['bezel_z'],P['part_z']
zi=lambda y:-6-(OY1-y)*t                         # inside floor height at key-y
zo=lambda y:zi(y)-P['floor']
def bx(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,-y1,z0))
def cyl(x,y,d,z0,z1): return cq.Workplane('XY').circle(d/2).extrude(z1-z0).translate((x,-y,z0))
def slab(x0,x1,y0,y1,f0,f1):                     # prism between two z(y) functions
    return cq.Workplane('YZ').polyline([(-y0,f0(y0)),(-y1,f0(y1)),(-y1,f1(y1)),(-y0,f1(y0))]).close().extrude(x1-x0).translate((x0,0,0))
def fuse(L):
    a=L[0]
    for b in L[1:]: a=a.union(b)
    return a
U=19.05
W={'Backspace':2,'Tab':1.5,'Backslash':1.5,'Caps':1.75,'Enter':2.25,'LShift':2.25,'RShift':2.75,'LCtrl':1.25,'LFn':1.25,'LAlt_Cmd':1.25,'Space':6.25,'RAlt_Opt':1.25,'RFn':1.25,'Menu':1.25,'RCtrl':1.25}
K=[(r['key'],float(r['x_mm']),float(r['y_mm']),W.get(r['key'],1)) for r in csv.DictReader(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','KB84_Main','fab','keymap_led_map.csv')))]
assert len(K)==84
G=P['key_gap']
OPEN=[(0,19.05,0,19.05),(38.1,114.3,0,19.05),(123.825,200.025,0,19.05),(209.55,285.75,0,19.05),(0,285.75,28.575,123.825),(290.5125,347.6625,28.575,66.675),(309.5625,328.6125,85.725,104.775+1),(290.5125,347.6625,104.775,123.825)]
for k,x,y,w in K: assert any(a-.01<=x-w*U/2 and x+w*U/2<=b+.01 and c-.01<=y-U/2 and y+U/2<=d+.01 for a,b,c,d in OPEN),k
# gasket tabs: (centre x, centre y, direction)
TB=[66,160,275]; TF=[45,130,222,307]; TS=[35,95]; TW=16
def tabs(clear,z0,z1,reach):
    w=TW/2+clear; L=[]
    L+=[bx(x-w,x+w,PY0-reach,PY0+1,z0,z1) for x in TB]+[bx(x-w,x+w,PY1-1,PY1+reach,z0,z1) for x in TF]
    L+=[bx(PX0-reach,PX0+1,y-w,y+w,z0,z1) for y in TS]+[bx(PX1-1,PX1+reach,y-w,y+w,z0,z1) for y in TS]; return fuse(L)
SC=[(OX0+6,OY1-6),(88,OY1-4.75),(176,OY1-4.75),(264,OY1-4.75),(OX1-6,OY1-6),(OX0+4.75,65),(OX1-4.75,65),(-5,-33.5),(78,-33.5),(158,-33.5),(280,-33.5),(353,-33.5)]
BACK=[s for s in SC if s[1]<0]
FP=(318,-20.0)                                    # fingerprint sensor centre
WIN=(291.5,346.5,1.5,17.5)                        # screen window
outer=lambda z0,z1:cq.Workplane('XY').box(OX1-OX0,OY1-OYB,z1-z0,centered=False).edges('|Z').fillet(P['r']).translate((OX0,-OY1,z0))
# ---------- TOP
top=outer(Zp,Zt).faces('>Z').edges().chamfer(1.2)
top=top.cut(bx(IX0,IX1,IX0,IY1,Zp-1,8.5)).cut(bx(FX0,FX1,IYB,IX0+.01,Zp-1,9))
top=top.cut(tabs(.5,Zp-1,5+P['gasket'],P['pocket']))
top=top.union(fuse([bx(x-TW/2,x+TW/2,PY0-P['pocket'],IX0,5+P['gasket'],9.5) for x in TB]))
top=top.union(fuse([cyl(x,y,10,Zp,9.5) for x,y in BACK]).intersect(outer(Zp,Zt)))
top=top.cut(fuse([bx(a-G,b+G,c-G,d+G,0,20) for a,b,c,d in OPEN]))
a,b,c,d=WIN; top=top.cut(bx(a,b,c,d,0,20)).cut(bx(a-1.5,b+1.5,c-1.5,d+1.5,10.5,20))
top=top.cut(cyl(*FP,25.4,0,20))
top=top.cut(fuse([cyl(x,y,4.0,Zp-1,Zp+6) for x,y in SC]))
# ---------- BOTTOM
bot=outer(-40,Zp).cut(slab(OX0-5,OX1+5,OYB-5,OY1+5,lambda y:-60,zo))
cav=slab(IX0,IX1,IYB,IY1,zi,lambda y:Zp+1).union(slab(FX0,FX1,IYB,IX0,zi,lambda y:Zp+1))
bot=bot.cut(cav).cut(tabs(.5,3.5-P['gasket'],Zp+1,P['pocket']))
zf=lambda y:zi(y)-.5
bot=bot.union(fuse([slab(x-TW/2,x+TW/2,PY0-P['pocket'],IX0,zf,lambda y:3.5-P['gasket']) for x in TB]))
bot=bot.union(fuse([cyl(x,y,10,-40,Zp) for x,y in BACK]).intersect(outer(-40,Zp).cut(slab(OX0-5,OX1+5,OYB-5,OY1+5,lambda y:-60,zo))))
# battery corral (pocket 95 x 65, floor foam or tape holds the cell)
BX0,BX1,BY0,BY1=171,266,IYB+.5,29
h=lambda y:zi(y)+5
for s in [(BX0-1.5,BX0,BY0,-12),(BX0-1.5,BX0,8,BY1),(BX1,BX1+1.5,BY0,-12),(BX1,BX1+1.5,8,BY1),(BX0-1.5,BX0+25,BY1,BY1+1.5),(BX1-25,BX1+1.5,BY1,BY1+1.5)]: bot=bot.union(slab(*s,zf,h))
# USB board: back edge at UY, left edge UX
UX,UY,UZ=93,IYB+.8,-15.7                          # UZ = top of the USB board
for hx in(3.4,48.6): bot=bot.union(slab(UX+hx-3,UX+hx+3,UY+15.4,UY+21.4,zf,lambda y:UZ-1.6)).cut(cyl(UX+hx,UY+18.4,1.7,UZ-1.6-4.2,0))
for hx in(2,46): bot=bot.union(slab(UX+hx,UX+hx+4,IYB-.5,UY+3,zf,lambda y:UZ-1.6))
def port(cx,cz,w,h_,rw,rh,r):
    f=lambda ww,hh,rr,y0,y1:cq.Workplane('XZ').rect(ww,hh).extrude(y1-y0).edges('|Y').fillet(rr).translate((cx,-y0,cz))
    return f(w,h_,r,OYB-1,IYB+1).union(f(rw,rh,min(rh,rw)/2-.01 if rh<9 else 2,OYB-1,OYB+2))
bot=bot.cut(port(UX+26,UZ+1.65,9.6,3.9,13.5,8,1.9)).cut(port(UX+9.4,UZ+.9,5.5,2.4,11,8,.6)).cut(port(UX+42.6,UZ+.9,5.5,2.4,11,8,.6))
# programming slot and reset pin hole
bot=bot.cut(bx(53,61.4,15,31,-40,-5)).cut(cyl(47.6,22.8,3.2,-40,-5))
bot=bot.cut(fuse([cyl(x,y,3.4,-45,Zp+1).union(cyl(x,y,6.5,-45,Zp-6)) for x,y in SC]))
for x,y in[(12,OY1-15),(OX1-26,OY1-15),(12,-20),(OX1-26,-20)]: bot=bot.cut(cq.Workplane('XY').circle(6.2).extrude(6).translate((0,0,-5)).rotate((0,0,0),(1,0,0),-P['tilt']).translate((x,-y,zo(y))))
# ---------- PLATE (1.5 mm FR4 / polycarbonate)
plate=bx(PX0,PX1,PY0,PY1,3.5,5).union(tabs(0,3.5,5,P['tab'])).cut(bx(288,400,-20,20,0,9)).cut(bx(54.5,60,15.5,30.5,0,9))
STB=[('Backspace',11.938),('Enter',11.938),('LShift',11.938),('RShift',11.938),('Space',50.0)]
kd={k:(x,y) for k,x,y,w in K}
plate=plate.cut(fuse([bx(x-7,x+7,y-7,y+7,0,9) for k,x,y,w in K]))
plate=plate.cut(fuse([bx(kd[k][0]+s*dx-3.6,kd[k][0]+s*dx+3.6,kd[k][1]-8.5,kd[k][1]+9.5,0,9) for k,dx in STB for s in(-1,1)]))
# ---------- small printed parts
plug=cyl(*FP,28,Zt,Zt+1.5).faces('>Z').edges().chamfer(.5).union(cyl(*FP,25.1,8,Zt))
window=bx(WIN[0]-1.35,WIN[1]+1.35,WIN[2]-1.35,WIN[3]+1.35,10.5,12)
# ---------- mock-ups, for checking only
pcb=bx(PX0,PX1,PY0,PY1,-1.6,0)
cmp=[('J_BAT1',202.6,211.8,-.1,10.7,5.6),('J_USB1',115.5,127.3,-.1,6.5,3.0),('J_FP1',303.5,313.3,-.1,6.5,3.0),('J_NP1',344.7,351.3,17.5,27.3,3.0),('U_MCU1',24.2,38.4,0,18.3,3.5),('SRs',75,270,21.5,29,1.8),('RST',46.2,53.8,22.4,28,2.0),('SWD',57.8,61.4,18.4,32.1,9.0)]
under=fuse([bx(a-2.4,b-2.4,max(c,0)-2.4,d-2.4,-1.6-hh,-1.6) for n,a,b,c,d,hh in cmp]+[bx(x-8,x+8,y-9,y+9,-3.5,-1.6) for k,x,y,w in K])
sw=fuse([bx(x-7.8,x+7.8,y-7.8,y+7.8,5,11.4) for k,x,y,w in K])
caps=[cq.Workplane('XY').rect(w*U-.95,U-.95).workplane(offset=8).rect(w*U-.95-5,U-.95-4.5).loft().translate((x,-y,11.5)) for k,x,y,w in K]
view=bx(292,328,2.5,16.5,4.5,7.4).union(bx(292.7,295.3,3.1,15.9,0,4.5))
usb=bx(UX,UX+52,UY,UY+22,UZ-1.6,UZ).union(bx(UX+21.5,UX+30.5,UY-.6,UY+6.8,UZ,UZ+3.3)).union(bx(UX+20,UX+32,UY+15.5,UY+22.1,UZ,UZ+3)).union(bx(UX+6,UX+12.8,UY+.4,UY+3.6,UZ,UZ+1.5)).union(bx(UX+39.2,UX+46,UY+.4,UY+3.6,UZ,UZ+1.5)).union(bx(UX+8.2,UX+10.6,UY-1.4,UY+.5,UZ+.3,UZ+1.5)).union(bx(UX+41.4,UX+43.8,UY-1.4,UY+.5,UZ+.3,UZ+1.5))
bat=slab(173.5,263.5,BY0+2,BY0+62,lambda y:zi(y)+.3,lambda y:zi(y)+6.3)
sens=cyl(*FP,28,Zt,Zt+2).union(cyl(*FP,24.9,Zt-17,Zt)).union(cyl(*FP,30,Zt-7,Zt-3.1))
