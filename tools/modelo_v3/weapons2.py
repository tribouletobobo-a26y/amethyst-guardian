import numpy as np, math, os
from PIL import Image
R='/home/claude/w/src/main/resources/assets/amethystguardian'
N=32
rng=np.random.RandomState(7)
def cl(v): return max(0,min(255,int(v)))
def lerp(a,b,t): return tuple(cl(a[i]+(b[i]-a[i])*t) for i in range(3))
def ramp(cols,t):
    t=max(0,min(.9999,t))*(len(cols)-1); i=int(t); f=t-i
    return lerp(cols[i],cols[i+1],f)
def br(c,k): return tuple(cl(v*k) for v in c)
def noisy(c,a=5):
    n=rng.randint(-a,a+1); return tuple(cl(v+n) for v in c)

def outline(img,col):
    out=img.copy()
    for y in range(N):
        for x in range(N):
            if img[y,x,3]==0:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<N and 0<=yy<N and img[yy,xx,3]: out[y,x]=(*col,255); break
    return out

def sword(spec):
    img=np.zeros((N,N,4),np.uint8)
    L=spec['tip']; s0=spec['s0']; wid=spec['w']; gs=spec['gs']
    for y in range(N):
        for x in range(N):
            px=x+.5-2; py=(N-1-y)+.5-2
            s=(px+py)/math.sqrt(2); p=(px-py)/math.sqrt(2)
            c=None
            # ---------- lâmina
            if s0-0.5<=s<=L:
                t=(s-s0)/(L-s0); t=max(0,t)
                w=wid*spec['wf'](t)
                if t>spec.get('taper',0.8): w*=max(0.0,(1-t)/(1-spec.get('taper',0.8)))**0.85
                q=p-spec['curve'](t)
                if abs(q)<=max(w,0.55):
                    u=q/max(w,0.55)
                    cols=spec['cols']
                    if u<-0.78: col=spec['edge']
                    elif u<-0.12: col=ramp(cols,0.55+(-u)*0.3-0.35*0)
                    elif u<0.12: col=spec['ridge']
                    else: col=ramp(cols,0.5-u*0.45)
                    # facetas
                    if spec.get('facets'):
                        band=int((s-s0)/spec['facets'])%2
                        col=br(col,1.10 if band else 0.92)
                    if spec.get('fuller') and 0.14<t<0.82 and abs(q)<0.55:
                        col=spec['fuller']
                    if spec.get('post'): 
                        r=spec['post'](s,q,t,u,x,y)
                        if r: col=r
                    if t>0.9 : col=lerp(col,(255,255,255),0.45)
                    c=noisy(col,4)
            # ---------- guarda
            g=spec['guard']
            off=g['k']*(abs(p)/g['w'])**2
            if abs(p)<=g['w'] and abs(s-(gs+off))<=g['t']:
                u=(p/g['w'])
                col=ramp(g['cols'],0.3+(0.35 if u>0 else -u*0.1)+ (0.25 if (s-(gs+off))>0 else 0)*0)
                if abs(s-(gs+off))>g['t']-0.7: col=br(col,1.15 if (s-(gs+off))>0 else 0.8)
                c=noisy(col,4)
            if g.get('extra'):
                r=g['extra'](s,p,gs)
                if r: c=r
            # gema da guarda
            if math.hypot(s-gs,p)<=g.get('gem_r',1.25):
                d=math.hypot(s-gs-0.3,p+0.3)
                c=lerp(spec['gem'],(255,255,255),0.65) if d<0.6 else (spec['gem'] if p<0.2 else br(spec['gem'],0.75))
            # ---------- cabo
            if 3.4<=s<=gs-g['t'] and abs(p)<=0.95:
                k=int((s-3.4)*0.9+ (1 if p>0.1 else 0))%2
                col=spec['grip'][k]
                c=noisy(br(col,1.1 if p<0 else 0.85),3)
            # ---------- pomo
            if math.hypot(s-2.1,p)<=spec.get('pom_r',1.9):
                d=math.hypot(s-1.6,p+0.5)
                c=lerp(spec['gem'],(255,255,255),0.7) if d<0.6 else (spec['pomcol'] if d>1.3 else spec['gem'])
            if c is not None: img[y,x]=(*c,255)
    img=outline(img,spec['outline'])
    if spec.get('sparkle'):
        for (x,y,col) in spec['sparkle']: img[y,x]=(*col,255)
    return img

def save(a,name): Image.fromarray(a,'RGBA').save(f'{R}/textures/item/{name}.png')

W=lambda t:1.0
SW={}
# 1. Lâmina de Ametista — cristal facetado, guarda em asas
SW['amethyst_blade']=dict(tip=40.5,s0=11,w=3.3,gs=10,
  wf=lambda t:1.0 if t<0.78 else 1.0,
  curve=lambda t:0.0,
  cols=[(236,214,255),(196,150,250),(140,84,214),(86,40,150),(52,22,96)],edge=(250,240,255),ridge=(110,60,180),
  fuller=(214,160,255),facets=5.5,
  guard=dict(w=5.6,t=1.0,k=2.4,cols=[(240,232,250),(176,170,196),(110,104,132),(70,64,92)]),
  gem=(190,100,255),grip=[(92,58,40),(62,38,28)],pomcol=(120,116,140),outline=(30,12,54))
# 2. Sabre Prismático — fino e curvo, gradiente rosa→ciano, guarda dourada em arco
def prism_post(s,q,t,u,x,y):
    base=lerp((255,150,215),(120,230,255),min(1,t*1.1))
    if u<-0.78: return (255,255,255)
    if u<0.12: return lerp(base,(255,255,255),0.5)
    return br(base,0.78 if u>0.12 else 1)
SW['prismatic_saber']=dict(tip=40.2,s0=11,w=2.5,gs=10,wf=lambda t:1.0-0.15*t,
  curve=lambda t:2.4*math.sin(t*math.pi*0.8),
  cols=[(255,255,255),(255,190,235),(190,170,255),(130,220,255),(80,170,230)],edge=(255,255,255),ridge=(255,230,250),
  post=prism_post,
  guard=dict(w=5.0,t=0.9,k=-1.6,cols=[(255,240,170),(235,190,80),(176,128,40),(120,84,28)],
    extra=lambda s,p,gs:(((235,190,80)) if (p>2.0 and p<4.6 and abs(s-(gs-2.2-(p-2.0)*0.9))<0.6) else None)),
  gem=(120,235,255),grip=[(74,40,84),(50,26,62)],pomcol=(235,190,80),outline=(70,24,84),
  sparkle=[(26,5,(255,255,255)),(28,3,(255,240,255)),(23,8,(255,255,255))])
# 3. Montante Abissal — larga, negra, serrilhada, veio violeta brilhante
def aby_post(s,q,t,u,x,y):
    if u>0.55 and int(s*1.1)%2==0: return (20,10,38)      # serrilha
    if 0.18<t<0.84 and abs(q)<0.5: return (206,120,255) if int(s*0.8)%3 else (150,70,230)
    return None
SW['abyssal_greatsword']=dict(tip=41,s0=11,w=3.9,gs=10,wf=lambda t:1.0-0.12*t,taper=0.88,
  curve=lambda t:0.0,
  cols=[(120,88,170),(76,46,128),(42,24,78),(24,12,48),(12,6,28)],edge=(176,130,240),ridge=(30,16,58),
  post=aby_post,
  guard=dict(w=6.2,t=1.25,k=-2.2,cols=[(150,140,170),(98,88,118),(58,50,76),(32,26,46)]),
  gem=(210,90,255),grip=[(50,36,56),(30,22,38)],pomcol=(98,88,118),outline=(6,2,14),pom_r=2.2,gem_r=1.5,
  sparkle=[(12,19,(255,200,255))])
# 4. Katana de Cristal — lâmina curva branco-lavanda, hamon, tsuba redonda
def kat_post(s,q,t,u,x,y):
    if 0.05<u<0.5 and 0.1<t<0.95 and int(s*1.3+math.sin(s*0.9)*1.6)%3==0: return (190,160,240)   # hamon ondulado
    return None
SW['crystal_katana']=dict(tip=40.5,s0=10.6,w=2.1,gs=9.6,wf=lambda t:1.0-0.1*t,
  curve=lambda t:-2.6*math.sin(t*math.pi*0.78),
  cols=[(255,255,255),(240,236,255),(214,204,246),(168,150,222),(120,100,190)],edge=(255,255,255),ridge=(205,195,240),
  post=kat_post,
  guard=dict(w=2.9,t=1.4,k=0.0,cols=[(70,56,104),(46,34,74),(30,22,52),(20,14,36)],gem_r=0.0,
    extra=lambda s,p,gs:((255,214,120) if math.hypot(s-gs,p)>2.5 and math.hypot(s-gs,p)<3.0 and abs(p)<2.9 else None)),
  gem=(190,130,255),grip=[(44,34,82),(150,120,220)],pomcol=(255,214,120),outline=(34,24,66),pom_r=1.7,gem_r=0.0,
  sparkle=[(27,4,(255,255,255))])
# 5. Cimitarra de Geodo — larga e curva, casca verde-água e cristais violeta no interior
def geo_post(s,q,t,u,x,y):
    if -0.1<u<0.6 and 0.12<t<0.92:
        k=int((s*1.0)+ (q*1.2))%3
        return [(250,214,255),(190,110,240),(138,70,206)][k]
    return None
SW['geode_scimitar']=dict(tip=40,s0=11,w=3.6,gs=10,wf=lambda t:1.0+0.28*math.sin(t*math.pi) -0.2*t,taper=0.84,
  curve=lambda t:3.4*math.sin(t*math.pi*0.85),
  cols=[(200,255,240),(110,220,200),(52,160,160),(30,104,116),(16,60,72)],edge=(230,255,250),ridge=(40,128,138),
  post=geo_post,
  guard=dict(w=4.6,t=1.1,k=1.8,cols=[(224,176,100),(176,128,64),(122,86,44),(80,56,32)]),
  gem=(120,240,210),grip=[(100,70,46),(70,48,32)],pomcol=(176,128,64),outline=(10,44,52))
# 6. Gume Estelar — dourada, guarda em estrela, veio branco
def stel_post(s,q,t,u,x,y):
    if 0.1<t<0.9 and abs(q)<0.45: return (255,255,235)
    return None
def star_guard(s,p,gs):
    # estrela de 4 pontas no lugar da guarda
    a=abs(s-gs); b=abs(p)
    if a/2.6+b/7.4<=1.0 or b/2.4+a/7.4<=1.0:
        return (255,224,130) if (p<0 or s>gs) else (206,150,56)
    return None
SW['stellar_edge']=dict(tip=40.8,s0=11,w=3.0,gs=10,wf=lambda t:1.0-0.06*t,taper=0.78,
  curve=lambda t:0.0,
  cols=[(255,250,215),(255,224,130),(236,178,62),(180,120,34),(120,76,24)],edge=(255,255,255),ridge=(200,140,40),
  post=stel_post,facets=7.0,
  guard=dict(w=0.1,t=0.1,k=0,cols=[(255,224,130)]*4,extra=star_guard,gem_r=1.2),
  gem=(255,255,255),grip=[(84,52,40),(56,34,28)],pomcol=(255,224,130),outline=(70,44,12),
)

def sword_icons():
    for n,s in SW.items(): save(sword(s),n)

# ================================================= ARCO
def bow(pull):
    img=np.zeros((N,N,4),np.uint8)
    def put(x,y,c):
        xi,yi=int(math.floor(x)),int(math.floor(y))
        if 0<=xi<N and 0<=yi<N: img[yi,xi]=(*c,255)
    E1=(28.5,3.0); E2=(3.0,28.5); C=(1.0,1.0)
    pts=[]
    for i in range(121):
        t=i/120
        x=(1-t)**2*E1[0]+2*(1-t)*t*C[0]+t*t*E2[0]; y=(1-t)**2*E1[1]+2*(1-t)*t*C[1]+t*t*E2[1]
        pts.append((x,y,t))
    # limbo grosso
    for y in range(N):
        for x in range(N):
            cx,cy=x+.5,y+.5
            best=None
            for (px,py,t) in pts:
                d=math.hypot(cx-px,cy-py)
                if best is None or d<best[0]: best=(d,px,py,t)
            d,px,py,t=best
            half=1.0+1.6*math.sin(t*math.pi)**0.7    # grosso no meio, fino nas pontas
            if d<=half:
                side=((cx-px)*-1+(cy-py)*-1)/math.sqrt(2)   # + = lado externo (superior esquerdo)
                u=side/half
                seg=int(t*14)%2
                base=[(206,150,255),(150,90,226)][seg]
                if u>0.55: c=(246,226,255)
                elif u>0: c=base
                elif u>-0.5: c=br(base,0.72)
                else: c=(64,30,112)
                if abs(u)<0.12 and 0.12<t<0.88: c=(120,236,255) if seg else (90,200,240)   # veio de energia
                put(cx-.5,cy-.5,noisy(c,4))
    # ornamentos nas pontas (asinhas douradas)
    for (ex,ey,sx,sy) in ((E1[0],E1[1],1,-1),(E2[0],E2[1],-1,1)):
        for k in range(4):
            put(ex+sx*k*0.8,ey+sy*k*0.8-0.0,(244,206,96))
        put(ex,ey,(150,246,255))
    # empunhadura: dourada + gema
    for k in range(-3,4):
        for w in(-1,0,1):
            x=3.0+k*0.9+w*0.7; y=3.0+k*0.9-w*0.7
            put(x,y,(236,190,84) if (k+w)%2==0 else (160,118,48))
    put(3.0,3.0,(130,240,255)); put(2.0,2.0,(230,255,255))
    img=outline(img,(30,12,52))
    # corda e flecha por cima
    mid=((E1[0]+E2[0])/2,(E1[1]+E2[1])/2)
    pp=(mid[0]+pull*3.6,mid[1]+pull*3.6)
    def line(a,b,c,steps=None):
        n=steps or int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))*2)+1
        for i in range(n+1): put(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,c)
    line((E1[0]-.5,E1[1]+.5),(pp[0]-.5,pp[1]-.5),(236,246,255)); line((pp[0]-.5,pp[1]-.5),(E2[0]+.5,E2[1]-.5),(236,246,255))
    if pull>0:
        tip=(1.2,1.2)
        line(pp,tip,(176,132,96))                     # haste
        line((pp[0]+0.5,pp[1]-0.5),(tip[0]+0.5,tip[1]-0.5),(120,84,60))
        # penas na ponta traseira
        for k in range(3):
            put(pp[0]-0.9-k*0.9, pp[1]+0.4-k*0.9,(226,160,255)); put(pp[0]+0.4-k*0.9,pp[1]-0.9-k*0.9,(255,255,255))
        # ponta de cristal
        for (dx,dy,c) in((0,0,(255,255,255)),(-1,-1,(220,150,255)),(-1,0,(190,110,250)),(0,-1,(190,110,250)),(-2,-2,(150,80,220))):
            put(tip[0]+dx,tip[1]+dy,c)
    return img
def bow_icons():
    for i,n in enumerate(['amethyst_bow','amethyst_bow_pulling_0','amethyst_bow_pulling_1','amethyst_bow_pulling_2']):
        save(bow(i),n)
if __name__=='__main__':
    sword_icons(); bow_icons()
    names=list(SW)+['amethyst_bow','amethyst_bow_pulling_0','amethyst_bow_pulling_1','amethyst_bow_pulling_2']
    sheet=Image.new('RGBA',(len(names)*36+4,40),(110,110,120,255))
    for i,n in enumerate(names): sheet.alpha_composite(Image.open(f'{R}/textures/item/{n}.png'),(4+i*36,4))
    sheet.resize((sheet.width*4,sheet.height*4),Image.NEAREST).save('/home/claude/gen/weapons_preview.png')
