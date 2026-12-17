import numpy as np, math
from PIL import Image, ImageFilter
from model import *
try:
    from anim import ANIMS
except Exception:
    ANIMS={}

def R(rx,ry,rz):
    a,b,c=np.radians([rx,ry,rz])
    X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Z@Y@X
def sample(keys,t):
    if t<=keys[0][0]: return np.array(keys[0][1],float)
    for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
        if t<=t1: f=(t-t0)/(t1-t0 or 1); return np.array(v0,float)*(1-f)+np.array(v1,float)*f
    return np.array(keys[-1][1],float)
def M(T=None,A=None):
    m=np.eye(4)
    if A is not None: m[:3,:3]=A
    if T is not None: m[:3,3]=T
    return m
def quads(anim,t):
    mats={}; out=[]
    for b in BONES:
        ch=ANIMS[anim]['bones'].get(b['name'],{}) if anim else {}
        rot=np.array(b['rot'],float); pos=np.zeros(3); sc=np.ones(3)
        if 'rotation' in ch: rot=rot+sample(ch['rotation'],t)
        if 'position' in ch: pos=sample(ch['position'],t)
        if 'scale' in ch: sc=sample(ch['scale'],t)
        p=np.array(b['pivot'],float)
        m=M(p+pos)@M(A=R(*rot))@M(A=np.diag(sc))@M(-p)
        if b['parent']: m=mats[b['parent']]@m
        mats[b['name']]=m
        for c in b['cubes']:
            (x,y,z),(w,h,d)=c['f'],c['s']; X,Y,Z=x+w,y+h,z+d
            F={'north':[(X,Y,z),(x,Y,z),(x,y,z),(X,y,z)],'south':[(x,Y,Z),(X,Y,Z),(X,y,Z),(x,y,Z)],
               'east':[(X,Y,Z),(X,Y,z),(X,y,z),(X,y,Z)],'west':[(x,Y,z),(x,Y,Z),(x,y,Z),(x,y,z)],
               'up':[(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)],'down':[(x,y,Z),(X,y,Z),(X,y,z),(x,y,z)]}
            cm=m
            if c['rot']:
                q=np.array(c['piv']); cm=m@M(q)@M(A=R(*c['rot']))@M(-q)
            for fn,vs in F.items():
                if fn not in c['uv']: continue
                pts=np.array([(cm@[*v,1])[:3] for v in vs])
                out.append((pts,fn,c['uv'][fn]))
    return out

TEX=np.array(tex).astype(float); GLOW=np.array(glow).astype(float)
def render(anim=None,t=0,yaw=30,pitch=12,size=(700,620),scale=13,center=(0,15,1),bg=(34,24,46)):
    W,H=size; ss=2; W*=ss;H*=ss; scale*=ss
    img=np.zeros((H,W,3))+bg; zb=np.full((H,W),-1e9); em=np.zeros((H,W,3))
    # camera olha o modelo de frente (-Z); yaw gira o modelo
    V=R(pitch,0,0)@R(0,180+yaw,0)
    L=np.array([0.35,0.8,0.5]); L/=np.linalg.norm(L)
    for pts,fn,(u,v,uw,vh) in quads(anim,t):
        P=(pts-np.array(center))@V.T
        sx=W/2+P[:,0]*scale; sy=H/2-P[:,1]*scale; sz=P[:,2]
        n=np.cross(P[1]-P[0],P[3]-P[0]); ln=np.linalg.norm(n)
        if ln<1e-9: continue
        shade=0.62+0.42*abs(np.dot(n/ln,L))
        uvs=np.array([(u,v),(u+uw,v),(u+uw,v+vh),(u,v+vh)],float)
        for tri in ((0,1,2),(0,2,3)):
            xs,ys,zs=sx[list(tri)],sy[list(tri)],sz[list(tri)]; q=uvs[list(tri)]
            x0,x1=max(0,int(xs.min())),min(W-1,int(xs.max())+1); y0,y1=max(0,int(ys.min())),min(H-1,int(ys.max())+1)
            if x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            den=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(den)<1e-6: continue
            a=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/den
            b=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/den
            c=1-a-b; ins=(a>=-1e-4)&(b>=-1e-4)&(c>=-1e-4)
            if not ins.any(): continue
            z=a*zs[0]+b*zs[1]+c*zs[2]
            tu=np.clip((a*q[0,0]+b*q[1,0]+c*q[2,0]).astype(int),u,u+uw-1)
            tv=np.clip((a*q[0,1]+b*q[1,1]+c*q[2,1]).astype(int),v,v+vh-1)
            col=TEX[tv,tu]; reg=zb[y0:y1+1,x0:x1+1]
            m=ins&(col[...,3]>10)&(z>reg)
            reg[m]=z[m]
            gl=GLOW[tv,tu]; ga=gl[...,3:]/255
            lit=col[...,:3]*shade*(1-ga)+col[...,:3]*ga
            img[y0:y1+1,x0:x1+1][m]=lit[m]
            em[y0:y1+1,x0:x1+1][m]=(gl[...,:3]*ga)[m]
    bloom=np.array(Image.fromarray(em.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9*ss))).astype(float)
    img=255-(255-np.clip(img,0,255))*(255-bloom*0.5)/255
    return Image.fromarray(img.astype(np.uint8)).resize((size[0],size[1]),Image.LANCZOS)
