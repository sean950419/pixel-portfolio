# Builds the 好香 festival diorama in Blender and exports it as GLB (+ a Cycles still).
import bpy, math, random, sys
from mathutils import Vector

random.seed(7)
OUT = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

MATS = {}
def mat(name, color, emit=0.0, rough=0.85, metal=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
    # sRGB hex -> linear
    lin = tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)
    b.inputs['Base Color'].default_value = (*lin,1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*lin,1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

def put(obj, m, name=None, parent=None):
    if m: obj.data.materials.append(m)
    if name: obj.name = name
    if parent: obj.parent = parent
    return obj

def box(size, loc, m, rot=(0,0,0), name=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return put(o, m, name, parent)

def cyl(r, d, loc, m, v=16, rot=(0,0,0), r2=None, name=None, parent=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=d, location=loc, rotation=rot)
    return put(bpy.context.object, m, name, parent)

def ico(r, loc, m, sub=1, scale=(1,1,1), name=None, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return put(o, m, name, parent)

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    S.collection.objects.link(o)
    if parent: o.parent = parent
    return o

SHU   = mat('shu',   '#d2452f', rough=.6)
KURO  = mat('kuro',  '#2b2320', rough=.7)
GRASS = mat('grass', '#a3c47f')
GRASS2= mat('grass2','#6fa055')
EARTH = mat('earth', '#9a6b47')
ROCK  = mat('rock',  '#7c6a5c')
STONE = mat('stone', '#b9b2a6')
WOOD  = mat('wood',  '#c8925a')
WOODD = mat('woodd', '#8a5a36')
WHITE = mat('white', '#f6efe2')
AI    = mat('ai',    '#26315f')
PINK  = mat('pink',  '#f4b6c6')
PINK2 = mat('pink2', '#eea0b5')
PINK3 = mat('pink3', '#f9cdd8')
WATER = mat('water', '#7fb7c9', rough=.15)
SNOW  = mat('snow',  '#ffffff')
FUJI  = mat('fuji',  '#6f86b6')
CLOUD = mat('cloud', '#ffffff')
LANT  = mat('lantern', '#ff6a48', emit=0.6, rough=.5)
LANTW = mat('lantern_w', '#fff1d6', emit=0.5, rough=.5)
GLOW  = mat('glow',  '#ffd28a', emit=3.0)
GOLD  = mat('gold',  '#d4a640', rough=.4, metal=.3)
DANGO = [mat('d1','#f6a8bb'), mat('d2','#fbf4ea'), mat('d3','#9cc77a')]

# ---------- models made by people (CC0): Quaternius and Kenney ----------
import mathutils
QF='/tmp/dl/godot-quaternius-ultimate-stylized-nature/ultimate-stylized-nature/sources/FBX/'
QG='/tmp/dl/free-low-poly-models/glb/'
RECOLOR={}
def imp(path, loc, height=None, width=None, rz=0.0, colors=None, name=None, parent=None):
    before=set(bpy.data.objects)
    if path.endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=path)
    else: bpy.ops.import_scene.gltf(filepath=path)
    new=[o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
    for o in new:
        if o.type!='MESH': continue
        for c in o.bound_box:
            w=o.matrix_world@Vector(c); mn=Vector(map(min,mn,w)); mx=Vector(map(max,mx,w))
    dims=mx-mn
    sc = height/dims.z if height else width/max(dims.x,dims.y)
    outer=empty(name or 'model', loc, parent); outer.rotation_euler=(0,0,rz)
    inner=empty((name or 'model')+'_mesh', (0,0,0), outer)
    inner.scale=(sc,sc,sc); inner.location=(-(mn.x+mx.x)/2*sc, -(mn.y+mx.y)/2*sc, -mn.z*sc)
    for o in new:
        if o.parent is None or o.parent not in new:
            mw=o.matrix_world.copy(); o.parent=inner; o.matrix_parent_inverse=mathutils.Matrix.Identity(4); o.matrix_world=mw
            # keep the imported world placement relative to inner
            o.matrix_world = inner.matrix_world @ mw
        if o.type=='MESH' and colors:
            for i,slot in enumerate(o.material_slots):
                if slot.material and slot.material.name.split('.')[0] in colors:
                    slot.material = colors[slot.material.name.split('.')[0]]
    return outer


# ================= 好香の祭り: a short festival street =================
# Blender coords: -Y is where the visitor starts, +Y walks toward the shrine.
random.seed(11)
STONE2 = mat('stone2','#a79f93'); PATH=mat('path','#c9b99c'); GRASSD=mat('ground','#7fa868')
PAPER = mat('paper','#fff3dc', emit=0.0, rough=.6)
NAMEL = mat('lantern_name','#fff1d6', emit=0.5, rough=.5)
BOARD = mat('board','#7a5233'); GREEN=mat('alien','#8fd46a'); EYE=mat('eye','#1e1916')
LEAF_P = mat('sakura_leaves','#f3b3c6'); LEAF_P2=mat('sakura_leaves2','#f7cbd7')
for m in (LEAF_P,LEAF_P2): m.use_backface_culling=False
BARK  = mat('bark','#6b4a3a'); BUSH=mat('bush','#5f8f4f'); FLOW=mat('flowers','#f7d6df'); ROCKQ=mat('rockq','#a49a8e')

# ground and street
cyl(19, .4, (0,0,-.2), GRASSD, v=40, name='ground')
box((3.4,23,.04),(0,-1,.02),PATH,name='street')
for y in range(-11,11):
    for x in (-1.1,0,1.1):
        if random.random()<.55: box((.9+random.random()*.15,.8,.05),(x+random.uniform(-.08,.08),y+.5,.04),STONE2,rot=(0,0,random.uniform(-.06,.06)))

def marker(name, loc, rz=0.0):
    e=empty(name, loc); e.rotation_euler=(0,0,rz); return e

# ---------- name lanterns: 好 香 on two huge chochin hanging from a wooden frame ----------
NF = empty('name_frame', (0,-6.2,0))
for sx in (-2.3,2.3): box((.16,.16,3.6),(sx,0,1.8),WOODD,parent=NF)
box((5.0,.18,.18),(0,0,3.55),WOODD,parent=NF)
box((5.4,.3,.12),(0,0,3.7),KURO,parent=NF)
try: fnt = bpy.data.fonts.load(OUT+'/serif.otf')
except Exception: fnt=None
for k,(x,ch) in enumerate(((-1.05,'好'),(1.05,'香'))):
    L = empty(f'namelan_{k}', (x,0,3.45), parent=NF)
    cyl(.02,.3,(0,0,-.15),KURO,v=6,parent=L)
    cyl(.34,.14,(0,0,-.35),KURO,v=16,parent=L)
    ico(.72,(0,0,-1.25),NAMEL,sub=3,scale=(1,1,1.32),name=f'namelan_{k}_body',parent=L)
    cyl(.34,.14,(0,0,-2.15),KURO,v=16,parent=L)
    cyl(.05,.3,(0,0,-2.35),SHU,v=6,parent=L)
    if fnt:
        bpy.ops.object.text_add(location=(0,-.69,-1.25), rotation=(math.pi/2,0,0))
        t=bpy.context.object; t.data.body=ch; t.data.font=fnt; t.data.size=1.15
        t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.extrude=.03
        bpy.ops.object.convert(target='MESH'); put(t, SHU, f'namelan_{k}_glyph', L)

# ---------- torii ----------
T = empty('torii', (0,-2.6,0))
for sx in (-2.0, 2.0):
    cyl(.2, 3.8, (sx,0,1.9), SHU, v=14, parent=T)
    cyl(.26, .4, (sx,0,.2), KURO, v=14, parent=T)
box((4.7,.26,.2), (0,0,2.95), SHU, parent=T)
box((.26,.2,.55), (0,0,3.3), SHU, parent=T)
box((5.2,.34,.22), (0,0,3.68), SHU, parent=T)
box((5.8,.48,.2), (0,0,3.9), KURO, parent=T)
for sx in (-1,1): box((.6,.48,.2), (sx*3.05,0,3.98), KURO, rot=(0,sx*-.35,0), parent=T)

# ---------- stalls (Quaternius market stand, recoloured) ----------
def stall(name, x, y, roof, sign_text=None):
    S = empty(name, (x,y,0)); S.rotation_euler=(0,0, -math.pi/2 if x<0 else math.pi/2)
    imp(QG+'medieval-market-stand.glb',(0,0,0),height=2.5,rz=0,colors={'RoofTiles_Red':roof,'Beige':WHITE},name=name+'_stand',parent=S)
    marker('sign_'+name,(x+(.6 if x<0 else -.6),y-.5,3.0), .45 if x<0 else -.45)
    return S
AIR = mat('ai_roof','#26315f')
K = stall('kotoba',-4.2,1.0,SHU)
G = stall('game',-4.2,5.6,AIR)
# food on the kotoba counter
for (f,dy,h) in [('dango-skewer',-.5,.2),('udon-noodle-bowl',.05,.22),('onigiri-rice-ball',.55,.16)]:
    o=imp(QG+f+'.glb',(-3.35,1.0+dy,.62),height=h,rz=1.2,name='food')
# game booth: the alien from 《裝得很像人類》 as the top prize, plus a little 4th-place trophy
A = empty('alien', (-3.4,5.6,.62))
ico(.17,(0,0,.2),GREEN,sub=2,scale=(1,1,1.25),parent=A)
ico(.13,(0,0,.48),GREEN,sub=2,parent=A)
for sx in (-.05,.05): ico(.035,(sx-.0,-.11,.5),EYE,sub=1,parent=A)
cyl(.09,.16,(0,0,.66),SHU,v=10,r2=0,parent=A)            # party hat: it is trying to look human
for sx in (-.08,.08): cyl(.012,.12,(sx,0,.62),GREEN,v=4,rot=(0,sx*4,0),parent=A)
TR = empty('trophy', (-3.4,6.2,.62))
cyl(.09,.04,(0,0,.02),GOLD,v=10,parent=TR); cyl(.025,.12,(0,0,.1),GOLD,v=6,parent=TR); cyl(.1,.14,(0,0,.23),GOLD,v=12,r2=.05,parent=TR)

# ---------- planning board (企劃): notice board with two posters ----------
PB = empty('plan', (4.0,1.0,0)); PB.rotation_euler=(0,0,-math.pi/2)
for sx in (-1.0,1.0): box((.12,.12,2.4),(sx,0,1.2),WOODD,parent=PB)
box((2.3,.1,1.4),(0,0,1.55),BOARD,parent=PB)
box((2.5,.3,.1),(0,0,2.35),KURO,parent=PB)
marker('poster_a',(3.94,1.5,1.55),-math.pi/2); marker('poster_b',(3.94,.5,1.55),-math.pi/2)
marker('sign_plan',(4.0,1.0,2.75),-.5)

# ---------- ema rack (關於我): wishes on wooden plaques ----------
ER = empty('ema', (4.0,5.6,0)); ER.rotation_euler=(0,0,-math.pi/2)
for sx in (-.9,.9): box((.12,.12,1.9),(sx,0,.95),WOODD,parent=ER)
for z in (1.05,1.55): box((2.0,.06,.06),(0,0,z),WOODD,parent=ER)
box((2.4,.5,.1),(0,0,1.95),SHU,rot=(0,0,0),parent=ER)
EMA = mat('ema_wood','#e2c08a')
for i,(dx,z) in enumerate([(-.6,1.05),(-.15,1.05),(.35,1.05),(.75,1.05),(-.4,1.55),(.1,1.55),(.6,1.55)]):
    e=box((.3,.03,.22),(dx,-.04,z-.15),EMA,parent=ER); e.rotation_euler=(0,0,0)
marker('ema_wish_a',(3.93,5.25,1.4),-math.pi/2); marker('ema_wish_b',(3.93,5.95,1.4),-math.pi/2)
marker('sign_ema',(4.0,5.6,2.4),-.5)

# ---------- small shrine at the end (聯絡) ----------
SH = empty('shrine', (0,10.2,0))
box((4.2,3.2,.5),(0,.4,.25),STONE,parent=SH)
for sx in (-1.6,1.6):
    for sy in (-.9,1.6): cyl(.13,2.2,(sx,sy,1.6),SHU,v=10,parent=SH)
box((3.6,2.8,.14),(0,.35,2.72),SHU,parent=SH)
for side in (-1,1):
    box((4.8,2.2,.14),(0,.35+side*.95,3.25),KURO,rot=(side*.55,0,0),parent=SH)
box((4.9,.2,.2),(0,.35,3.78),KURO,parent=SH)
box((1.1,.6,.55),(0,-1.05,.78),WOODD,parent=SH)          # offering box
for i in range(5): box((1.0,.04,.04),(0,-1.36,.6+i*.08),KURO,parent=SH)
cyl(.03,1.6,(0,-.9,2.0),mat('rope','#e9d7a8'),v=6,parent=SH)    # bell rope
ico(.16,(0,-.9,2.85),GOLD,sub=2,parent=SH)
marker('sign_shrine',(0,8.55,3.1),0)

# ---------- stone lanterns lining the street ----------
def toro(loc, name):
    o = empty(name, loc)
    cyl(.32,.15,(0,0,.08), STONE, v=6, parent=o); cyl(.12,.7,(0,0,.5), STONE, v=8, parent=o)
    cyl(.3,.1,(0,0,.88), STONE, v=6, parent=o); box((.36,.36,.32),(0,0,1.09), STONE, parent=o)
    box((.24,.38,.18),(0,0,1.1), GLOW, name=name+'_fire', parent=o)
    cyl(.48,.3,(0,0,1.4), STONE, v=4, r2=.05, rot=(0,0,math.pi/4), parent=o); ico(.08,(0,0,1.6), STONE, parent=o)
for i,y in enumerate((-9.5,-4.4,3.3,8.0)):
    for sx in (-2.25,2.25): toro((sx,y,0),f'toro_{i}_{"l" if sx<0 else "r"}')

# ---------- lantern strings across the street ----------
LN=0
def string(A,B,n,sag=.45):
    global LN
    segs=18
    for s in range(segs):
        t0,t1=s/segs,(s+1)/segs
        p0=A.lerp(B,t0); p0.z-=math.sin(t0*math.pi)*sag; p1=A.lerp(B,t1); p1.z-=math.sin(t1*math.pi)*sag
        d=p1-p0; bpy.ops.mesh.primitive_cylinder_add(vertices=4,radius=.012,depth=d.length,location=(p0+p1)/2)
        c=bpy.context.object; c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); put(c,KURO)
    for i in range(n):
        t=(i+.5)/n; p=A.lerp(B,t); p.z-=math.sin(t*math.pi)*sag
        L=empty(f'lantern_{LN}',p); LN+=1
        cyl(.01,.12,(0,0,-.06),KURO,v=4,parent=L); cyl(.1,.05,(0,0,-.14),KURO,v=10,parent=L)
        ico(.2,(0,0,-.36),LANT if i%2==0 else LANTW,sub=2,scale=(1,1,1.2),name=f'lantern_{LN-1}_body',parent=L)
        cyl(.1,.05,(0,0,-.6),KURO,v=10,parent=L); cyl(.03,.14,(0,0,-.7),GOLD,v=6,parent=L)
for (y0,y1) in ((-1.0,2.6),(2.6,-1.0+5.4),(4.2,7.6),(7.6,9.0)):
    pass
# poles to hang strings from
for (x,y) in ((-2.6,-.2),(2.6,-.2),(-2.6,3.4),(2.6,3.4),(-2.6,7.0),(2.6,7.0)):
    cyl(.07,3.6,(x,y,1.8),WOODD,v=8)
string(Vector((-2.6,-.2,3.5)),Vector((2.6,3.4,3.5)),6)
string(Vector((2.6,-.2,3.5)),Vector((-2.6,3.4,3.5)),6)
string(Vector((-2.6,3.4,3.5)),Vector((2.6,7.0,3.5)),6)
string(Vector((2.6,3.4,3.5)),Vector((-2.6,7.0,3.5)),6)
string(Vector((-2.6,7.0,3.5)),Vector((2.6,7.0,3.5)),5,.35)

# ---------- nature (Quaternius, CC0) ----------
TREES=[('low-poly-autumn-forest-tree',('leafsFall',),('woodBirch','_defaultMat')),('low-poly-autumn-oak-tree',('leafsFall',),('woodBirch',))]
for i,(x,y,h,r,m) in enumerate([(-8.4,-1.4,3.9,.4,LEAF_P),(8.6,-2.4,3.6,2.0,LEAF_P2),(-8.2,6.4,4.2,1.1,LEAF_P2),(8.2,7.2,4.0,2.6,LEAF_P),
                    (-3.8,13.6,3.8,.2,LEAF_P),(4.4,13.8,4.0,2.2,LEAF_P2),(-10.5,-9.0,3.4,1.6,LEAF_P),(10.2,-8.6,3.5,.8,LEAF_P2),(-11.5,2.5,4.2,0,LEAF_P),(11.5,3.5,4.0,1,LEAF_P2),(-6.4,11.2,3.4,.7,LEAF_P2),(6.8,10.8,3.3,1.9,LEAF_P)]):
    f,lv,bk=TREES[0 if i%3 else 1]
    cmap={k:m for k in lv}; cmap.update({k:BARK for k in bk})
    imp(QG+f+'.glb',(x,y,0),height=h,rz=r,colors=cmap,name='tree')
for (x,y) in [(-5.6,-4.2),(5.6,-4.6),(-6.2,3.4),(6.2,3.6),(-5.8,9.0),(5.8,9.6),(-2.6,-11),(2.8,-11.2),(-9.5,-3),(9.4,-1),(-10,8),(10,9.5)]:
    imp(QF+random.choice(['Bush_Flowers','Bush_Large_Flowers','Bush_Small_Flowers','Plant_Flowers'])+'.fbx',(x,y,0),height=.7+random.random()*.3,rz=x,colors={'Bush_Leaves':BUSH,'Flowers':FLOW},name='bush')
for (x,y,h) in [(-6.4,-6.5,.5),(6.8,-5.2,.45),(-6.8,.9,.35),(6.6,5.0,.4),(-2.9,11.8,.5),(8.9,-4,.7),(-9.2,5,.6)]:
    imp(QF+random.choice(['Rock_1','Rock_2','Rock_3'])+'.fbx',(x,y,0),height=h,rz=y,colors={'Rock':ROCKQ},name='rock')

# shiba (Quaternius); the page moves it
imp(QG+'low-poly-shiba-inu.glb',(0,-9.0,0),height=.82,rz=0,name='shiba')

# ---------- Fuji far behind the shrine ----------
BG = empty('backdrop', (0,0,0))
cyl(38,24,(0,170,10),FUJI,v=14,r2=3,parent=BG)
cyl(15.2,8,(0,170,18.05),SNOW,v=14,r2=3.05,parent=BG)
for (x,y,z,s) in [(-40,120,30,5),(35,130,26,6),(-10,140,38,4)]:
    C = empty('cloud', (x,y,z), parent=BG)
    for j in range(4): ico(s*(.7+random.random()*.5),(j*s*.9-1.3*s, random.random()*.4, random.random()*.3), CLOUD, sub=1, scale=(1,.8,.5), parent=C)

bpy.ops.export_scene.gltf(filepath=OUT+'/festival.glb', export_format='GLB', export_apply=True, export_yup=True)
print('exported')

if '--render' in sys.argv:
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co)
    co.location=(0,-19,9); S.camera=co; cam.lens=26
    tgt = empty('tgt',(0,2,0)); c = co.constraints.new('TRACK_TO'); c.target=tgt
    sun = bpy.data.lights.new('sun','SUN'); sun.energy=3.0
    so = bpy.data.objects.new('sun', sun); so.rotation_euler=(math.radians(50),0,math.radians(35)); S.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); S.world=w
    S.render.engine='CYCLES'; S.cycles.samples=16; S.render.resolution_x=1200; S.render.resolution_y=750
    S.view_settings.view_transform='Standard'; S.render.filepath=OUT+'/v3.png'; bpy.ops.render.render(write_still=True); print('rendered')
