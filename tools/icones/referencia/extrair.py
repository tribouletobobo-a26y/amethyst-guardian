from PIL import Image
import numpy as np
COLS=[(16,157),(179,313),(333,465),(486,613),(633,765),(785,915),(935,1068),(1089,1216)]
ROWS=[(15,178),(195,357),(374,523),(542,685),(702,837),(854,1003),(1021,1218)]
IM=np.array(Image.open('/home/claude/ref/ref.png').convert('RGB')).astype(float)

def card(r,c):
    (y0,y1),(x0,x1)=ROWS[r],COLS[c]
    return IM[y0+5:y1-5, x0+5:x1-5]

def mascara(a):
    mx,mn,me=a.max(2),a.min(2),a.mean(2)
    icon=((mx-mn>=55)&(mx>=95))|(me>=85)
    # texto: quase branco sem saturação, na metade de baixo
    from scipy import ndimage
    branco=(mn>205)&(mx-mn<30)
    escuro=ndimage.binary_dilation(me<45,iterations=2)
    txt=branco&escuro
    H=a.shape[0]; cut=H
    rows=txt.sum(1)
    for y in range(H-52,H):
        if rows[y:y+6].sum()>=14: cut=y-2; break
    icon[cut:]=False
    return icon,cut

def melhor_grade(a,m):
    ys,xs=np.nonzero(m)
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    best=None
    for p in np.arange(5.0,8.01,0.1):
        for oy in np.arange(0,p,p/6):
            for ox in np.arange(0,p,p/6):
                # variância média dentro das células cobertas
                gy=((np.arange(a.shape[0])-oy)//p).astype(int); gx=((np.arange(a.shape[1])-ox)//p).astype(int)
                # amostra: centro vs. arredores (barato): usa diferença entre pixel e o centro da célula
                cy=(gy*p+oy+p/2).astype(int).clip(0,a.shape[0]-1); cx=(gx*p+ox+p/2).astype(int).clip(0,a.shape[1]-1)
                sub=np.ix_(np.arange(y0,y1,2),np.arange(x0,x1,2))
                A=a[sub]; C=a[np.ix_(cy[y0:y1:2],cx[x0:x1:2])]
                mm=m[sub]
                err=(np.abs(A-C).sum(2)*mm).sum()/max(1,mm.sum())
                if best is None or err<best[0]: best=(err,p,oy,ox)
    return best,(y0,y1,x0,x1)

def mascara2(a):
    m,cut=mascara(a)
    mx,mn,me=a.max(2),a.min(2),a.mean(2)
    baixo=((mx-mn>=38)&(mx>=95))&~((mn>205)&(mx-mn<30))
    m[cut:]=baixo[cut:]
    from scipy import ndimage
    m=ndimage.binary_opening(m,iterations=1)|(m&ndimage.binary_erosion(m))
    # mantém só os componentes grandes (tira restos de texto)
    # buracos escuros DENTRO do ícone: preenche se a cor for roxa escura (não o fundo cinza do cartão)
    furos=ndimage.binary_fill_holes(m)&~m
    roxo=((a[...,2]-a[...,1])>10)|(me>62)
    m|=furos&roxo
    lab,n=ndimage.label(ndimage.binary_dilation(m,iterations=2))
    if n>1:
        sz=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
        keep=[i+1 for i,s in enumerate(sz) if s>=0.15*sz.max()]
        m&=np.isin(lab,keep)
    # tira linhas finas na borda do cartão
    m[:, :8]=False; m[:, -6:]=False; m[:9]=False
    return m

def reduzir(a,m,N,margem=0.04):
    ys,xs=np.nonzero(m)
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    lado=max(y1-y0,x1-x0)*(1+2*margem)
    cy,cx=(y0+y1)/2,(x0+x1)/2
    out=np.zeros((N,N,4),np.uint8); cel=lado/N
    for j in range(N):
        for i in range(N):
            ya,yb=int(cy-lado/2+j*cel),int(cy-lado/2+(j+1)*cel)
            xa,xb=int(cx-lado/2+i*cel),int(cx-lado/2+(i+1)*cel)
            ya,xa=max(ya,0),max(xa,0)
            sub=m[ya:yb,xa:xb]
            if sub.size==0 or sub.mean()<0.45: continue
            # miolo da célula (evita borda entre pixels)
            h,w=yb-ya,xb-xa
            core=a[ya+h//4:yb-h//4 or yb, xa+w//4:xb-w//4 or xb][m[ya+h//4:yb-h//4 or yb, xa+w//4:xb-w//4 or xb]]
            if core.size==0: core=a[ya:yb,xa:xb][sub]
            out[j,i,:3]=np.median(core,0); out[j,i,3]=255
    return Image.fromarray(out,'RGBA')

def limpar(img):
    from scipy import ndimage
    a=np.array(img); m=a[...,3]>0
    lab,n=ndimage.label(m,structure=np.ones((3,3)))
    if n<=1: return img
    sl=ndimage.find_objects(lab); sz=ndimage.sum(m,lab,range(1,n+1)); big=sz.argmax()
    for i,s in enumerate(sl):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
        if i!=big and (sz[i]<12 or h<=2 or w<=2): a[lab==i+1]=0
    return Image.fromarray(a,'RGBA')
