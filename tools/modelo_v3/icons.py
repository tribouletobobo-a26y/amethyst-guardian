"""Gerador de ícones 16x16 com textura (sombreamento 3D, facetas, ruído e brilho).
Saída: PNGs em textures/gui/skill e src/.../client/GuardianIcons.java (pixels ARGB embutidos)."""
import numpy as np, math, os
from PIL import Image
N=16; SS=8; M=N*SS            # 16px, supersample 8
yy,xx=np.mgrid[0:M,0:M]; X=(xx+.5)/SS; Y=(yy+.5)/SS
def hashn(ix,iy,seed):
    h=(ix*374761393+iy*668265263+seed*2147483647)&0xFFFFFFFF
    h=(h^(h>>13))*1274126177&0xFFFFFFFF
    return ((h^(h>>16))&255)/255.0
def noise(seed):
    return np.vectorize(lambda a,b:hashn(a,b,seed))(np.floor(X*2).astype(int),np.floor(Y*2).astype(int))
NZ=noise(7)
# ---- primitivas: retornam (mascara, altura)
def diamond(cx,cy,rx,ry,tilt=0):
    c,s=math.cos(tilt),math.sin(tilt)
    dx=(X-cx)*c+(Y-cy)*s; dy=-(X-cx)*s+(Y-cy)*c
    t=np.abs(dx)/rx+np.abs(dy)/ry
    return t<=1, np.clip(1-t,0,1)*0.9+0.05, (np.sign(dx)/rx*c-np.sign(dy)/ry*s, np.sign(dx)/rx*s+np.sign(dy)/ry*c)
def ball(cx,cy,r):
    d=np.hypot(X-cx,Y-cy)/r; m=d<=1
    return m, np.sqrt(np.clip(1-d*d,0,1)), None
def ring(cx,cy,r0,r1):
    d=np.hypot(X-cx,Y-cy); mid=(r0+r1)/2; w=(r1-r0)/2
    t=np.abs(d-mid)/w; m=t<=1
    return m, np.sqrt(np.clip(1-t*t,0,1)), None
def poly(pts,bevel=1.6):
    from matplotlib.path import Path
    P=Path(pts); m=P.contains_points(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape)
    # distancia ao contorno (aprox) -> altura chanfrada
    d=np.full(X.shape,9.0)
    n=len(pts)
    for i in range(n):
        (x0,y0),(x1,y1)=pts[i],pts[(i+1)%n]
        vx,vy=x1-x0,y1-y0; L=vx*vx+vy*vy
        t=np.clip(((X-x0)*vx+(Y-y0)*vy)/L,0,1)
        d=np.minimum(d,np.hypot(X-(x0+t*vx),Y-(y0+t*vy)))
    return m, np.clip(d/bevel,0,1)**0.7, None
def rect(x0,y0,x1,y1,bevel=1.0):
    return poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],bevel)
# ---- composição
def mix(a,b,f): return tuple(a[i]+(b[i]-a[i])*f for i in range(3))
def shade(base,l,spec):
    dark=mix(base,(10,5,25),.78); mid=base; hi=mix(base,(255,255,255),.62)
    if l<.5: c=mix(dark,mid,l/.5)
    else: c=mix(mid,hi,(l-.5)/.5)
    return mix(c,(255,255,255),min(1,spec))
def compose(objs,seed=1):
    H=np.zeros((M,M)); ID=np.full((M,M),-1); NRM=np.zeros((M,M,2))
    for k,(fn,base,lift) in enumerate(objs):
        m,h,facet=fn; h=h*(1-0.0)+lift
        upd=m&(h>=H-1e-9)|(m&(ID<0))
        H=np.where(upd,h,H); ID=np.where(upd,k,ID)
        if facet is not None:
            NRM[...,0]=np.where(upd,facet[0],NRM[...,0]); NRM[...,1]=np.where(upd,facet[1],NRM[...,1])
        else:
            NRM[...,0]=np.where(upd,0,NRM[...,0]); NRM[...,1]=np.where(upd,0,NRM[...,1])
    gy,gx=np.gradient(H)
    nx=-(gx*SS*1.15)-NRM[...,0]*.55; ny=-(gy*SS*1.15)-NRM[...,1]*.55; nz=np.ones_like(H)*.8
    ln=np.sqrt(nx**2+ny**2+nz**2); nx/=ln;ny/=ln;nz/=ln
    L=np.array([-.55,-.7,.62]); L/=np.linalg.norm(L)
    lam=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    spec=np.clip(nx*(-.3)+ny*(-.5)+nz*.8,0,1)**18*.9
    out=np.zeros((M,M,4))
    for k,(fn,base,lift) in enumerate(objs):
        sel=(ID==k)
        # textura: ruido fino + veios
        tex=(NZ-.5)*.16+((np.sin((X*1.7+Y*2.3)*3.1)>0.82)*.07)
        l=np.clip(.30+lam*.70+tex,0,1)
        for ch in range(3):
            vals=np.vectorize(lambda a,b,c:0)(0,0,0) if False else None
        rgb=np.zeros((M,M,3))
        # vetorizado: 3 interpolações
        base=np.array(base,float); dark=base*.22+np.array([10,5,25])*.78*0+np.array([8,4,20])*.0
        dark=base*(1-.78)+np.array([10,5,25])*.78; hi=base*(1-.62)+255*.62
        lo=np.clip(l/.5,0,1)[...,None]; up=np.clip((l-.5)/.5,0,1)[...,None]
        c=np.where((l<.5)[...,None],dark+(base-dark)*lo,base+(hi-base)*up)
        c=c+(255-c)*np.clip(spec,0,1)[...,None]
        out[...,:3]=np.where(sel[...,None],c,out[...,:3]); out[...,3]=np.where(sel,1,out[...,3])
    # reduz para 16x16
    img=np.zeros((N,N,4))
    for j in range(N):
        for i in range(N):
            blk=out[j*SS:(j+1)*SS,i*SS:(i+1)*SS]; a=blk[...,3]
            cov=a.mean()
            if cov>=.5:
                rgb=(blk[...,:3]*a[...,None]).sum((0,1))/a.sum()
                img[j,i,:3]=rgb; img[j,i,3]=255
    # contorno escuro
    res=img.copy()
    for j in range(N):
        for i in range(N):
            if img[j,i,3]>0:
                edge=any(not(0<=j+dj<N and 0<=i+di<N) or img[j+dj,i+di,3]==0 for di,dj in((1,0),(-1,0),(0,1),(0,-1)))
                if edge: res[j,i,:3]=img[j,i,:3]*.38
    return res.astype(np.uint8)
def P(h): return ((h>>16)&255,(h>>8)&255,h&255)
# ---- ícones
def nova(b):
    o=[(ring(8,8,3.6,5.6),P(b),0.0)]
    for a in range(8):
        t=a*math.pi/4+math.pi/8
        o.append((diamond(8+math.cos(t)*5.9,8+math.sin(t)*5.9,1.9,2.9,t+math.pi/2),mix(P(b),(255,255,255),.25),.3))
    o.append((ball(8,8,3.6),mix(P(b),(255,255,255),.35),.25))
    return o
def burst(b):
    o=[]
    for i,(cx,cy) in enumerate(((5.2,5.2),(8,8),(10.8,10.8))):
        o.append((diamond(cx,cy,2.5,5.6,math.pi/4*1),mix(P(b),(255,255,255),.12*i),.1+.05*i))
    return o
def dash(b):
    o=[(poly([(15,8),(9.5,2.2),(9.5,5.6),(1.5,5.6),(1.5,10.4),(9.5,10.4),(9.5,13.8)],1.5),P(b),0.1)]
    for y in(3.6,12.2): o.append((rect(0.5,y-.4,5,y+.4,.4),mix(P(b),(0,0,0),.25),0))
    o.append((ball(12.2,8,1.5),(255,255,255),.3))
    return o
def heal(b):
    return [(poly([(5.5,1),(10.5,1),(10.5,5.5),(15,5.5),(15,10.5),(10.5,10.5),(10.5,15),(5.5,15),(5.5,10.5),(1,10.5),(1,5.5),(5.5,5.5)],2.2),P(b),0.1),
            (ball(8,8,2.2),(255,255,255),.35)]
def storm(b):
    o=[(ball(5.5,4,2.8),mix(P(b),(60,60,80),.5),0.05),(ball(10.5,4.2,3.2),mix(P(b),(70,70,90),.45),0.05),(ball(8,5,3.4),mix(P(b),(90,90,110),.4),0.08)]
    for cx,cy in((4.5,11),(8,12),(11.5,10.5)):
        o.append((diamond(cx,cy,1.9,3.4,0.12),P(b),.2))
    return o
def shield(b):
    return [(poly([(2,1.5),(8,0.5),(14,1.5),(13.2,9),(8,15.3),(2.8,9)],2.4),P(b),0.1),
            (diamond(8,6.2,2.6,3.4),(255,255,255),.55)]
def aura(b):
    o=[(ring(8,8,5.0,7.4),mix(P(b),(255,255,255),.25),0.3),(ring(8,8,2.6,3.4),mix(P(b),(0,0,0),.15),0.02)]
    for a in range(6):
        t=a*math.pi/3-math.pi/2
        o.append((diamond(8+math.cos(t)*6.2,8+math.sin(t)*6.2,1.1,1.5,t),(255,255,255),.4))
    o.append((diamond(8,8,2.4,3.6),mix(P(b),(255,255,255),.3),.3))
    return o
def pet(b):   # cabeça do dragão de cristal
    c=(150,120,190)
    o=[(poly([(3.5,5),(12.5,5),(13.5,11),(10,14),(6,14),(2.5,11)],1.8),c,0.0)]
    for cx,cy,h in((8,2.6,3.0),(5.4,3.4,2.3),(10.6,3.4,2.3)):
        o.append((diamond(cx,cy,1.2,h/2+.6),P(b),.3))
    o.append((rect(4.6,7.4,6.6,9.2,.5),(20,10,40),.4)); o.append((rect(9.4,7.4,11.4,9.2,.5),(20,10,40),.4))
    o.append((rect(5.2,7.7,5.9,8.4,.2),(235,200,255),.6)); o.append((rect(10.0,7.7,10.7,8.4,.2),(235,200,255),.6))
    o.append((diamond(8,11.6,1.1,1.1),P(b),.4))
    return o
def bag(b):
    c=(176,120,70)
    return [(poly([(4,5),(12,5),(14.5,13),(14,15),(2,15),(1.5,13)],1.8),c,0.0),
            (poly([(5.5,1.5),(10.5,1.5),(11.2,5),(4.8,5)],1.2),mix(c,(255,255,255),.15),.1),
            (rect(3,8.2,13,9.4,.4),(90,50,25),.3),(diamond(8,11.2,1.6,1.9),P(b),.5)]
def keycap(b):
    return [(poly([(1.5,3),(14.5,3),(14.5,13),(1.5,13)],2.6),(150,150,158),0.0),
            (poly([(3.2,4.6),(12.8,4.6),(12.8,10.6),(3.2,10.6)],1.8),(200,200,208),.35),
            (diamond(8,7.6,1.8,2.1),P(b),.7)]
def gear(b):
    o=[(ring(8,8,3.2,6.0),(160,160,170),0.05)]
    for a in range(8):
        t=a*math.pi/4
        o.append((diamond(8+math.cos(t)*6.1,8+math.sin(t)*6.1,1.5,1.9,t+math.pi/2),(150,150,160),.1))
    o.append((ball(8,8,2.0),P(b),.4))
    return o
SK=[(nova,0xB46CF0),(burst,0xE070FF),(dash,0x70C8FF),(heal,0x7DF0A0),(storm,0xFFD36B),(shield,0x9FA8FF),(aura,0xFF8FD0)]
EX=[(pet,0x9B5DE5),(bag,0xC77DFF),(keycap,0xC77DFF),(gear,0xC77DFF)]
SKN=['nova','burst','dash','heal','storm','shield','aura']; EXN=['pet','bag','keys','gear']
if __name__=='__main__':
    root='/home/claude/w/src/main/resources/assets/amethystguardian/textures/gui'
    os.makedirs(root+'/skill',exist_ok=True); os.makedirs(root+'/icon',exist_ok=True)
    allimg=[]
    java=[]
    for (f,b),n in zip(SK,SKN):
        a=compose(f(b)); Image.fromarray(a,'RGBA').save(f'{root}/skill/skill_{n}.png'); allimg.append(a); java.append((n,a))
    for (f,b),n in zip(EX,EXN):
        a=compose(f(b)); Image.fromarray(a,'RGBA').save(f'{root}/icon/{n}.png'); allimg.append(a); java.append((n,a))
    sheet=Image.new('RGBA',(len(allimg)*20+4,24),(139,139,139,255))
    for i,a in enumerate(allimg): sheet.alpha_composite(Image.fromarray(a,'RGBA'),(4+i*20,4))
    sheet.resize((sheet.width*8,sheet.height*8),Image.NEAREST).save('/home/claude/gen/icons_preview.png')
    def enc(a):
        s=[]
        for j in range(N):
            for i in range(N):
                r,g,b,al=[int(v) for v in a[j,i]]
                s.append('%08x'%((al<<24)|(r<<16)|(g<<8)|b) if al else '0')
        return ','.join(s)
    code='package br.com.amethystguardian.client;\n\nimport net.minecraft.client.gui.GuiGraphicsExtractor;\n\n/** Ícones 16x16 texturizados (sombreados, com facetas e brilho). Pixels ARGB embutidos; gerado por tools/modelo_v3/icons.py. */\npublic final class GuardianIcons {\n    public static final int SIZE = 16;\n    /** 0..6 habilidades; 7 pet, 8 mochila, 9 teclas, 10 opções. */\n    public static final int PET = 7, BAG = 8, KEYS = 9, GEAR = 10;\n    private static final String[] DATA = {\n'
    for n,a in java: code+='        "%s", // %s\n'%(enc(a),n)
    code+='''    };
    private static final int[][] PIXELS = new int[DATA.length][];

    static {
        for (int i = 0; i < DATA.length; i++) {
            String[] parts = DATA[i].split(",");
            PIXELS[i] = new int[parts.length];
            for (int k = 0; k < parts.length; k++) PIXELS[i][k] = (int) Long.parseLong(parts[k], 16);
        }
    }

    private GuardianIcons() {}

    /** Habilidade (slot 0..6) com escala inteira. grey = em recarga / bloqueada. */
    public static void draw(GuiGraphicsExtractor g, int icon, int x, int y, int scale, boolean grey) {
        if (icon < 0 || icon >= PIXELS.length) return;
        int[] px = PIXELS[icon];
        for (int row = 0; row < SIZE; row++) {
            int col = 0;
            while (col < SIZE) {
                int c = px[row * SIZE + col];
                if (c == 0) { col++; continue; }
                int end = col + 1;
                while (end < SIZE && px[row * SIZE + end] == c) end++;
                if (grey) {
                    int lum = (((c >> 16) & 255) * 3 + ((c >> 8) & 255) * 6 + (c & 255)) / 10;
                    lum = lum * 2 / 3 + 40;
                    c = 0xFF000000 | (lum << 16) | (lum << 8) | lum;
                }
                g.fill(x + col * scale, y + row * scale, x + end * scale, y + (row + 1) * scale, c);
                col = end;
            }
        }
    }
}
'''
    open('/home/claude/w/src/main/java/br/com/amethystguardian/client/GuardianIcons.java','w').write(code)
    print('ok')
