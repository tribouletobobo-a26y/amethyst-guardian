import json, uuid, base64, io, os
from model import *
from anim import ANIMS
import sys; OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/colossus_out'; os.makedirs(OUT,exist_ok=True)
def r(v): return round(v*S,4)
def fl(rot): return [-rot[0],-rot[1],rot[2]]
FACES=('north','east','south','west','up','down')
def geouv(c):
    d={}
    for fn,(u,v,w,h) in c['uv'].items():
        if fn=='up': d[fn]={'uv':[u+w,v+h],'uv_size':[-w,-h]}
        elif fn=='down': d[fn]={'uv':[u+w,v],'uv_size':[-w,h]}
        else: d[fn]={'uv':[u,v],'uv_size':[w,h]}
    return d
# ---- geo ----
bones=[]
for b in BONES:
    o={'name':b['name']}
    if b['parent']: o['parent']=b['parent']
    o['pivot']=[-r(b['pivot'][0]),r(b['pivot'][1]),r(b['pivot'][2])]
    if any(b['rot']): o['rotation']=fl(b['rot'])
    cs=[]
    for c in b['cubes']:
        x,y,z=c['f']; w,h,d=c['s']
        k={'origin':[r(-(x+w)),r(y),r(z)],'size':[r(w),r(h),r(d)]}
        if c['rot']:
            k['pivot']=[-r(c['piv'][0]),r(c['piv'][1]),r(c['piv'][2])]; k['rotation']=fl(c['rot'])
        k['uv']=geouv(c); cs.append(k)
    if cs: o['cubes']=cs
    bones.append(o)
geo={'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.amethyst_colossus',
 'texture_width':TW,'texture_height':TH,'visible_bounds_width':5,'visible_bounds_height':5,'visible_bounds_offset':[0,1.6,0]},'bones':bones}]}
json.dump(geo,open(OUT+'/amethyst_colossus.geo.json','w'),indent=1)
# ---- animacoes ----
def conv(ch,v):
    if ch=='rotation': return [-v[0],-v[1],v[2]]
    if ch=='position': return [-v[0]*S,v[1]*S,v[2]*S]
    return list(v)
ga={'format_version':'1.8.0','animations':{}}
for n,a in ANIMS.items():
    bo={}
    for bn,chs in a['bones'].items():
        bo[bn]={}
        for ch,keys in chs.items():
            bo[bn][ch]={str(t):{'vector':[round(x,3) for x in conv(ch,v)],'easing':'linear' if ch!='scale' else 'linear'} for t,v in keys}
    d={'animation_length':a['length'],'bones':bo}
    if a['loop']: d['loop']=True
    ga['animations']['animation.amethyst_colossus.'+n]=d
json.dump(ga,open(OUT+'/amethyst_colossus.animation.json','w'),indent=1)
# ---- texturas ----
tex.save(OUT+'/amethyst_colossus.png'); glow.save(OUT+'/amethyst_colossus_glowmask.png')
# ---- bbmodel ----
U=lambda:str(uuid.uuid4())
bb_tex_uuid=U()
buf=io.BytesIO(); tex.save(buf,'PNG'); b64='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
elements=[]; groups={}
for b in BONES:
    groups[b['name']]=dict(name=b['name'],origin=[r(b['pivot'][0]),r(b['pivot'][1]),r(b['pivot'][2])],rotation=b['rot'],color=3,uuid=U(),export=True,isOpen=True,visibility=True,locked=False,autouv=0,children=[])
# bbmodel esta em unidades de design (sem escala): ajuste final do tamanho e feito no export do geo
for b in BONES:
    g=groups[b['name']]
    for i,c in enumerate(b['cubes']):
        x,y,z=c['f']; w,h,d=c['s']; eu=U()
        faces={}
        for fn in FACES:
            if fn in c['uv']:
                u,v,fw,fh=c['uv'][fn]; faces[fn]={'uv':[u,v,u+fw,v+fh],'texture':0}
            else: faces[fn]={'uv':[0,0,0,0],'texture':None}
        e=dict(name=f"{b['name']}_{i}",box_uv=False,rescale=False,locked=False,light_emission=0,render_order='default',allow_mirror_modeling=True,
               from_=[r(x),r(y),r(z)],to=[r(x+w),r(y+h),r(z+d)],autouv=0,color=i%8,origin=[r(p) for p in c['piv']],faces=faces,type='cube',uuid=eu)
        if c['rot']: e['rotation']=c['rot']
        e['from']=e.pop('from_'); elements.append(e); g['children'].append(eu)
def tree(name):
    g=groups[name]; kids=[tree(b['name']) for b in BONES if b['parent']==name]
    o={k:v for k,v in g.items() if k!='children'}; o['children']=g['children']+kids; return o
outliner=[tree(b['name']) for b in BONES if not b['parent']]
anims=[]
for n,a in ANIMS.items():
    an={}
    for bn,chs in a['bones'].items():
        kfs=[]
        for ch,keys in chs.items():
            for t,v in keys:
                cv=conv(ch,v)
                kfs.append(dict(channel=ch,data_points=[dict(x=round(cv[0],3),y=round(cv[1],3),z=round(cv[2],3))],uuid=U(),time=t,color=-1,interpolation='linear'))
        an[groups[bn]['uuid']]=dict(name=bn,type='bone',keyframes=kfs)
    anims.append(dict(uuid=U(),name='animation.amethyst_colossus.'+n,loop='loop' if a['loop'] else 'once',override=False,length=a['length'],snapping=20,selected=False,anim_time_update='',blend_weight='',start_delay='',loop_delay='',animators=an))
model=dict(meta=dict(format_version='4.10',model_format='bedrock',box_uv=False),name='amethyst_colossus',model_identifier='amethyst_colossus',
 visible_box=[3,3,1],variable_placeholders='',bedrock_animation_mode='entity',timeline_setups=[],unhandled_root_fields={},
 resolution=dict(width=TW,height=TH),elements=elements,outliner=outliner,
 textures=[dict(path='amethyst_colossus.png',name='amethyst_colossus.png',folder='',namespace='',id='0',width=TW,height=TH,uv_width=TW,uv_height=TH,particle=False,use_as_default=True,layers_enabled=False,sync_to_project='',render_mode='default',render_sides='auto',frame_time=1,frame_order_type='loop',frame_order='',frame_interpolate=False,visible=True,internal=True,saved=True,uuid=bb_tex_uuid,source=b64)],
 animations=anims)
json.dump(model,open(OUT+'/amethyst_colossus.bbmodel','w'))
print('ok',len(elements),'cubos',len(BONES),'ossos')
