import numpy as np, math, os, json
from PIL import Image
import icons as I
from icons import compose, poly, diamond, ball, ring, rect, P, mix
R='/home/claude/w/src/main/resources/assets/amethystguardian'
os.makedirs(R+'/textures/item',exist_ok=True)
rng=np.random.RandomState(11)
def clamp(v): return max(0,min(255,int(v)))
def save(arr,path): Image.fromarray(arr.astype(np.uint8),'RGBA').save(path)

# ============ BLOCO ============
def block_textures():
    # base: pedra escura com runas brilhantes
    base=np.zeros((16,16,4),np.uint8)
    for y in range(16):
        for x in range(16):
            n=rng.randint(-10,10); v=44+n+(6 if (x+y)%7==0 else 0)
            base[y,x]=(v,v-6,v+14,255)
    for i in range(16):
        for (x,y) in((i,0),(i,15),(0,i),(15,i)): base[y,x]=(26,18,44,255)
        for (x,y) in((i,1),(1,i)): base[y,x]=(78,66,104,255)
    runes=[(3,3),(4,3),(4,4),(11,3),(12,3),(12,4),(3,12),(3,11),(4,12),(11,12),(12,12),(12,11),(7,7),(8,8),(7,8),(8,7),(7,4),(8,4),(7,11),(8,11),(4,7),(4,8),(11,7),(11,8)]
    for x,y in runes: base[y,x]=(168,112,240,255)
    for x,y in((7,7),(8,8)): base[y,x]=(235,205,255,255)
    save(base,R+'/textures/block/crystal_essence_base.png')
    # cristal animado: 6 quadros 16x16 (brilho diagonal que percorre + pulsação)
    F=6; out=np.zeros((16*F,16,4),np.uint8)
    for f in range(F):
        pulse=0.82+0.18*math.sin(f/F*2*math.pi)
        band=(f/F)*32-8
        for y in range(16):
            for x in range(16):
                # facetas verticais
                facet=(x//4)%3
                base_c=[(120,60,196),(150,86,226),(96,44,168)][facet]
                lum=1.0-abs(x%4-1.5)*0.07
                d=((x+y)-band)
                glint=max(0,1-abs(d)/2.6)
                c=[base_c[i]*lum*pulse for i in range(3)]
                c=[c[i]+(255-c[i])*glint*0.75 for i in range(3)]
                n=rng.randint(-7,7)
                out[f*16+y,x]=(clamp(c[0]+n),clamp(c[1]+n),clamp(c[2]+n),235)
    save(out,R+'/textures/block/crystal_essence.png')
    json.dump({"animation":{"frametime":4,"interpolate":True,"frames":list(range(F))}},open(R+'/textures/block/crystal_essence.png.mcmeta','w'),indent=2)
    # modelo do bloco
    def cube(a,b,tex,rot=None):
        e={"from":a,"to":b,"faces":{k:{"texture":tex} for k in("north","south","east","west","up","down")}}
        if rot: e["rotation"]=rot
        return e
    els=[cube([1,0,1],[15,2,15],"#base"),cube([3,2,3],[13,3.5,13],"#base"),
         cube([6.5,3.5,6.5],[9.5,13,9.5],"#crystal"),cube([7,13,7],[9,15.5,9],"#crystal"),
         cube([4,3.5,7],[6.5,10,9],"#crystal",{"origin":[5,3.5,8],"axis":"z","angle":-22.5,"rescale":True}),
         cube([9.5,3.5,7],[12,10,9],"#crystal",{"origin":[11,3.5,8],"axis":"z","angle":22.5,"rescale":True}),
         cube([7,3.5,4],[9,9,6.5],"#crystal",{"origin":[8,3.5,5],"axis":"x","angle":22.5,"rescale":True}),
         cube([7,3.5,9.5],[9,9,12],"#crystal",{"origin":[8,3.5,11],"axis":"x","angle":-22.5,"rescale":True})]
    for ox,oz in((1.5,1.5),(12.5,1.5),(1.5,12.5),(12.5,12.5)):
        els.append(cube([ox,2,oz],[ox+2,5.5,oz+2],"#crystal"))
        els.append(cube([ox+.5,5.5,oz+.5],[ox+1.5,7,oz+1.5],"#crystal"))
    m={"parent":"minecraft:block/block","textures":{"particle":"amethystguardian:block/crystal_essence_base","base":"amethystguardian:block/crystal_essence_base","crystal":"amethystguardian:block/crystal_essence"},"elements":els}
    json.dump(m,open(R+'/models/block/crystal_essence.json','w'),indent=2)

# ============ ESPADAS ============
def sword_img(blade, hilt, spec):
    """blade: fn(u,s)->(color) ; desenha na diagonal (cabo embaixo-esquerda)"""
    img=np.zeros((16,16,4),np.uint8)
    L=math.hypot(13,13)
    for y in range(16):
        for x in range(16):
            px,py=x+.5-1.5,(15-y)+.5-1.5          # eixo: do cabo (0,0) para a ponta (13,13)
            s=(px+py)/math.sqrt(2); p=(px-py)/math.sqrt(2)
            c=spec['draw'](s,p,x,y)
            if c is not None: img[y,x]=(*c,255)
    # contorno
    out=img.copy()
    for y in range(16):
        for x in range(16):
            if img[y,x,3]==0:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<16 and 0<=yy<16 and img[yy,xx,3]: out[y,x]=(*spec['outline'],255); break
    return out
def ramp(cols,t):
    t=max(0,min(.9999,t))*(len(cols)-1); i=int(t); f=t-i
    a,b=cols[i],cols[i+1]; return tuple(clamp(a[k]+(b[k]-a[k])*f) for k in range(3))
def noisy(c,a=8): 
    n=rng.randint(-a,a); return tuple(clamp(v+n) for v in c)
def mk(blade_cols, edge, guard, handle, gem, outline, wid, curve=0, jag=0, s0=5.2, s1=18.2, wmul=None, extra=None, guard_w=3.2, guard_s=4.2):
    def draw(s,p,x,y):
        # cabo
        if s<guard_s-0.2 and s>-0.4 and abs(p)<0.75: return noisy(handle[0 if p<0 else 1] if (int(s*2)%2) else handle[1],4)
        if -1.0<=s<0 and abs(p)<1.0: return gem
        # guarda
        if guard_s-0.2<=s<guard_s+1.1 and abs(p)<guard_w: return noisy(guard[0] if p<0 else guard[1],5)
        if s0<=s<=s1:
            t=(s-s0)/(s1-s0)
            w=wid*(wmul(t) if wmul else (1-0.35*max(0,t-0.75)/0.25*(1 if t>0.75 else 0)))
            if t>0.88: w=wid*(1-(t-0.88)/0.12)
            c=curve*math.sin(t*math.pi*0.9)
            q=p-c
            jg=jag*(1 if int(s*1.2)%2 else 0)
            if abs(q)<=w+ (jg if q>0 else 0):
                u=q/max(w,.01)
                col=ramp(blade_cols,(u+1)/2*0.9+0.05)
                if u<-0.6: col=edge
                if t>0.9: col=tuple(min(255,v+40) for v in col)
                return noisy(col,5)
        if extra: return extra(s,p,x,y)
        return None
    return {'draw':draw,'outline':outline}
SW={}
SW['amethyst_blade']=mk([(70,30,130),(120,64,190),(170,112,235),(220,180,255)],(240,225,255),[(150,150,165),(95,95,110)],[(74,48,30),(58,38,24)],(190,100,255),(36,16,60),1.35)
SW['prismatic_saber']=mk([(255,150,215),(200,160,255),(130,215,255),(200,255,250)],(255,255,255),[(225,190,90),(160,125,50)],[(60,40,60),(44,28,46)],(120,230,255),(60,24,70),0.95,curve=1.1,s0=5.0,s1=18.4)
SW['abyssal_greatsword']=mk([(14,8,28),(34,20,64),(70,40,120),(124,70,200)],(168,100,255),[(54,46,66),(34,28,44)],[(40,30,30),(28,20,22)],(200,90,255),(8,4,16),1.9,jag=0.6,s0=5.0,s1=17.6,guard_w=3.8,guard_s=4.0,wmul=lambda t:1-0.1*t if t<.8 else 1-(t-.8)*1.6)
SW['crystal_katana']=mk([(190,170,230),(225,215,250),(245,242,255),(255,255,255)],(255,255,255),[(40,30,60),(25,18,42)],[(30,24,48),(20,14,34)],(180,120,255),(60,48,90),0.7,curve=0.9,s0=4.4,s1=18.8,guard_w=1.9,guard_s=3.6)
SW['geode_scimitar']=mk([(30,120,125),(60,180,170),(150,110,220),(225,190,255)],(210,255,245),[(120,90,60),(80,58,40)],[(70,50,36),(52,36,26)],(100,230,200),(14,50,54),1.55,curve=-1.5,jag=0.5,s0=5.0,s1=17.8)
def stellar_extra(s,p,x,y):
    return None
SW['stellar_edge']=mk([(210,170,70),(245,215,120),(255,240,190),(255,255,250)],(255,255,255),[(235,215,150),(170,150,90)],[(90,60,40),(66,44,30)],(255,240,150),(96,70,20),1.2,s0=5.0,s1=18.2,extra=None)
def sword_icons():
    for n,spec in SW.items():
        a=sword_img(None,None,spec)
        if n=='stellar_edge':
            for (x,y) in((2,13),(1,13),(3,13),(2,12),(2,14)): a[y,x]=(255,250,200,255)
            for (x,y) in((13,2),(14,1),(12,1),(14,3)): a[y,x]=(255,255,255,255)
        if n=='abyssal_greatsword':
            for (x,y) in((8,8),(9,7),(10,6),(11,5)): a[y,x]=(210,120,255,255)
        if n=='geode_scimitar':
            for (x,y) in((8,7),(9,6)): a[y,x]=(255,255,255,255)
        save(a,R+f'/textures/item/{n}.png')
# ============ ARMADURAS (ícones) ============
PAL={'amethyst':dict(metal=(118,62,200),crys=0xE0A8FF,trim=(235,220,255)),
     'prismatic':dict(metal=(232,110,196),crys=0x6FF0FF,trim=(255,240,170)),
     'abyssal':dict(metal=(34,22,66),crys=0xB050FF,trim=(150,110,210))}
def helmet(p):
    m=p['metal'];c=P(p['crys'])
    return [(poly([(2.5,5),(13.5,5),(14,12),(11,14),(10,10),(6,10),(5,14),(2,12)],2.0),m,0.0),
            (poly([(3,3.4),(8,1.8),(13,3.4),(13.5,6),(2.5,6)],1.8),mix(m,(255,255,255),.15),0.15),
            (rect(4.6,7.4,11.4,8.8,.4),(14,8,28),0.4),
            (diamond(8,3.2,1.6,3.0),c,.8),(diamond(4.4,3.8,.9,1.8,-.3),c,.4),(diamond(11.6,3.8,.9,1.8,.3),c,.4)]
def chest(p):
    m=p['metal'];c=P(p['crys'])
    return [(poly([(1,3),(5,1.5),(11,1.5),(15,3),(15,8),(12.5,8),(12.2,14.5),(3.8,14.5),(3.5,8),(1,8)],2.0),m,0.0),
            (poly([(5.2,2.2),(10.8,2.2),(10.2,6),(5.8,6)],1.2),mix(m,(0,0,0),.35),.1),
            (diamond(8,9,2.6,3.6),c,.8),(diamond(3,4.2,1.2,1.5),c,.4),(diamond(13,4.2,1.2,1.5),c,.4),
            (rect(4,12.2,12,13.2,.4),mix(p['trim'],(0,0,0),.3),.3)]
def legs(p):
    m=p['metal'];c=P(p['crys'])
    return [(poly([(3,1.5),(13,1.5),(13.5,6),(10.5,15),(8.6,15),(8,7),(7.4,15),(5.5,15),(2.5,6)],2.0),m,0.0),
            (rect(3,1.5,13,3.6,.5),mix(p['trim'],(0,0,0),.25),.3),(diamond(8,2.6,1.2,1.2),c,.6),
            (diamond(5.2,8,1.0,1.5),c,.4),(diamond(10.8,8,1.0,1.5),c,.4)]
def boots(p):
    m=p['metal'];c=P(p['crys'])
    return [(poly([(2,3),(6.6,3),(6.8,10),(9.4,11),(9.6,14),(2,14)],2.0),m,0.0),
            (poly([(9.5,3),(14,3),(14,14),(9.7,14),(9.6,11),(9.4,10.4)],2.0),m,0.0),
            (rect(2,12.4,14,14,.5),mix(p['trim'],(0,0,0),.4),.2),(diamond(4.4,5,.9,1.6),c,.5),(diamond(11.8,5,.9,1.6),c,.5)]
def armor_icons():
    for n,p in PAL.items():
        for part,fn in(('helmet',helmet),('chestplate',chest),('leggings',legs),('boots',boots)):
            save(compose(fn(p)),R+f'/textures/item/{n}_{part}.png')
# ============ CAMADAS DE ARMADURA 64x32 ============
def tex_fill(a,x0,y0,w,h,base,k=10,edge=True):
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            n=rng.randint(-k,k); v=(x*3+y*5)%11
            c=[clamp(b+n+(5 if v==0 else 0)) for b in base]
            a[y,x]=(*c,255)
        if False: pass
    if edge:
        for x in range(x0,x0+w):
            a[y0,x]=tuple(clamp(v*1.25) for v in a[y0,x,:3])+(255,)
            a[y0+h-1,x]=tuple(clamp(v*.6) for v in a[y0+h-1,x,:3])+(255,)
        for y in range(y0,y0+h):
            a[y,x0]=tuple(clamp(v*1.12) for v in a[y,x0,:3])+(255,)
            a[y,x0+w-1]=tuple(clamp(v*.7) for v in a[y,x0+w-1,:3])+(255,)
def gem_px(a,cx,cy,col,light):
    for dx,dy in((0,0),(1,0),(0,1),(1,1)): a[cy+dy,cx+dx]=(*col,255)
    a[cy-1,cx]=(*light,255); a[cy,cx-1]=(*col,255); a[cy+2,cx+1]=(*col,255); a[cy+1,cx+2]=(*col,255)
    a[cy,cx]=(*light,255)
def armor_layers():
    for n,p in PAL.items():
        m=list(p['metal']); c=P(p['crys']); light=mix(c,(255,255,255),.6); trim=list(p['trim'])
        dark=[int(v*.55) for v in m]
        # camada 1 (capacete, peitoral, botas, braços)
        a=np.zeros((32,64,4),np.uint8)
        # cabeça (0..31, 0..15)
        for (x0,y0,w,h) in((8,0,8,8),(16,0,8,8),(0,8,8,8),(8,8,8,8),(16,8,8,8),(24,8,8,8)): tex_fill(a,x0,y0,w,h,m)
        for x in range(8,16): a[11,x]=(*[clamp(v*.3) for v in m],255); a[12,x]=(*[clamp(v*.3) for v in m],255)   # viseira (frente)
        gem_px(a,11,9,c,light); 
        for (x0,y0,w,h) in((0,8,8,3),(16,8,8,3),(24,8,8,3)): 
            for x in range(x0,x0+w): a[y0,x]=(*trim,255)
        for x in range(8,16): a[8,x]=(*trim,255)
        for i,x in enumerate((9,11,13)):  # crista no topo
            a[0+ (i%2),x]=(*light,255); a[1,x]=(*c,255)
        # corpo (16..39, 16..31) + braços (40..55)
        tex_fill(a,20,16,8,4,m); tex_fill(a,28,16,8,4,m)
        tex_fill(a,20,20,8,12,m); tex_fill(a,16,20,4,12,dark); tex_fill(a,28,20,4,12,dark); tex_fill(a,32,20,8,12,m)
        gem_px(a,23,23,c,light)
        for y in range(27,29):
            for x in range(20,28): a[y,x]=(*trim,255)
        for x in range(20,28): a[30,x]=(*[clamp(v*.5) for v in m],255)
        # ombros/braços
        for (x0,y0,w,h) in((44,16,4,4),(48,16,4,4),(40,20,4,12),(44,20,4,12),(48,20,4,12),(52,20,4,12)): tex_fill(a,x0,y0,w,h,m)
        for (x0,w) in((44,4),(40,4),(48,4),(52,4)):
            for x in range(x0,x0+w): a[20,x]=(*trim,255); a[21,x]=(*c,255)
        # botas (pernas 0..15,16..31): só a parte de baixo
        for (x0,y0,w,h) in((4,16,4,4),(8,16,4,4),(0,20,4,12),(4,20,4,12),(8,20,4,12),(12,20,4,12)):
            tex_fill(a,x0,y0,w,h,m)
            for y in range(y0,y0+h):
                if y<y0+h-6 and y>=20: 
                    for x in range(x0,x0+w): a[y,x]=(0,0,0,0)    # só botas (6 px de baixo)
        for (x0,w) in((0,4),(4,4),(8,4),(12,4)):
            for x in range(x0,x0+w): a[26,x]=(*trim,255)
        gem_px(a,5,28,c,light)
        os.makedirs(R+'/textures/entity/equipment/humanoid',exist_ok=True)
        save(a,R+f'/textures/entity/equipment/humanoid/{n}.png')
        # camada 2 (calças)
        b=np.zeros((32,64,4),np.uint8)
        tex_fill(b,20,16,8,4,m); tex_fill(b,28,16,8,4,m)
        tex_fill(b,20,20,8,12,m); tex_fill(b,16,20,4,12,dark); tex_fill(b,28,20,4,12,dark); tex_fill(b,32,20,8,12,m)
        for y in range(20,24):
            for x in list(range(16,40)): b[y,x]=(*[clamp(v*.8) for v in trim],255) if y==21 else b[y,x]
        gem_px(b,23,21,c,light)
        for (x0,y0,w,h) in((4,16,4,4),(8,16,4,4),(0,20,4,12),(4,20,4,12),(8,20,4,12),(12,20,4,12)): tex_fill(b,x0,y0,w,h,m)
        for (x0,w) in((0,4),(4,4),(8,4),(12,4)):
            for x in range(x0,x0+w): b[24,x]=(*trim,255)
        gem_px(b,5,25,c,light); gem_px(b,13,25,c,light)  # joelheiras
        os.makedirs(R+'/textures/entity/equipment/humanoid_leggings',exist_ok=True)
        save(b,R+f'/textures/entity/equipment/humanoid_leggings/{n}.png')
        os.makedirs(R+'/equipment',exist_ok=True)
        json.dump({"layers":{"humanoid":[{"texture":f"amethystguardian:{n}"}],"humanoid_leggings":[{"texture":f"amethystguardian:{n}"}]}},open(R+f'/equipment/{n}.json','w'),indent=2)
# ============ ARCO ============
def bow_img(pull):
    img=np.zeros((16,16,4),np.uint8)
    def px(x,y,c):
        x=int(round(x));y=int(round(y))
        if 0<=x<16 and 0<=y<16: img[y,x]=(*c,255)
    E1=(13.5,1.5);E2=(1.5,13.5);Cp=(1.0,1.0)
    pts=[]
    for i in range(41):
        t=i/40
        x=(1-t)**2*E1[0]+2*(1-t)*t*Cp[0]+t*t*E2[0]; y=(1-t)**2*E1[1]+2*(1-t)*t*Cp[1]+t*t*E2[1]
        pts.append((x,y,t))
    cols=[(70,30,130),(130,70,200),(190,130,250)]
    for x,y,t in pts:
        px(x,y,cols[1]); px(x+.9,y+.9,cols[0]); px(x-.9,y-.9,cols[2]) if (int(t*40)%3) else None
    # grip dourado + gema
    gx,gy=2.3,2.3
    for d in(-1,0,1): px(gx+d*.7,gy+d*.7,(200,170,80))
    px(gx,gy,(120,240,255))
    # corda
    mid=((E1[0]+E2[0])/2,(E1[1]+E2[1])/2)
    pull_pt=(mid[0]+pull*1.9,mid[1]+pull*1.9)
    def line(a,b,c):
        n=int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))*2)+1
        for i in range(n+1): px(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,c)
    line(E1,pull_pt,(236,230,255)); line(pull_pt,E2,(236,230,255))
    if pull>0:
        # flecha da corda até a frente do arco
        tip=(gx-0.5-pull*0.0,gy-0.5)
        line(pull_pt,(3.0,3.0),(180,160,210))
        px(2,2,(255,255,255)); px(1,1,(235,200,255)); px(0.2,0.2,(190,120,255))
        px(pull_pt[0],pull_pt[1],(255,255,255))
    out=img.copy()
    for y in range(16):
        for x in range(16):
            if img[y,x,3]==0:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<16 and 0<=yy<16 and img[yy,xx,3]: out[y,x]=(30,12,50,255); break
    return out
def bow_icons():
    for i,n in enumerate(['amethyst_bow','amethyst_bow_pulling_0','amethyst_bow_pulling_1','amethyst_bow_pulling_2']):
        save(bow_img(i),R+f'/textures/item/{n}.png')
if __name__=='__main__':
    block_textures(); sword_icons(); armor_icons(); armor_layers(); bow_icons()
    # folha de prévia
    names=[f'item/{n}' for n in SW]+[f'item/{s}_{p}' for s in PAL for p in('helmet','chestplate','leggings','boots')]+[f'item/amethyst_bow{x}' for x in('','_pulling_0','_pulling_1','_pulling_2')]
    sheet=Image.new('RGBA',(len(names)*20+4,24),(139,139,139,255))
    for i,n in enumerate(names): sheet.alpha_composite(Image.open(f'{R}/textures/{n}.png').convert('RGBA'),(4+i*20,4))
    sheet.resize((sheet.width*5,sheet.height*5),Image.NEAREST).save('/home/claude/gen/items_preview.png')
    print(len(names))
