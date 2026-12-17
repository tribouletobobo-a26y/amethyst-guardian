import colorsys, numpy as np
from PIL import Image
B='base32/'
def ld(k): return Image.open(B+k+'.png').convert('RGBA')

def classe(r,g,b):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
    if s<0.22 or l>0.88: return 'creme',h,l,s
    if 0.07<h<0.17: return 'ouro',h,l,s
    if 0.65<h<0.95: return 'roxo',h,l,s
    return 'creme',h,l,s

def rampa_lum(l, cores):
    # cores: lista de (r,g,b) do escuro ao claro
    i=min(len(cores)-1,max(0,int(l*len(cores)*0.999)))
    return cores[i]

def recolorir(img, roxo=None, creme=None, ouro=None):
    a=np.array(img).copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r,g,b,al=a[y,x]
            if al==0: continue
            c,h,l,s=classe(r,g,b)
            f={'roxo':roxo,'creme':creme,'ouro':ouro}[c]
            if f is None: continue
            a[y,x,:3]=f(h,l,s)
    return Image.fromarray(a,'RGBA')

def hls(h,l,s): return tuple(int(v*255) for v in colorsys.hls_to_rgb(h%1,max(0,min(1,l)),max(0,min(1,s))))
OURO=[(92,59,5),(168,112,12),(227,168,30),(249,214,74),(255,244,176)]
FERRO=[(60,60,64),(110,110,116),(170,170,178),(214,214,222),(250,250,255)]
PRETO=[(14,10,20),(30,22,40),(52,40,66),(78,62,96),(110,92,130)]
CALC=[(110,106,102),(161,157,151),(207,204,197),(235,233,227),(255,255,255)]

def pontos(img, pts, cor=(255,246,170,255)):
    a=np.array(img)
    for x,y in pts:
        if a[y,x,3]: a[y,x]=cor
    return Image.fromarray(a,'RGBA')

def colar(base, top, dx, dy, escala=1.0, tint=None):
    t=top
    if escala!=1.0: t=t.resize((int(32*escala),int(32*escala)),Image.NEAREST)
    if tint:
        a=np.array(t).astype(float); m=a[...,3]>0
        lum=a[...,:3].mean(2,keepdims=True)/255
        a[...,:3]=np.where(m[...,None], lum*np.array(tint), a[...,:3]); t=Image.fromarray(a.astype(np.uint8),'RGBA')
    out=Image.new('RGBA',(32,32)); out.paste(base,(0,0)); 
    lay=Image.new('RGBA',(32,32)); lay.paste(t,(dx,dy),t)
    return Image.alpha_composite(out,lay)

def todos():
    E={}
    esp=ld('amethyst_sword')
    E['amethyst_blade']=recolorir(esp, creme=lambda h,l,s: rampa_lum(l,OURO))
    E['prismatic_saber']=recolorir(esp, roxo=lambda h,l,s: hls(0.89,min(1,l*1.1+0.08),s*0.85), creme=lambda h,l,s: rampa_lum(l,FERRO))
    E['abyssal_greatsword']=recolorir(esp, roxo=lambda h,l,s: hls(0.75,l*0.55,s*0.35) if l<0.62 else hls(0.76,l*0.8,0.9), creme=lambda h,l,s: rampa_lum(l*0.7,PRETO))
    E['crystal_katana']=recolorir(esp, roxo=lambda h,l,s: hls(0.76,min(0.97,0.55+l*0.45),s*0.3), creme=lambda h,l,s: rampa_lum(l*0.8,PRETO))
    E['geode_scimitar']=recolorir(esp, roxo=lambda h,l,s: hls(h,l*0.85,s), creme=lambda h,l,s: rampa_lum(l,CALC))
    est=recolorir(esp, roxo=lambda h,l,s: hls(0.66,l*0.8,s*0.85), creme=lambda h,l,s: rampa_lum(l,OURO))
    E['stellar_edge']=pontos(est,[(21,7),(17,12),(13,16),(24,4)])
    E['amethyst_tome']=recolorir(ld('amethyst_grimoire'), roxo=lambda h,l,s: hls(0.70,l,s), creme=lambda h,l,s: rampa_lum(l,OURO))
    arco, flecha=ld('amethyst_bow'), ld('amethyst_arrow')
    for i,d in enumerate((3,5,7)):
        E[f'amethyst_bow_pulling_{i}']=colar(arco, flecha, -d, d, 0.85)
    besta=ld('amethyst_crossbow_standby')
    for k in ('amethyst_crossbow','amethyst_crossbow_pulling_0','amethyst_crossbow_pulling_1','amethyst_crossbow_pulling_2'): E[k]=besta
    E['amethyst_crossbow_arrow']=colar(besta, flecha, 2, -2, 0.75)
    E['amethyst_crossbow_firework']=colar(besta, flecha, 2, -2, 0.75, tint=(255,90,80))
    return E
