# Modelo do Guardiao de Ametista v3 (coordenadas no padrao do Blockbench: frente = -Z)
import random, math
from PIL import Image

S=0.6          # escala final em relacao as unidades de design
TW=TH=256
BONES=[]; B={}
def bone(name,parent,pivot,rot=(0,0,0)):
    b=dict(name=name,parent=parent,pivot=list(pivot),rot=list(rot),cubes=[]); BONES.append(b); B[name]=b; return b
def cube(bn,x,y,z,w,h,d,mat,rot=None,piv=None,faces=None,only=None):
    c=dict(f=[x,y,z],s=[w,h,d],mat=mat,rot=list(rot) if rot else None,
           piv=list(piv) if piv else [x+w/2,y,z+d/2],faces=faces or {},only=only)
    B[bn]['cubes'].append(c); return c

def crystal(bn,cx,y,cz,w,h,rx=0,rz=0,mat='crystal'):
    """prisma de cristal com ponta em degrau"""
    piv=(cx,y,cz); r=(rx,0,rz); t=max(1,round(h*0.28)); hw=w/2
    cube(bn,cx-hw,y,cz-hw,w,h-t,w,mat,r,piv)
    cube(bn,cx-hw*0.6,y+h-t,cz-hw*0.6,w*0.6,t,w*0.6,'tip',r,piv)

bone('root',None,(0,0,0))
bone('body','root',(0,10,1))
bone('head','body',(0,15,-4))

# ---------- tronco ----------
cube('body',-4,6,-5,8,7,11,'skin',faces={'down':'skin_d'})
cube('body',-3.5,13,-3,7,1,8,'armor')                 # placa das costas
for s in (-1,1):
    cube('body',s*4-0.5,9,-3,1,4,8,'armor')           # placas laterais
    cube('body',s*4.3-0.5,8,-1,1,2,3,'armor_d')
    cube('body',s*4.6-0.5,11.5,-5.6,1,2,6,'trim')     # alca luminosa
# peitoral e gema
cube('body',-4.5,7,-6,9,6,1.5,'armor')
cube('body',-5,11.5,-6.3,10,2,2,'armor_d')
cube('body',-2.5,6.5,-6.6,5,5,1,'armor_d',(0,0,45),(0,9,-6))
bone('gem','body',(0,9,-7))
cube('gem',-1.75,7.25,-7.2,3.5,3.5,1,'gem',(0,0,45),(0,9,-6.7))
cube('gem',-0.75,8.25,-7.7,1.5,1.5,0.6,'glow',(0,0,45),(0,9,-7.4))
# pescoco
cube('body',-2.5,11,-5.5,5,5,4,'skin')
cube('body',-3,12.5,-5.8,6,1.5,4.6,'armor')
# cristais das costas
crystal('body',0,13.5,3,2.2,7,-18,0)
crystal('body',-2,13,2,1.6,5,-12,24)
crystal('body',2,13,2,1.6,5,-12,-24)
crystal('body',0,13.5,0,1.6,4,-8,0)
crystal('body',1,12.5,5,1.4,4,-40,-14)
crystal('body',-1.5,12.5,5,1.4,3.5,-40,14)

# ---------- cabeca ----------
HX0,HY0,HZ0=-5.5,15,-10
cube('head',-5.5,15,-10,11,9,9,'skin',faces={'north':'face','down':'skin_d'})
cube('head',-5.7,23,-10.2,11.4,1.5,4,'skin_d')                  # testa
cube('head',-2.5,15.5,-12,5,2.6,2,'snout',faces={'north':'snout_front'})
cube('head',-4.5,14.3,-9.6,9,0.9,7,'skin_d')                    # queixo
# crista
crystal('head',0,23,-7,3.2,10,-12,0)
crystal('head',0,24,-9.3,2.2,4.5,22,0)
crystal('head',-3,23.5,-6.5,2.4,7.5,-14,20)
crystal('head',3,23.5,-6.5,2.4,7.5,-14,-20)
crystal('head',-4.8,22.5,-4.5,1.8,5.5,-22,42)
crystal('head',4.8,22.5,-4.5,1.8,5.5,-22,-42)
crystal('head',0,23,-3.5,2.4,6.5,-38,0)
crystal('head',-2.2,21,-2,1.6,5,-58,14)
crystal('head',2.2,21,-2,1.6,5,-58,-14)
# barbatanas laterais (orelhas de cristal)
for side,n in ((1,'ear_r'),(-1,'ear_l')):
    bone(n,'head',(side*5.5,19,-4))
    for (dy,ln,ang,z,h) in ((1.5,7,38,-4.6,3.2),(-0.8,8,14,-4.0,3.4)):
        piv=(side*5.3,19+dy,z+0.5); x=5.3 if side>0 else -5.3-ln
        cube(n,x,19+dy-h/2,z,ln,h,1,'fin_r' if side>0 else 'fin_l',(0,side*-38,side*ang),piv)

# olhos e expressoes (as variantes ficam escondidas DENTRO da cabeca)
for side,n in ((1,'r'),(-1,'l')):
    x = 1.5 if side>0 else -5.0
    bone('eye_'+n,'head',(x+1.75,19.75,-10))
    cube('eye_'+n,x,17.5,-10.15,3.5,4.5,0.6,'skin',faces={'north':'eye_'+n})
    for kind in ('closed','happy','fierce'):
        bone(f'eye_{kind}_{n}','head',(x+1.75,19.75,-10))
        cube(f'eye_{kind}_{n}',x,17.5,-9.6,3.5,4.5,0.4,'skin',faces={'north':f'{kind}_{n}'})
bone('mouth_open','head',(0,16,-12))
cube('mouth_open',-1.5,15.6,-11.6,3,1.4,0.4,'mouth')
# orbe de carga (escondida dentro da cabeca)
bone('charge','head',(0,18,-6))
cube('charge',-1,17,-7,2,2,2,'glow')
cube('charge',-1.4,16.6,-6.4,2.8,2.8,0.8,'gem',(0,0,45),(0,18,-6))

# ---------- cauda enrolada ----------
bone('tail1','body',(0,9,6))
cube('tail1',-2,7.5,5.5,4,3.5,5,'skin')
cube('tail1',-1,11,6.5,2,1,3,'armor')
bone('tail2','tail1',(0,9,10),(28,0,0))
cube('tail2',-1.5,7.8,9.8,3,2.8,5,'skin')
crystal('tail2',0,10.4,12,1.2,2.5,-20,0)
bone('tail3','tail2',(0,9,14.5),(42,0,0))
cube('tail3',-1,8.2,14.2,2,2,4.5,'skin_d')
bone('tail_gem','tail3',(0,9.2,20),(-35,0,0))
cube('tail_gem',-2.5,6.7,18,5,5,4,'crystal')
cube('tail_gem',-2,6.2,18.3,4,6,3.4,'tip',(45,0,0),(0,9.2,20))
cube('tail_gem',-3,7.2,18.5,6,4,3,'crystal',(0,0,45),(0,9.2,20))
cube('tail_gem',-1.2,8,21.6,2.4,2.4,1.4,'tip',(0,0,45),(0,9.2,22))

# ---------- pernas ----------
for n,x,z in (('leg_fr',1.4,-5),('leg_fl',-4.4,-5),('leg_hr',1.6,2.8),('leg_hl',-4.6,2.8)):
    bone(n,'root',(x+1.5,7.5,z+1.5))
    front='f' in n.split('_')[1]
    cube(n,x-0.2,4.5,z-0.2,3.4,4,3.4,'skin')
    cube(n,x,1.5,z,3,3.5,3,'skin')
    cube(n,x-0.15,0,z-0.55,3.3,1.7,3.6,'claw')
    for i in range(3):
        cube(n,x+0.05+i*1.05,0,z-1.05,0.8,1,0.5,'claw')
    if front: cube(n,x+1,3.2,z-0.4,1,2,0.3,'trim')

# ---------- asas ----------
for side,n in ((1,'r'),(-1,'l')):
    def X(a,w): return a if side>0 else -a-w
    bone('wing_'+n,'body',(side*3.5,13,0),(0,side*-12,side*30))
    cube('wing_'+n,X(3.5,8),12.4,-0.8,8,1.4,1.4,'armor')
    cube('wing_'+n,X(3.5,8),13,0.4,8,0.06,8,'blank',faces={'up':'mem1_'+n},only=('up',))
    cube('wing_'+n,X(3.5,8),13,0.4,8,0.06,8,'blank',(180,0,0),(side*7.5,13.03,4.4),faces={'up':'mem1_'+n+'F'},only=('up',))
    crystal('wing_'+n,side*11.5,13.4,-0.1,1.4,3.5,0,side*-40)
    bone('wing_tip_'+n,'wing_'+n,(side*11.5,13,0),(0,side*-18,side*-10))
    cube('wing_tip_'+n,X(11.5,8),12.55,-0.6,8,1,1,'armor_d')
    cube('wing_tip_'+n,X(11.5,10),13,0.2,10,0.06,9,'blank',faces={'up':'mem2_'+n},only=('up',))
    cube('wing_tip_'+n,X(11.5,10),13,0.2,10,0.06,9,'blank',(180,0,0),(side*16.5,13.03,4.7),faces={'up':'mem2_'+n+'F'},only=('up',))
    crystal('wing_tip_'+n,side*19.3,12.8,-0.1,1.1,3,0,side*-75)

# ---------------- TEXTURA ----------------
rnd=random.Random(7)
def hx(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
SKIN=[hx(c) for c in ('b3a2bf','bbaac7','c4b3cf','ab99b8','cdbdd8')]
SKIND=[hx(c) for c in ('8c7a9c','94829f','857295','9b8aa9')]
ARM=[hx(c) for c in ('5d4678','664e83','56406f','70568f')]
ARMD=[hx(c) for c in ('43325a','4b3964','3b2c50')]
CLAW=[hx(c) for c in ('3d2f4e','473759','35283f')]
CR=[hx(c) for c in ('6a25c4','8235da','9b4bee','b672fb','d4a6ff','f1dcff')]

def noise(w,h,pal):
    return [[rnd.choice(pal)+(255,) for x in range(w)] for y in range(h)]

def paint(mat,w,h):
    p=None
    def set_(x,y,c,a=255):
        if 0<=x<w and 0<=y<h: p[y][x]=tuple(c)+(a,)
    g=[[0]*w for _ in range(h)]   # glow alpha
    if mat in ('skin','snout'):
        p=noise(w,h,SKIN)
        if h>3:
            for x in range(w): p[h-1][x]=rnd.choice(SKIND)+(255,)
    elif mat=='skin_d': p=noise(w,h,SKIND)
    elif mat in ('armor','armor_d'):
        base=ARM if mat=='armor' else ARMD; p=noise(w,h,base)
        for x in range(w): set_(x,0,hx('8a6bae'))
        if h>2:
            for x in range(w): set_(x,h-1,hx('36274a'))
        if mat=='armor' and h>=4 and w>=4:
            for x in range(1,w-1):
                y=h//2+(1 if x%4>1 else 0); set_(x,y,hx('b56cff')); g[y][x]=150
    elif mat=='trim':
        p=noise(w,h,ARM)
        y=h//2
        for x in range(w): set_(x,y,hx('c47dff')); g[y][x]=200
    elif mat=='claw': p=noise(w,h,CLAW)
    elif mat in ('crystal','tip'):
        p=noise(w,h,CR[1:3]); shift=rnd.randrange(5)
        for y in range(h):
            for x in range(w):
                band=((x*2+y+shift)//3)%4
                i=[1,2,3,2][band]
                if mat=='tip': i+=1
                if y<h*0.22: i+=1
                if y>h*0.8 and mat=='crystal': i-=1
                i=max(0,min(5,i))
                if rnd.random()<0.07: i=min(5,i+1)
                p[y][x]=CR[i]+(255,); g[y][x]=60+i*22
        if w>2 and h>2:
            set_(1,1,CR[5]); g[1][1]=255
    elif mat=='gem':
        p=noise(w,h,CR[3:4])
        for y in range(h):
            for x in range(w):
                d=abs(x-(w-1)/2)+abs(y-(h-1)/2); i=max(1,min(5,5-int(d)))
                p[y][x]=CR[i]+(255,); g[y][x]=255
    elif mat=='glow':
        p=[[CR[5]+(255,)]*w for _ in range(h)]; g=[[255]*w for _ in range(h)]
    elif mat=='mouth':
        p=noise(w,h,[hx('32184a')])
        for x in range(w): set_(x,h-1,hx('c26be0'))
    elif mat=='blank': p=[[(0,0,0,0)]*w for _ in range(h)]
    elif mat.startswith('fin'):
        p=[[(0,0,0,0)]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                o = x/(max(1,w-1)); o = o if mat=='fin_r' else 1-o   # 0 na raiz, 1 na ponta
                edge=abs(y-(h-1)/2)/max(1,(h-1)/2)
                if o>0.86 and edge>0.6: continue
                i=1+int(o*3.4)+(1 if y==0 else 0)-(1 if y==h-1 else 0)
                if (x+y)%4==0: i+=1
                i=max(0,min(5,i)); p[y][x]=CR[i]+(255,); g[y][x]=40+int(o*110)
    elif mat=='face':
        p=noise(w,h,SKIN)
        for x in range(w):
            p[h-1][x]=rnd.choice(SKIND)+(255,)
        for x in (1,2,w-3,w-2): set_(x,h-2,hx('b48ad0'))  # bochechas
    elif mat=='snout_front':
        p=noise(w,h,SKIN[1:3])
        set_(1,0,hx('5a4670')); set_(w-2,0,hx('5a4670'))       # narinas
        for x in range(1,w-1): set_(x,h-1,hx('7d6890'))       # boca
    elif mat[:3] in ('eye','clo','hap','fie'):
        kind,side=mat.rsplit('_',1)
        dark=hx('24123a'); p=noise(w,h,SKIN[1:3])
        inner = (lambda x: x) if side=='l' else (lambda x: w-1-x)   # x contado do lado de fora
        if kind=='eye':
            for y in range(h):
                for x in range(w): p[y][x]=dark+(255,)
            for y in range(1,h):
                for x in range(w):
                    ox=inner(x)
                    if ox==0: continue
                    t=(y-1)/max(1,h-2)
                    col=CR[1] if t<0.3 else CR[2] if t<0.55 else CR[3] if t<0.8 else CR[4]
                    p[y][x]=col+(255,); g[y][x]=255
            for x,y in ((w//2,1),(w//2,2)): 
                for yy in range(y,h-1):
                    if yy>=2: set_(x,yy,CR[4] if yy<h-2 else CR[5]); g[yy][x]=255
            set_(1 if side=='r' else w-3,1,(255,255,255)); set_(1 if side=='r' else w-3,2,(255,255,255))
            g[1][1 if side=='r' else w-3]=255
        elif kind=='closed':
            for x in range(w): set_(x,h//2+1,dark)
            set_(inner(0),h//2,dark)
        elif kind=='happy':
            for x in range(w):
                d=abs(x-(w-1)/2); set_(x, h//2 - 1 + int(round(d*0.9)), dark)
        else:  # bravo
            for y in range(h):
                for x in range(w):
                    lid=1+ (inner(x)*2)//max(1,w-1)
                    if y>=lid:
                        if y==lid: p[y][x]=dark+(255,)
                        else: p[y][x]=(CR[3] if y<h-1 else CR[4])+(255,); g[y][x]=255
    elif mat.startswith('mem'):
        p=[[(0,0,0,0)]*w for _ in range(h)]
        seg,side=mat.split('_'); first=seg=='mem1'
        for y in range(h):
            for x in range(w):
                o = x if side=='r' else w-1-x   # distancia da raiz
                o/=max(1,w-1)
                # borda recortada em pontas de cristal
                tooth=[0,1,2,1][(x+(0 if first else 2))%4]
                lim = h-1-tooth if first else (h-1)*(1-o*o*0.85)-tooth
                if y>lim: continue
                i=1+int((y/max(1,h-1))*3)+(1 if (x+y)%5==0 else 0)
                if y>=lim-1: i+=1
                if y==0: c=hx('5d4678'); a=255; gl=0
                elif (x-y//3)%4==0: c=CR[0]; a=255; gl=60
                else: c=CR[max(0,min(5,i))]; a=255; gl=45+int(30*y/h)
                p[y][x]=c+(a,); g[y][x]=gl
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
                if mat in ('fin_r','fin_l') and fn not in ('north','south'): mat='tip'
            w,h=fsize(fn,c['s']); reqs.append((h,w,len(reqs),mat,c,fn))
x=y=row=0
for h,w,_,mat,c,fn in sorted(reqs,key=lambda r:(-r[0],-r[1],r[2])):
    if x+w>TW: x=0;y+=row+1;row=0
    row=max(row,h); assert y+h<=TH,'textura cheia'
    flip=mat.endswith('F'); p,g=paint(mat[:-1] if flip else mat,w,h)
    if flip: p=p[::-1]; g=g[::-1]
    for j in range(h):
        for i in range(w):
            tex.putpixel((x+i,y+j),p[j][i])
            if g[j][i] and p[j][i][3]: glow.putpixel((x+i,y+j),p[j][i][:3]+(min(255,g[j][i]),))
    c['uv'][fn]=(x,y,w,h); x+=w+1
