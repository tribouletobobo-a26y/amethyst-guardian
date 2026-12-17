# Faixas de título das seções do README (estilo do mod). Rode da raiz do projeto: python3 tools/pagina/secoes.py
import sys, random, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='src/main/resources/assets/amethystguardian/textures/item/'
OUT='docs/img/secoes/'; os.makedirs(OUT,exist_ok=True)
sys.path.insert(0,'tools'); import combo_render as c
def key(img):
    a=np.array(img).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>150)&(b>150)&(r-g>95)&(b-g>95)
    return Image.fromarray(np.dstack([np.array(img),np.where(m,0,255).astype(np.uint8)]),'RGBA')
thumbs={}
thumbs['colosso']=key(c.render('idle',1.0,'idle',1.0,yaw=25,pitch=8,size=(240,240),scale=2.4,center=(0,24,-2),bg=(255,0,255)))
for k in ('model','anim','render'): sys.modules.pop(k,None)
sys.path.insert(0,'tools/foice'); import render as fr
thumbs['foice']=key(fr.render(None,0,yaw=90,pitch=0,size=(240,240),scale=2.6,center=(0,14,-8),bg=(255,0,255)))
for k in ('model','anim','render'): sys.modules.pop(k,None)
sys.path.insert(0,'tools/modelo_v3'); import render as gr
thumbs['guardiao']=key(gr.render('fly',0.3,yaw=-25,pitch=10,size=(240,240),scale=6.5,center=(0,15,1),bg=(255,0,255)))
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def pixel_text(txt, px=4, size=17, color=(242,232,255)):
    f=ImageFont.truetype(BOLD,size); w=int(f.getlength(txt))+4; h=size+8
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((2,1),txt,fill=255,font=f)
    m=m.point(lambda v:255 if v>110 else 0).resize((w*px,h*px),Image.NEAREST)
    sh=Image.new('RGBA',m.size,(40,20,70,255)); col=Image.new('RGBA',m.size,color+(255,))
    out=Image.new('RGBA',(m.width+px,m.height+px),(0,0,0,0)); out.paste(sh,(px,px),m); out.paste(col,(0,0),m); return out
def header(slug,title,sub,icon):
    W,H=1280,150; rng=random.Random(sum(map(ord,slug)))
    im=Image.new('RGB',(W,H),(21,15,32)); d=ImageDraw.Draw(im)
    for x in range(0,W,8):
        for y in range(0,H,8):
            v=rng.random()
            if v<0.10: d.rectangle((x,y,x+7,y+7),fill=(29,21,44))
            elif v<0.13: d.rectangle((x,y,x+7,y+7),fill=(36,26,56))
    for _ in range(18):
        x=rng.randint(1050,W-20); h=rng.randint(16,64); w=rng.choice((8,12,16)); y=H-h
        col=rng.choice([(122,79,208),(150,104,230),(199,155,255)])
        d.rectangle((x,y,x+w,H),fill=col); d.rectangle((x,y,x+w//2-1,H),fill=tuple(min(255,int(v*1.15)) for v in col))
        d.rectangle((x+2,y-6,x+w-2,y),fill=(230,210,255))
    d.rectangle((0,H-4,W,H),fill=(199,155,255))
    if icon in thumbs: ic=thumbs[icon].copy(); ic.thumbnail((132,132))
    else: ic=Image.open(T+icon+'.png').convert('RGBA').resize((96,96),Image.NEAREST)
    box=Image.new('RGBA',(124,124),(38,28,60,255)); ImageDraw.Draw(box).rectangle((0,0,123,123),outline=(199,155,255),width=4)
    im.paste(box,(28,13),box); im.paste(ic,(28+62-ic.width//2,13+62-ic.height//2),ic)
    t=pixel_text(title); im.paste(t,(176,24),t)
    ImageDraw.Draw(im).text((180,106),sub,fill=(190,175,220),font=ImageFont.truetype(REG,22))
    im.save(OUT+slug+'.png')
H=[('destaques','Destaques','Tudo o que o mod adiciona ao seu mundo','arcane_crystal'),
   ('downloads','Downloads','Baixe o .jar e jogue','geode_seal'),
   ('instalacao','Instalação','Fabric + GeckoLib em 3 passos','crystal_essence_icon'),
   ('tutorial','Tutorial','Do ritual de invocação ao chefe final','amethyst_grimoire'),
   ('guardiao','Guardião de Ametista','Seu companheiro de cristal','guardiao'),
   ('colosso','Colosso de Ametista','O chefe que dorme no santuário','colosso'),
   ('foice','Foice de Ametista','A arma do Colosso, agora sua','foice'),
   ('santuario','Santuário do Geodo','Estrutura subterrânea gerada no mundo','amethyst_altar'),
   ('equipamentos','Equipamentos','Armaduras, armas, magia e blocos','amethyst_blade'),
   ('acessorios','Acessórios','Anel, bracelete e amuleto','amethyst_ring'),
   ('teclas','Teclas e comandos','Atalhos do Guardião e comandos de operador','amethyst_tome'),
   ('versoes','Versões','O que mudou em cada versão','amethyst_totem'),
   ('faq','Perguntas frequentes','Dúvidas comuns','amethyst_orb'),
   ('licenca','Licença e créditos','oBobo_kk · Triboulet o Bobo','regal_core')]
for h in H: header(*h)
print(len(H),'faixas')
