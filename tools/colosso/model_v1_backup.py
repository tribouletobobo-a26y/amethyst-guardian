# Warden de Ametista — modelo do chefe (unidades em pixels do Minecraft; frente = -Z; pés em y=0)
import random, math
from PIL import Image
S=1.0
TW=TH=256
BONES=[]; B={}
def bone(name,parent,pivot,rot=(0,0,0)):
    b=dict(name=name,parent=parent,pivot=list(pivot),rot=list(rot),cubes=[]); BONES.append(b); B[name]=b; return b
def cube(bn,x,y,z,w,h,d,mat,rot=None,piv=None,faces=None,only=None):
    c=dict(f=[x,y,z],s=[w,h,d],mat=mat,rot=list(rot) if rot else None,
           piv=list(piv) if piv else [x+w/2,y,z+d/2],faces=faces or {},only=only)
    B[bn]['cubes'].append(c); return c
def crystal(bn,cx,y,cz,w,h,rx=0,rz=0,ry=0):
    """prisma de cristal: corpo + ponta brilhante, girando na base"""
    piv=(cx,y,cz); r=(rx,ry,rz); t=max(1,round(h*0.3)); hw=w/2
    cube(bn,cx-hw,y,cz-hw,w,h-t,w,'crystal',r,piv)
    cube(bn,cx-hw*0.55,y+h-t,cz-hw*0.55,w*0.55,t,w*0.55,'tip',r,piv)
def mirror(fn):
    for s in (-1,1): fn(s)

bone('root',None,(0,0,0))
# ---------------- pernas: coxa -> canela -> pé (pernas ficam no root para a cintura poder balançar sem "descolar")
for s,side in ((-1,'r'),(1,'l')):
    bone('leg_'+side,'root',(s*4.5,20,0))
    cube('leg_'+side,s*4.5-3.5,11,-3.5,7,10,7,'stone')
    cube('leg_'+side,s*4.5-4,16,-4,8,3,8,'plate')
    crystal('leg_'+side,s*4.5+s*3.5,15,0,1.6,4,0,s*-35)
    bone('shin_'+side,'leg_'+side,(s*4.5,11,0))
    cube('shin_'+side,s*4.5-3,3,-3,6,8.5,6,'stone')
    cube('shin_'+side,s*4.5-3.4,7,-3.6,6.8,2,1,'plate')
    cube('shin_'+side,s*4.5-1,9,-4.2,2,2,1,'core',(0,0,45),(s*4.5,10,-3.8))
    bone('foot_'+side,'shin_'+side,(s*4.5,3,0))
    cube('foot_'+side,s*4.5-3.5,0,-5.5,7,3,9,'stone_d',faces={'up':'plate'})
    for k in (-2,0,2): cube('foot_'+side,s*4.5+k-0.6,0,-7,1.2,1.4,1.6,'claw')
# ---------------- cintura (quadril) -> peito (coluna em 2 partes)
bone('waist','root',(0,20,0))
cube('waist',-6,19,-4,12,6,8,'stone')
cube('waist',-7,20,-4.5,14,2,9,'plate')
bone('chest','waist',(0,25,0))
cube('chest',-9.5,25,-5.5,19,13,11,'stone',faces={'north':'chest'})
cube('chest',-10,34,-6,20,4,12,'plate')
cube('chest',-6,27,-6.3,12,1.2,1,'plate'); cube('chest',-6,30.5,-6.3,3,1.2,1,'plate'); cube('chest',3,30.5,-6.3,3,1.2,1,'plate')
bone('core','chest',(0,31,-6))
cube('core',-2.5,28.5,-7.2,5,5,1.6,'core',(0,0,45),(0,31,-6.4))
cube('core',-1.5,29.5,-8,3,3,1,'tip',(0,0,45),(0,31,-7.5))
cube('chest',-3.6,27.4,-6.6,7.2,7.2,1,'plate',(0,0,45),(0,31,-6.1),only=('north','east','west','up','down'))
# cristais das costas em 3 grupos (molas independentes)
SPK=[(0,33,4.5,3.6,16,24,0),(-4,32,4.5,3,13,20,22),(4,32,4.5,3,13,20,-22),(-7.5,31,4,2.6,11,12,42),
     (7.5,31,4,2.6,11,12,-42),(-2,28,5.3,2.4,9,45,10),(2,28,5.3,2.4,9,45,-10),(0,24.5,5.3,2,7,60,0),
     (-6,27,5,2,8,38,30),(6,27,5,2,8,38,-30),(-9,35,2,2,7,5,60),(9,35,2,2,7,5,-60)]
bone('spikes_c','chest',(0,30,5)); bone('spikes_r','chest',(-5,31,4.5)); bone('spikes_l','chest',(5,31,4.5))
for (cx,y,cz,w,h,rx,rz) in SPK:
    crystal('spikes_c' if abs(cx)<=2 else ('spikes_r' if cx<0 else 'spikes_l'),cx,y,cz,w,h,rx,rz)
# ---------------- pescoço -> cabeça -> mandíbula / orelhas (com ponta)
bone('neck','chest',(0,36,-1))
cube('neck',-3.5,35,-4.5,7,4,6,'stone_d')
bone('head','neck',(0,38.5,-1.5))
cube('head',-5,38,-6.5,10,9,10,'stone',faces={'north':'face'})
cube('head',-5.5,45,-7,11,2.5,11,'plate')
cube('head',-2,40,-7.4,4,3,1,'core')
bone('jaw','head',(0,40,2))
cube('jaw',-4.5,37,-7,9,3,8.5,'stone_d',faces={'north':'mouth','up':'mouth'})
for k in (-3,-1,1,3): cube('jaw',k-0.4,40,-6.8,0.8,1.4,0.8,'tip')
for s,side in ((-1,'r'),(1,'l')):
    bone('ear_'+side,'head',(s*5,44,-1))
    cube('ear_'+side,s*5+(0 if s>0 else -7),42,-1,7,5,1,'crystal',rot=(0,0,s*-28),piv=(s*5,44,-0.5),faces={'north':'ear','south':'ear'})
    bone('ear_tip_'+side,'ear_'+side,(s*10.5,46.5,-0.5))
    crystal('ear_tip_'+side,s*10.5,46.5,-0.5,1.4,4,0,s*-40)
# ---------------- braço -> antebraço -> mão
for s,side in ((-1,'r'),(1,'l')):
    a='arm_'+side
    bone(a,'chest',(s*10,35,0))
    cube(a,s*10+(-5 if s<0 else -1),23,-3.5,6,13,7,'stone')
    cube(a,s*10+(-7 if s<0 else -2),33,-5,9,5,10,'plate')
    crystal(a,s*14.5,37,0,2.6,8,0,s*-30); crystal(a,s*12,38,-3,2,6,15,s*-15); crystal(a,s*12,38,3,2,6,-15,s*-15)
    f='fore_'+side
    bone(f,a,(s*12.5,24,0))
    cube(f,s*12.5-4,9,-4.5,8,15,9,'stone')
    cube(f,s*12.5-4.5,8,-5,9,4,10,'plate')
    crystal(f,s*12.5+s*4.5,16,0,1.8,5,0,s*-50)
    h='hand_'+side
    bone(h,f,(s*12.5,8.5,0))
    cube(h,s*12.5-4.3,3.5,-4.8,8.6,5,9.6,'stone_d',faces={'down':'plate'})
    for k in (-3,0,3): crystal(h,s*12.5+k*0.9,6.5,-5,1.4,3,-70,0)

# ---------------- pintura procedural ----------------
rnd=random.Random(11)
def hx(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
STONE=[hx('120c1e'),hx('1a1230'),hx('221840'),hx('2b1f4d')]
PLATE=[hx('3a2c5e'),hx('4a3974'),hx('5a478a')]
CR=[hx('5e2fa0'),hx('7c45c8'),hx('9b62e6'),hx('b98cf4'),hx('d6b8ff'),hx('f3e8ff')]
BONEC=[hx('c8b89c'),hx('e3d6c0')]
def noise(w,h,pal): return [[rnd.choice(pal)+(255,) for _ in range(w)] for _ in range(h)]
def paint(mat,w,h):
    g=[[0]*w for _ in range(h)]
    def set_(x,y,c,gl=0):
        if 0<=x<w and 0<=y<h: p[y][x]=c+(255,); g[y][x]=max(g[y][x],gl)
    if mat in ('stone','stone_d','chest','face'):
        p=noise(w,h,STONE[:3] if mat=='stone_d' else STONE)
        # rachaduras luminosas
        n=max(1,(w*h)//90)
        for _ in range(n):
            x,y=rnd.randrange(w),rnd.randrange(h)
            for _ in range(rnd.randint(2,5)):
                set_(x,y,CR[3],210); x+=rnd.choice((-1,0,1)); y+=rnd.choice((-1,1))
        if mat=='chest':
            cx,cy=(w-1)/2,(h-1)/2
            for a in range(8):
                ang=a*math.pi/4+0.2; L=min(w,h)*0.5
                for t in range(2,int(L)):
                    set_(int(round(cx+math.cos(ang)*t)),int(round(cy+math.sin(ang)*t)),CR[4 if t<4 else 3],255 if t<5 else 190)
        if mat=='face':
            cx=(w-1)/2
            for y in range(h):
                set_(int(cx),y,CR[3],200) if y<h-3 and y%2==0 else None
            for t in range(4):
                set_(int(cx)-2-t,2+t//2,CR[4],230); set_(int(cx)+2+t,2+t//2,CR[4],230)
        for x in range(w): set_(x,0,STONE[3]) if mat!='stone_d' else None
    elif mat=='plate':
        p=noise(w,h,PLATE)
        for x in range(w): set_(x,0,hx('7a68a8')); set_(x,h-1,hx('2a2044'))
        for y in range(h): set_(0,y,hx('6a5898')); set_(w-1,y,hx('2a2044'))
        for x in range(2,w-2,5): set_(x,h//2,CR[2],120)
    elif mat=='crystal':
        p=[[None]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                i=1+int((1-y/max(1,h-1))*2.5)+(1 if (x+y)%4==0 else 0)-(1 if x==w-1 else 0)
                p[y][x]=CR[max(0,min(5,i))]+(255,); g[y][x]=80+int(60*(1-y/max(1,h)))
    elif mat=='tip':
        p=[[CR[4 if (x+y)%3 else 5]+(255,) for x in range(w)] for y in range(h)]; g=[[230]*w for _ in range(h)]
    elif mat=='core':
        p=[[None]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                d=abs(x-(w-1)/2)/max(1,w/2)+abs(y-(h-1)/2)/max(1,h/2)
                p[y][x]=CR[5 if d<0.5 else 4 if d<0.9 else 3]+(255,); g[y][x]=255
    elif mat=='ear':
        p=[[(0,0,0,0)]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                tooth=[0,1,2,1][x%4]
                if y<tooth: continue
                i=2+int(y/h*2)+(1 if (x-y)%5==0 else 0)
                p[y][x]=CR[max(0,min(5,i))]+(255,); g[y][x]=150
    elif mat=='mouth':
        p=noise(w,h,[hx('2a0f3a'),hx('3b1450')])
        for x in range(w): set_(x,0,CR[3],200)
    elif mat=='claw':
        p=noise(w,h,BONEC)
    else: raise ValueError(mat)
    return p,g

tex=Image.new('RGBA',(TW,TH),(0,0,0,0)); glow=Image.new('RGBA',(TW,TH),(0,0,0,0))
reqs=[]
def fsize(name,s):
    w,h,d=s
    a,b={'north':(w,h),'south':(w,h),'east':(d,h),'west':(d,h),'up':(w,d),'down':(w,d)}[name]
    return max(1,math.ceil(a-1e-6)),max(1,math.ceil(b-1e-6))
for b in BONES:
    for c in b['cubes']:
        c['uv']={}
        for fn in ('north','south','east','west','up','down'):
            if c['only'] and fn not in c['only']: continue
            mat=c['faces'].get(fn)
            if mat is None:
                mat=c['mat']
                if mat in ('chest','face','ear','mouth'): mat='stone'
            if c['mat']=='ear' or (mat=='ear' and fn not in ('north','south')): pass
            w,h=fsize(fn,c['s']); reqs.append((h,w,len(reqs),mat,c,fn))
x=y=row=0
for h,w,_,mat,c,fn in sorted(reqs,key=lambda r:(-r[0],-r[1],r[2])):
    if x+w>TW: x=0;y+=row+1;row=0
    row=max(row,h); assert y+h<=TH,'textura cheia'
    p,g=paint(mat,w,h)
    for j in range(h):
        for i in range(w):
            tex.putpixel((x+i,y+j),p[j][i])
            if g[j][i] and p[j][i][3]: glow.putpixel((x+i,y+j),p[j][i][:3]+(min(255,g[j][i]),))
    c['uv'][fn]=(x,y,w,h); x+=w+1
