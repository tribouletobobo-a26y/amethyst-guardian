import numpy as np, math, os, json
from PIL import Image
R='/home/claude/w/src/main/resources/assets/amethystguardian'
rng=np.random.RandomState(21)
def cl(v): return max(0,min(255,int(v)))
def lerp(a,b,t): return tuple(cl(a[i]+(b[i]-a[i])*t) for i in range(3))
def ramp(cols,t):
    t=max(0,min(.9999,t))*(len(cols)-1); i=int(t); f=t-i
    return lerp(cols[i],cols[i+1],f)
def br(c,k): return tuple(cl(v*k) for v in c)

SETS={
 'amethyst':dict(cols=[(190,140,255),(146,88,222),(104,56,176),(66,32,118)],trim=(232,220,252),dark=(34,20,62),gem=(236,190,255),gem2=(170,100,240),style='facet'),
 'prismatic':dict(cols=[(255,246,254),(248,200,238),(222,164,236),(160,206,246)],trim=(255,214,112),dark=(120,76,140),gem=(130,240,255),gem2=(70,190,230),style='pearl'),
 'abyssal':dict(cols=[(96,66,146),(60,38,104),(36,22,70),(18,10,38)],trim=(158,152,182),dark=(8,4,18),gem=(214,120,255),gem2=(150,60,230),style='crack'),
}
def new(): return np.zeros((32,64,4),np.uint8)
def put(a,x,y,c): 
    if 0<=x<64 and 0<=y<32: a[y,x]=(*c,255)

def panel(a,x0,y0,w,h,S,gx=0,k=1.0,seed=0):
    cols=S['cols']
    for ly in range(h):
        for lx in range(w):
            t=(ly/max(1,h-1))*0.8+0.1
            if S['style']=='pearl': t=0.15+0.5*((lx+gx)%16/15.0)*0.8+ (ly/max(1,h-1))*0.15
            c=ramp(cols,t)
            st=S['style']
            if st=='facet':
                d=(lx+ly+seed)%8
                if d<2: c=br(c,1.16)
                elif d>5: c=br(c,0.86)
                if (lx-ly+seed)%11==0: c=br(c,0.8)
            elif st=='pearl':
                if (lx*2+ly+seed)%9==0: c=lerp(c,(255,255,255),0.45)
                if ly%4==3: c=br(c,0.9)
            else:
                if (lx*3+ly*2+seed)%13==0: c=lerp(c,S['gem2'],0.75)       # veios brilhantes
                if (lx+ly*5+seed)%17==0: c=br(c,1.25)
            n=rng.randint(-4,5); c=tuple(cl(v+n) for v in c)
            put(a,x0+lx,y0+ly,br(c,k))
    # chanfro
    for lx in range(w):
        put(a,x0+lx,y0,lerp(a[y0,x0+lx,:3],(255,255,255),0.28))
        put(a,x0+lx,y0+h-1,br(tuple(a[y0+h-1,x0+lx,:3]),0.62))
    for ly in range(h):
        put(a,x0,y0+ly,lerp(a[y0+ly,x0,:3],(255,255,255),0.16))
        put(a,x0+w-1,y0+ly,br(tuple(a[y0+ly,x0+w-1,:3]),0.7))
def band(a,x0,x1,y,col,thick=1,dark=None):
    for t in range(thick):
        for x in range(x0,x1): put(a,x,y+t,col)
    if dark:
        for x in range(x0,x1): put(a,x,y+thick,dark)
def rivets(a,x0,y0,w,h,col):
    for (x,y) in((x0+1,y0+1),(x0+w-2,y0+1),(x0+1,y0+h-2),(x0+w-2,y0+h-2)): put(a,x,y,col)
def gem(a,cx,cy,S):
    g,g2=S['gem'],S['gem2']
    for (dx,dy,c) in((0,-1,lerp(g,(255,255,255),.6)),(-1,0,g),(0,0,lerp(g,(255,255,255),.8)),(1,0,g2),(0,1,g2),(1,1,br(g2,.7)),(-1,1,g2),(1,-1,g)):
        put(a,cx+dx,cy+dy,c)
    for (dx,dy) in((0,-2),(-2,0),(2,0),(0,2)): put(a,cx+dx,cy+dy,S['dark'])
def limb(a,x0,y0,S,gx):
    # cada limb (4 faces de 4 de largura): lados e frente
    for (fx,fy,fw,fh) in((x0,y0+4,4,12),(x0+4,y0+4,4,12),(x0+8,y0+4,4,12),(x0+12,y0+4,4,12)):
        panel(a,fx,fy,fw,fh,S,gx)
def layer1(S):
    a=new(); trim=S['trim']; dark=S['dark']
    # ---- capacete: topo, laterais e traseira cheias; frente só testeira + bochechas (rosto livre)
    panel(a,8,0,8,8,S,0); panel(a,16,0,8,8,S,8)
    panel(a,0,8,8,6,S,0); panel(a,16,8,8,6,S,4); panel(a,24,8,8,7,S,2)
    panel(a,8,8,8,3,S,3)                                      # testeira
    for ly in (11,12):                                         # protetores de bochecha
        panel(a,8,ly,2,1,S,3); panel(a,14,ly,2,1,S,3)
    band(a,8,16,10,trim,1,dark)
    band(a,0,8,13,trim,1); band(a,24,32,14,trim,1)
    gem(a,11,9,S); put(a,12,9,S['gem'])
    for x in (9,14): put(a,x,8,trim)
    # ---- tronco (16..39,16..31)
    panel(a,20,16,8,4,S,0); panel(a,28,16,8,4,S,2)
    panel(a,20,20,8,12,S,0,1.0,1); panel(a,16,20,4,12,S,3,.82); panel(a,28,20,4,12,S,5,.82); panel(a,32,20,8,12,S,7,.88,3)
    for y in (24,28): band(a,20,28,y,trim,1,dark)                # placas segmentadas
    band(a,20,28,31,dark,1)
    for x in (20,27):
        for y in range(20,32): put(a,x,y,br(tuple(a[y,x,:3]),0.85))
    rivets(a,20,20,8,4,trim); rivets(a,20,25,8,3,trim)
    gem(a,23,22,S); put(a,24,22,S['gem'])
    for x in (21,26): put(a,x,22,dark)
    for y in range(32-8,32): put(a,31,y,dark)
    # coluna nas costas
    for y in range(20,32): put(a,35,y,trim); put(a,36,y,br(trim,.75))
    gem(a,36,24,S)
    # ---- braço (40..55)
    panel(a,44,16,4,4,S,1); panel(a,48,16,4,4,S,3)
    for (fx,gx) in((40,0),(44,2),(48,4),(52,6)):
        panel(a,fx,20,4,12,S,gx)
        band(a,fx,fx+4,20,trim,2); band(a,fx,fx+4,22,dark,1)    # ombreira
        band(a,fx,fx+4,26,trim,1,dark)                           # cotovelo
        band(a,fx,fx+4,30,trim,1)                                # punho
    gem(a,46,24,S)
    # ---- botas: só os 6 pixels de baixo das pernas
    for (fx,gx) in((0,0),(4,2),(8,4),(12,6)):
        panel(a,fx,26,4,6,S,gx,1.0,5)
        band(a,fx,fx+4,26,trim,1,dark)
        band(a,fx,fx+4,31,dark,1)
    panel(a,4,16,4,4,S,0); panel(a,8,16,4,4,S,2)
    for (x,y) in((5,28),(10,28)): put(a,x,y,S['gem'])
    gem(a,6,28,S)
    return a
def layer2(S):
    a=new(); trim=S['trim']; dark=S['dark']
    # cintura/saia (corpo, 5 linhas de baixo)
    for (fx,fw,gx,k) in((20,8,0,1.0),(16,4,3,.82),(28,4,5,.82),(32,8,7,.9)):
        panel(a,fx,27,fw,5,S,gx,k)
    panel(a,20,16,8,4,S,0); panel(a,28,16,8,4,S,2)
    band(a,16,40,27,trim,1,dark)
    gem(a,23,29,S); put(a,24,29,S['gem'])
    for x in range(20,28,2): put(a,x,31,dark)
    for x in range(32,40,2): put(a,x,31,dark)
    # pernas completas
    panel(a,4,16,4,4,S,0); panel(a,8,16,4,4,S,2)
    for (fx,gx) in((0,0),(4,2),(8,4),(12,6)):
        panel(a,fx,20,4,12,S,gx)
        band(a,fx,fx+4,20,trim,1,dark)       # topo da coxa
        band(a,fx,fx+4,24,trim,1)             # joelheira
        for x in (fx+1,fx+2): put(a,x,26,S['gem2'])
        band(a,fx,fx+4,28,dark,1)
    gem(a,5,25,S)
    for y in range(20,32): put(a,0,y,br(tuple(a[y,0,:3]),0.8))
    return a
def save(a,p): Image.fromarray(a,'RGBA').save(p)
def run():
    os.makedirs(R+'/textures/entity/equipment/humanoid',exist_ok=True); os.makedirs(R+'/textures/entity/equipment/humanoid_leggings',exist_ok=True)
    for n,S in SETS.items():
        save(layer1(S),R+f'/textures/entity/equipment/humanoid/{n}.png')
        save(layer2(S),R+f'/textures/entity/equipment/humanoid_leggings/{n}.png')
def facets_tex():
    # textura das peças 3D (cubos): chanfro + facetas, colorida pelas cores de vértice
    t=np.zeros((16,16,4),np.uint8)
    for y in range(16):
        for x in range(16):
            v=232
            if x+y<15: v+=10
            else: v-=18
            if abs(x-y)<=0: v-=26
            if x==0 or y==0: v=255
            elif x==15 or y==15: v=140
            elif x==1 or y==1: v=246
            elif x==14 or y==14: v=190
            v+=rng.randint(-5,6)
            t[y,x]=(cl(v),cl(v),cl(v),255)
    save(t,R+'/textures/entity/armor_solid.png')
if __name__=='__main__':
    run(); facets_tex()
    names=[]
    sheet=Image.new('RGBA',(64*3*2+16,32*2+8),(60,60,72,255))
    for i,n in enumerate(SETS):
        for j,d in enumerate(('humanoid','humanoid_leggings')):
            im=Image.open(R+f'/textures/entity/equipment/{d}/{n}.png')
            sheet.alpha_composite(im,(4+(i*2+j)*68,4)) if False else None
    sheet=Image.new('RGBA',(3*68+4,2*36+4),(60,60,72,255))
    for i,n in enumerate(SETS):
        for j,d in enumerate(('humanoid','humanoid_leggings')):
            sheet.alpha_composite(Image.open(R+f'/textures/entity/equipment/{d}/{n}.png'),(4+i*68,4+j*36))
    sheet.resize((sheet.width*4,sheet.height*4),Image.NEAREST).save('/home/claude/gen/armor_tex_preview.png')
