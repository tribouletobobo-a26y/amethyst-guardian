import math
ANIMS={}
def anim(name,length,loop):
    a=dict(length=length,loop=loop,bones={}); ANIMS[name]=a; return a
def kf(a,bn,ch,keys): a['bones'].setdefault(bn,{})[ch]=[(round(t,4),[round(v,3) for v in val]) for t,val in keys]
def wave(a,bn,ch,axis,amp,phase=0,cycles=1,base=(0,0,0),n=12):
    keys=[]
    for i in range(n*cycles+1):
        t=a['length']*i/(n*cycles); v=list(base)
        v[axis]+=amp*math.sin(2*math.pi*(cycles*t/a['length'])+phase)
        keys.append((t,v))
    kf(a,bn,ch,keys)
def waves(a,bn,ch,comps,base=(0,0,0),n=24):
    """comps = [(eixo, amplitude, fase, ciclos)]"""
    keys=[]
    for i in range(n+1):
        t=a['length']*i/n; v=list(base)
        for ax,amp,ph,cy in comps: v[ax]+=amp*math.sin(2*math.pi*cy*i/n+ph)
        keys.append((t,v))
    kf(a,bn,ch,keys)

HIDDEN=(0,0,0); SHOW=(0,0,-0.62)
def swap(a,bn,spans):
    """mostra uma expressao escondida durante os intervalos dados"""
    L=a['length']; keys=[(0,HIDDEN)]
    for s,e in spans:
        if s<=0: keys=[(0,SHOW)]
        else: keys+= [(s-0.01,HIDDEN),(s,SHOW)]
        if e>=L: keys+=[(L,SHOW)]
        else: keys+=[(e,SHOW),(e+0.01,HIDDEN)]
    if keys[-1][0]<L: keys.append((L,keys[-1][1]))
    kf(a,bn,'position',keys)
def face(a,closed=(),happy=(),fierce=(),mouth=()):
    for s in 'rl':
        swap(a,'eye_closed_'+s,closed); swap(a,'eye_happy_'+s,happy); swap(a,'eye_fierce_'+s,fierce)
    # a boca aberta sai um pouco mais para frente
    L=a['length']; swap(a,'mouth_open',mouth)
    a['bones']['mouth_open']['position']=[(t,[0,0,-0.75 if v[2] else 0]) for t,v in a['bones']['mouth_open']['position']]

def sym(a,bn,keys):
    """asas/orelhas espelhadas: keys da direita (rx,ry,rz)"""
    kf(a,bn+'_r','rotation',keys)
    kf(a,bn+'_l','rotation',[(t,(v[0],-v[1],-v[2])) for t,v in keys])
def symwave(a,bn,comps,base=(0,0,0),n=24):
    keys=[]
    for i in range(n+1):
        t=a['length']*i/n; v=list(base)
        for ax,amp,ph,cy in comps: v[ax]+=amp*math.sin(2*math.pi*cy*i/n+ph)
        keys.append((t,v))
    sym(a,bn,keys)

def glints(a,cy=2):
    waves(a,'gem','scale',[(0,.07,0,cy),(1,.07,0,cy),(2,.07,0,cy)],(1,1,1))

# PARADO no chao
a=anim('idle',4.0,True)
waves(a,'body','position',[(1,.3,0,2)])
waves(a,'head','rotation',[(0,2.5,0,1),(2,3,1.2,1)],(3,0,0))
waves(a,'head','position',[(1,.25,-.8,2)])
waves(a,'tail1','rotation',[(1,9,0,1)])
waves(a,'tail2','rotation',[(1,11,-.9,1),(0,3,0,2)])
waves(a,'tail3','rotation',[(1,13,-1.8,1)])
symwave(a,'wing',[(2,4,0,2)],(0,-14,12))
symwave(a,'wing_tip',[(2,3,-.8,2)],(0,-24,-14))
sym(a,'ear',[(0,(0,0,0)),(2.2,(0,0,0)),(2.32,(0,0,12)),(2.44,(0,0,-4)),(2.56,(0,0,8)),(2.75,(0,0,0)),(4,(0,0,0))])
glints(a)
face(a,closed=[(1.5,1.62),(3.3,3.42),(3.52,3.62)])

# ANDANDO
a=anim('run',0.8,True)
for n,ph in (('leg_fr',0),('leg_hl',0),('leg_fl',math.pi),('leg_hr',math.pi)):
    waves(a,n,'rotation',[(0,28,ph,1)])
    keys=[(0.8*i/16,(0,max(0,math.cos(2*math.pi*i/16+ph))*1.2,0)) for i in range(17)]
    kf(a,n,'position',keys)
waves(a,'body','position',[(1,.45,0,2)])
waves(a,'body','rotation',[(2,2.5,0,1)])
waves(a,'head','rotation',[(0,3,.5,2),(2,-2,0,1)],(2,0,0))
waves(a,'tail1','rotation',[(1,14,0,1)])
waves(a,'tail2','rotation',[(1,16,-1,1)])
waves(a,'tail3','rotation',[(1,18,-2,1)])
symwave(a,'wing',[(2,7,0,2)],(0,-18,0))
symwave(a,'wing_tip',[(2,6,-1,2)],(0,-28,-6))
symwave(a,'ear',[(2,6,-1,2)])
glints(a)
face(a,closed=[])

# PAIRANDO
a=anim('wing_flap',0.9,True)
waves(a,'root','position',[(1,1.3,math.pi,1)],(0,1.5,0))
waves(a,'body','rotation',[(0,3,.6,1)],(6,0,0))
waves(a,'head','rotation',[(0,3,-.4,1)],(-6,0,0))
symwave(a,'wing',[(2,36,0,1),(1,6,1.57,1)],(0,22,-6))
symwave(a,'wing_tip',[(2,30,-1.1,1),(0,8,-.5,1)],(0,16,6))
symwave(a,'ear',[(2,8,-1.3,1)])
for n,ph,b in (('leg_fr',0,18),('leg_fl',.6,18),('leg_hr',1.2,-22),('leg_hl',1.8,-22)):
    waves(a,n,'rotation',[(0,7,ph,1)],(b,0,0))
waves(a,'tail1','rotation',[(0,7,-.8,1),(1,6,0,1)],(-6,0,0))
waves(a,'tail2','rotation',[(0,9,-1.6,1),(1,8,-.8,1)])
waves(a,'tail3','rotation',[(0,11,-2.4,1)])
glints(a,1)
face(a,closed=[])

# VOANDO
a=anim('fly',1.0,True)
waves(a,'root','position',[(1,1.5,math.pi,1)],(0,1.5,0))
waves(a,'root','rotation',[(0,2,.5,1),(2,1.5,0,1)],(-12,0,0))
waves(a,'head','rotation',[(0,3,-.5,1)],(12,0,0))
symwave(a,'wing',[(2,46,0,1),(1,10,1.57,1)],(0,20,-4))
symwave(a,'wing_tip',[(2,36,-1.2,1),(0,10,-.6,1)],(0,14,4))
symwave(a,'ear',[(2,7,-1.2,1)],(0,18,0))
for n,b in (('leg_fr',-42),('leg_fl',-42),('leg_hr',-55),('leg_hl',-55)):
    waves(a,n,'rotation',[(0,6,-1,1)],(b,0,0))
waves(a,'tail1','rotation',[(0,8,-1,1)],(4,0,0))
waves(a,'tail2','rotation',[(0,10,-1.9,1)],(-20,0,0))
waves(a,'tail3','rotation',[(0,13,-2.8,1)],(-26,0,0))
glints(a,1)
face(a,closed=[])

# SENTADO (modo Ficar)
a=anim('sit',4.0,True)
kf(a,'body','rotation',[(0,(18,0,0)),(4,(18,0,0))])
waves(a,'body','position',[(1,.25,0,2)],(0,-2.2,0))
for n in ('leg_fr','leg_fl'):
    kf(a,n,'position',[(0,(0,0,0)),(4,(0,0,0))])
for n,x in (('leg_hr',.9),('leg_hl',-.9)):
    kf(a,n,'rotation',[(0,(82,0,0)),(4,(82,0,0))]); kf(a,n,'position',[(0,(x,-5.6,-.5)),(4,(x,-5.6,-.5))])
waves(a,'head','rotation',[(0,2,0,1),(2,7,0,1)],(-14,0,0))
kf(a,'tail1','rotation',[(0,(-26,24,0)),(4,(-26,24,0))])
waves(a,'tail2','rotation',[(1,6,0,1)],(-28,26,0))
waves(a,'tail3','rotation',[(1,10,-1,1)],(-30,30,0))
symwave(a,'wing',[(2,3,0,2)],(0,-30,-10))
symwave(a,'wing_tip',[(2,2,-.8,2)],(0,-42,-10))
sym(a,'ear',[(0,(0,0,0)),(1,(0,0,-8)),(2.5,(0,0,-8)),(3,(0,0,0)),(4,(0,0,0))])
glints(a,3)
face(a,happy=[(1.0,2.6)],closed=[(3.4,3.55)])

# CARINHO / troca de modo
a=anim('happy',1.6,False)
kf(a,'root','position',[(0,(0,0,0)),(.15,(0,-.8,0)),(.45,(0,5,0)),(.75,(0,0,0)),(.9,(0,-.5,0)),(1.1,(0,2.5,0)),(1.35,(0,0,0)),(1.6,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.35,(12,0,10)),(.8,(4,0,-10)),(1.2,(10,0,6)),(1.6,(0,0,0))])
sym(a,'wing',[(0,(0,-10,0)),(.2,(0,0,-24)),(.45,(0,8,30)),(.7,(0,0,-16)),(1.05,(0,6,24)),(1.6,(0,-10,0))])
sym(a,'wing_tip',[(0,(0,-20,-6)),(.45,(0,8,18)),(.7,(0,0,-12)),(1.05,(0,6,14)),(1.6,(0,-20,-6))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.25,(0,26,0)),(.55,(0,-26,0)),(.85,(0,22,0)),(1.15,(0,-18,0)),(1.6,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.45,(1.45,1.45,1.45)),(.9,(1,1,1)),(1.6,(1,1,1))])
face(a,happy=[(.1,1.45)],mouth=[(.3,1.1)])

# ATAQUE corpo a corpo
a=anim('attack',0.8,False)
kf(a,'root','position',[(0,(0,0,0)),(.2,(0,0,2.5)),(.36,(0,1.5,-6)),(.5,(0,0,-4)),(.8,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.2,(9,0,0)),(.36,(-10,0,0)),(.8,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.2,(16,0,0)),(.36,(-20,0,0)),(.5,(-10,0,0)),(.8,(0,0,0))])
sym(a,'wing',[(0,(0,0,0)),(.2,(0,0,26)),(.36,(0,-20,-22)),(.8,(0,0,0))])
for n in ('leg_fr','leg_fl'):
    kf(a,n,'rotation',[(0,(0,0,0)),(.2,(-20,0,0)),(.36,(55,0,0)),(.8,(0,0,0))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.2,(-14,0,0)),(.4,(20,0,0)),(.8,(0,0,0))])
face(a,fierce=[(.08,.7)],mouth=[(.28,.55)])

# ATAQUE magico (18 ticks = 0.9s ate o disparo)
a=anim('magic_attack',1.6,False)
kf(a,'root','position',[(0,(0,0,0)),(.4,(0,1.5,1)),(.88,(0,2,2)),(.98,(0,1,-3)),(1.2,(0,.5,-1)),(1.6,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.5,(12,0,0)),(.88,(15,0,0)),(.98,(-7,0,0)),(1.6,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.5,(6,0,0)),(.88,(10,0,0)),(.98,(-22,0,0)),(1.25,(-8,0,0)),(1.6,(0,0,0))])
sym(a,'wing',[(0,(0,0,0)),(.4,(0,22,34)),(.88,(0,26,42)),(.98,(0,0,-18)),(1.25,(0,6,6)),(1.6,(0,0,0))])
sym(a,'wing_tip',[(0,(0,0,0)),(.4,(0,18,12)),(.88,(0,20,18)),(1.0,(0,0,-22)),(1.6,(0,0,0))])
sym(a,'ear',[(0,(0,0,0)),(.5,(0,20,14)),(.9,(0,24,18)),(1.6,(0,0,0))])
kf(a,'charge','position',[(0,(0,0,0)),(.05,(0,-.5,-9)),(.9,(0,-.5,-10)),(.95,(0,-.5,-14)),(.97,(0,0,0)),(1.6,(0,0,0))])
kf(a,'charge','scale',[(0,(.1,.1,.1)),(.3,(.9,.9,.9)),(.45,(.7,.7,.7)),(.65,(1.4,1.4,1.4)),(.75,(1.15,1.15,1.15)),(.9,(1.9,1.9,1.9)),(.97,(.1,.1,.1)),(.99,(1,1,1)),(1.6,(1,1,1))])
kf(a,'charge','rotation',[(0,(0,0,0)),(.9,(0,0,540)),(1.6,(0,0,540))])
kf(a,'gem','scale',[(0,(1,1,1)),(.88,(1.5,1.5,1.5)),(1.05,(1,1,1)),(1.6,(1,1,1))])
face(a,fierce=[(.1,1.35)],mouth=[(.2,1.2)])

# ================= HABILIDADES =================
# NOVA: agacha, junta energia na gema, explode com as asas abertas (impacto ~0.45s)
a=anim('skill_nova',1.2,False)
kf(a,'root','rotation',[(0,(0,0,0)),(.3,(0,0,0)),(.7,(0,360,0)),(1.2,(0,360,0))])
kf(a,'root','position',[(0,(0,0,0)),(.3,(0,-1.6,0)),(.45,(0,3.5,0)),(.7,(0,0,0)),(1.2,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.3,(14,0,0)),(.45,(-10,0,0)),(1.2,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.3,(-12,0,0)),(.45,(14,0,0)),(1.2,(0,0,0))])
sym(a,'wing',[(0,(0,-12,12)),(.3,(0,-20,-6)),(.45,(0,30,52)),(.85,(0,24,38)),(1.2,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.45,(0,26,22)),(.85,(0,20,16)),(1.2,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.45,(0,22,22)),(1.2,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.15,(1.2,1.2,1.2)),(.3,(1.7,1.7,1.7)),(.45,(2.2,2.2,2.2)),(.7,(1,1,1)),(1.2,(1,1,1))])
for n in ('leg_fr','leg_fl','leg_hr','leg_hl'):
    kf(a,n,'rotation',[(0,(0,0,0)),(.3,(-14,0,0)),(.45,(10,0,0)),(1.2,(0,0,0))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.45,(-16,0,0)),(1.2,(0,0,0))])
face(a,fierce=[(.1,.95)],mouth=[(.4,.8)])

# RAJADA: cabeca recua, 3 estocadas para frente com a orbe piscando em cada tiro
a=anim('skill_burst',1.3,False)
kf(a,'root','position',[(0,(0,0,0)),(.3,(0,1,2)),(.45,(0,1,-1)),(.6,(0,1,2)),(.75,(0,1,-1)),(.9,(0,1,2)),(1.05,(0,1,-1)),(1.3,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.3,(10,0,0)),(1.05,(10,0,0)),(1.3,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.3,(18,0,0)),(.4,(-10,0,0)),(.55,(18,0,0)),(.7,(-10,0,0)),(.85,(18,0,0)),(1.0,(-10,0,0)),(1.3,(0,0,0))])
sym(a,'wing',[(0,(0,-12,12)),(.3,(0,10,34)),(1.1,(0,10,34)),(1.3,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.3,(0,14,14)),(1.1,(0,14,14)),(1.3,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.3,(0,18,16)),(1.1,(0,18,16)),(1.3,(0,0,0))])
kf(a,'charge','position',[(0,(0,0,0)),(.04,(0,-.5,-9)),(1.1,(0,-.5,-9)),(1.14,(0,0,0)),(1.3,(0,0,0))])
kf(a,'charge','scale',[(0,(.1,.1,.1)),(.28,(1.2,1.2,1.2)),(.4,(.5,.5,.5)),(.55,(1.2,1.2,1.2)),(.7,(.5,.5,.5)),(.85,(1.2,1.2,1.2)),(1.0,(.5,.5,.5)),(1.1,(.1,.1,.1)),(1.3,(.1,.1,.1))])
kf(a,'gem','scale',[(0,(1,1,1)),(.3,(1.5,1.5,1.5)),(1.1,(1.3,1.3,1.3)),(1.3,(1,1,1))])
face(a,fierce=[(.08,1.15)],mouth=[(.15,1.1)])

# INVESTIDA: corpo na horizontal, asas para tras, pernas recolhidas, cauda esticada
a=anim('skill_dash',0.9,False)
kf(a,'root','position',[(0,(0,0,0)),(.12,(0,.5,1.5)),(.2,(0,1.5,-3)),(.7,(0,1.5,-3)),(.9,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.12,(-8,0,0)),(.22,(52,0,0)),(.7,(52,0,0)),(.9,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.22,(-40,0,0)),(.7,(-40,0,0)),(.9,(0,0,0))])
sym(a,'wing',[(0,(0,-12,12)),(.12,(0,10,40)),(.22,(0,-52,10)),(.7,(0,-52,10)),(.9,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.22,(0,-40,-6)),(.7,(0,-40,-6)),(.9,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.22,(0,-30,-14)),(.7,(0,-30,-14)),(.9,(0,0,0))])
for n,b in (('leg_fr',-50),('leg_fl',-50),('leg_hr',-60),('leg_hl',-60)):
    kf(a,n,'rotation',[(0,(0,0,0)),(.22,(b,0,0)),(.7,(b,0,0)),(.9,(0,0,0))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.22,(-48,0,0)),(.7,(-48,0,0)),(.9,(0,0,0))])
kf(a,'tail2','rotation',[(0,(0,0,0)),(.22,(-14,0,0)),(.7,(-14,0,0)),(.9,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.22,(1.5,1.5,1.5)),(.7,(1.5,1.5,1.5)),(.9,(1,1,1))])
face(a,fierce=[(.08,.8)])

# BENCAO: sobe suavemente, asas ergue em arco, olhos fechados e feliz, gema pulsa
a=anim('skill_heal',2.0,False)
kf(a,'root','position',[(0,(0,0,0)),(.5,(0,4,0)),(1.5,(0,4.6,0)),(2.0,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.5,(-22,0,0)),(1.5,(-24,0,0)),(2.0,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.5,(-10,0,0)),(1.5,(-10,0,0)),(2.0,(0,0,0))])
sym(a,'wing',[(0,(0,-12,12)),(.5,(0,14,56)),(1.0,(0,14,40)),(1.5,(0,14,56)),(2.0,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.5,(0,16,30)),(1.0,(0,16,16)),(1.5,(0,16,30)),(2.0,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.5,(0,20,20)),(1.0,(0,20,6)),(1.5,(0,20,20)),(2.0,(0,0,0))])
for n in ('leg_fr','leg_fl'): kf(a,n,'rotation',[(0,(0,0,0)),(.5,(-18,0,0)),(1.5,(-18,0,0)),(2.0,(0,0,0))])
for n in ('leg_hr','leg_hl'): kf(a,n,'rotation',[(0,(0,0,0)),(.5,(24,0,0)),(1.5,(24,0,0)),(2.0,(0,0,0))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.5,(10,0,0)),(1.5,(10,0,0)),(2.0,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.4,(1.5,1.5,1.5)),(.8,(1.1,1.1,1.1)),(1.2,(1.7,1.7,1.7)),(1.6,(1.1,1.1,1.1)),(2.0,(1,1,1))])
face(a,happy=[(.15,1.85)])

# TEMPESTADE: voa alto, asas totalmente abertas, orbe gigante gira sobre a crista, descarga ao final
a=anim('skill_storm',2.6,False)
kf(a,'root','position',[(0,(0,0,0)),(.6,(0,7,0)),(2.0,(0,7.6,0)),(2.6,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.6,(-14,0,0)),(2.0,(-14,0,0)),(2.6,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.6,(-30,0,0)),(2.0,(-30,0,0)),(2.2,(10,0,0)),(2.6,(0,0,0))])
symwave(a,'wing',[(2,10,0,5)],(0,12,50))
symwave(a,'wing_tip',[(2,8,-1,5)],(0,14,26))
sym(a,'ear',[(0,(0,0,0)),(.6,(0,24,24)),(2.0,(0,24,24)),(2.6,(0,0,0))])
for n in ('leg_fr','leg_fl'): kf(a,n,'rotation',[(0,(0,0,0)),(.6,(-24,0,0)),(2.0,(-24,0,0)),(2.6,(0,0,0))])
for n in ('leg_hr','leg_hl'): kf(a,n,'rotation',[(0,(0,0,0)),(.6,(30,0,0)),(2.0,(30,0,0)),(2.6,(0,0,0))])
kf(a,'charge','position',[(0,(0,0,0)),(.15,(0,0,0)),(.6,(0,17,5)),(2.0,(0,18,5)),(2.15,(0,18,-10)),(2.2,(0,0,0)),(2.6,(0,0,0))])
kf(a,'charge','scale',[(0,(.1,.1,.1)),(.6,(1.6,1.6,1.6)),(1.3,(2.4,2.4,2.4)),(2.0,(3.0,3.0,3.0)),(2.2,(.1,.1,.1)),(2.6,(.1,.1,.1))])
kf(a,'charge','rotation',[(0,(0,0,0)),(2.0,(0,0,1080)),(2.6,(0,0,1080))])
kf(a,'gem','scale',[(0,(1,1,1)),(.6,(1.6,1.6,1.6)),(2.0,(2.0,2.0,2.0)),(2.4,(1,1,1)),(2.6,(1,1,1))])
face(a,fierce=[(.1,2.3)],mouth=[(.6,2.0)])

# ESCUDO: encolhe, cruza as asas a frente do corpo como casulo, gema brilha forte
a=anim('skill_shield',0.9,False)
kf(a,'root','position',[(0,(0,0,0)),(.2,(0,-1,0)),(.4,(0,1.5,0)),(.9,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.2,(8,0,0)),(.4,(-4,0,0)),(.9,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.2,(14,0,0)),(.4,(-8,0,0)),(.9,(0,0,0))])
sym(a,'wing',[(0,(0,-12,12)),(.2,(0,-30,-30)),(.4,(0,40,46)),(.9,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.2,(0,-40,-30)),(.4,(0,30,26)),(.9,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.2,(0,-14,-10)),(.4,(0,18,18)),(.9,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.2,(1.8,1.8,1.8)),(.4,(2.3,2.3,2.3)),(.9,(1,1,1))])
kf(a,'root','rotation',[(0,(0,0,0)),(.2,(0,0,0)),(.6,(0,360,0)),(.9,(0,360,0))])
face(a,fierce=[(.05,.8)])

# AURA: sobe, abre bracos/asas largos, ondula as asas e pulsa a gema (runas ao redor)
a=anim('skill_aura',1.5,False)
kf(a,'root','position',[(0,(0,0,0)),(.35,(0,3,0)),(1.15,(0,3.4,0)),(1.5,(0,0,0))])
kf(a,'body','rotation',[(0,(0,0,0)),(.35,(-12,0,0)),(1.15,(-12,0,0)),(1.5,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.35,(-26,0,0)),(1.15,(-26,0,0)),(1.5,(0,0,0))])
symwave(a,'wing',[(2,8,0,5)],(0,16,52))
symwave(a,'wing_tip',[(2,8,-1,5)],(0,14,24))
sym(a,'ear',[(0,(0,0,0)),(.35,(0,22,22)),(1.15,(0,22,22)),(1.5,(0,0,0))])
for n in ('leg_fr','leg_fl'): kf(a,n,'rotation',[(0,(0,0,0)),(.35,(-30,0,0)),(1.15,(-30,0,0)),(1.5,(0,0,0))])
for n in ('leg_hr','leg_hl'): kf(a,n,'rotation',[(0,(0,0,0)),(.35,(20,0,0)),(1.15,(20,0,0)),(1.5,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.3,(1.6,1.6,1.6)),(.6,(1.2,1.2,1.2)),(.9,(1.9,1.9,1.9)),(1.2,(1.2,1.2,1.2)),(1.5,(1,1,1))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.4,(0,24,0)),(.9,(0,-24,0)),(1.5,(0,0,0))])
face(a,happy=[(.1,1.3)])

# LEVEL UP: pulo, giro de 360 graus, asas abertas, gema grande
a=anim('levelup',1.6,False)
kf(a,'root','position',[(0,(0,0,0)),(.18,(0,-1,0)),(.55,(0,6,0)),(1.0,(0,6.5,0)),(1.4,(0,0,0)),(1.6,(0,0,0))])
kf(a,'root','rotation',[(0,(0,0,0)),(.2,(0,0,0)),(1.2,(0,360,0)),(1.6,(0,360,0))])
sym(a,'wing',[(0,(0,-12,12)),(.2,(0,0,-10)),(.55,(0,18,54)),(1.0,(0,14,40)),(1.4,(0,-12,12)),(1.6,(0,-12,12))])
sym(a,'wing_tip',[(0,(0,-24,-14)),(.55,(0,20,24)),(1.0,(0,16,16)),(1.4,(0,-24,-14)),(1.6,(0,-24,-14))])
sym(a,'ear',[(0,(0,0,0)),(.55,(0,18,20)),(1.4,(0,0,0)),(1.6,(0,0,0))])
kf(a,'head','rotation',[(0,(0,0,0)),(.55,(-18,0,0)),(1.2,(-10,0,0)),(1.6,(0,0,0))])
kf(a,'gem','scale',[(0,(1,1,1)),(.3,(1.4,1.4,1.4)),(.7,(2.0,2.0,2.0)),(1.2,(1.4,1.4,1.4)),(1.6,(1,1,1))])
kf(a,'tail1','rotation',[(0,(0,0,0)),(.4,(0,30,0)),(.9,(0,-30,0)),(1.3,(0,20,0)),(1.6,(0,0,0))])
face(a,happy=[(.1,1.5)],mouth=[(.5,1.2)])
