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

# ---------- floating island ----------
cyl(6.0, .35, (0,0,-.175), GRASS, v=28, name='ground')
cyl(6.0, 1.4, (0,0,-1.05), EARTH, v=28, r2=5.3)
cyl(5.3, 3.2, (0,0,-3.35), ROCK, v=14, r2=.6)
# path of stepping stones from the front edge, through the torii, to the stall
pts = [(-.2,-5.4),(0,-4.6),(.15,-3.8),(.1,-3.0),(.35,-2.2),(.7,-1.45),(1.1,-.75),(1.5,-.1)]
for x,y in pts:
    cyl(.34+random.random()*.08, .1, (x,y,.02), STONE, v=9, rot=(0,0,random.random()))

# pond with stones
cyl(1.25, .06, (-1.9,-1.4,.01), WATER, v=20, name='pond')
# koi
for (x,y,r,c) in [(-2.2,-1.2,.4,SHU),(-1.6,-1.7,2.1,WHITE)]:
    ico(.12, (x,y,.05), c, scale=(2.2,1,.5)).rotation_euler=(0,0,r)

# ---------- torii ----------
T = empty('torii', (0,-3.4,0))
for sx in (-1.15, 1.15):
    cyl(.16, 3.0, (sx,0,1.5), SHU, v=12, parent=T)
    cyl(.2, .35, (sx,0,.17), KURO, v=12, parent=T)
box((2.9,.22,.16), (0,0,2.35), SHU, parent=T)                 # nuki
box((.22,.18,.5), (0,0,2.62), SHU, parent=T)                  # gakuzuka
box((3.3,.3,.18), (0,0,2.95), SHU, parent=T)                  # shimaki
box((3.7,.4,.16), (0,0,3.14), KURO, parent=T)                 # kasagi
for sx in (-1, 1):
    box((.5,.4,.16), (sx*2.0,0,3.2), KURO, rot=(0,sx*-.35,0), parent=T)

# ---------- yatai (food stall) ----------
Y = empty('yatai', (2.0,1.4,0))
Y.rotation_euler = (0,0,-.35)
# sign board with 好香
box((1.7,.1,.7), (0,-.3,3.05), SHU, parent=Y)
box((1.8,.08,.8), (0,-.26,3.05), KURO, parent=Y)
box((.08,.08,.5),(-.6,-.2,2.6),KURO,parent=Y); box((.08,.08,.5),(.6,-.2,2.6),KURO,parent=Y)
try:
    fnt = bpy.data.fonts.load(OUT+'/serif.otf')
    bpy.ops.object.text_add(location=(0,-.37,3.05), rotation=(math.pi/2,0,0))
    t = bpy.context.object; t.data.body='好香'; t.data.font=fnt; t.data.size=.56
    t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.extrude=.02
    bpy.ops.object.convert(target='MESH'); put(t, WHITE, 'sign_text', Y)
except Exception as e:
    print('font failed', e)
# ---------- stone lanterns (toro) ----------
def toro(loc, name):
    o = empty(name, loc)
    cyl(.32,.15,(0,0,.08), STONE, v=6, parent=o)
    cyl(.12,.7,(0,0,.5), STONE, v=8, parent=o)
    cyl(.3,.1,(0,0,.88), STONE, v=6, parent=o)
    box((.36,.36,.32),(0,0,1.09), STONE, parent=o)
    box((.24,.38,.18),(0,0,1.1), GLOW, name=name+'_fire', parent=o)
    cyl(.48,.3,(0,0,1.4), STONE, v=4, r2=.05, rot=(0,0,math.pi/4), parent=o)
    ico(.08,(0,0,1.6), STONE, parent=o)
toro((1.9,-2.3,0),'toro_a'); toro((-1.4,-3.6,0),'toro_b')

# ---------- taiko drum and shrubs ----------
D = empty('taiko', (3.9,-1.7,0))
for sx in (-.35,.35): box((.08,.08,.9),(sx,0,.45),WOODD,rot=(0,sx*.5,0),parent=D)
cyl(.42,.55,(0,0,.95),SHU,v=16,rot=(0,math.pi/2,0),r2=None,parent=D)
for sx in (-.29,.29): cyl(.36,.02,(sx,0,.95),WHITE,v=16,rot=(0,math.pi/2,0),parent=D)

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

LEAF_P = mat('sakura_leaves','#f3b3c6'); LEAF_P2=mat('sakura_leaves2','#f7cbd7')
BARK  = mat('bark','#6b4a3a')
BUSH  = mat('bush','#6f9f57'); FLOW=mat('flowers','#f7d6df'); GRASSQ=mat('grassq','#86b464')
ROCKQ = mat('rockq','#a49a8e')

S1=imp(QF+'MapleTree_1.fbx',(-2.9,1.7,0),height=4.6,rz=.4,colors={'MapleTree_Leaves':LEAF_P,'MapleTree_Bark':BARK},name='sakura')
imp(QF+'MapleTree_2.fbx',(-.6,4.3,0),height=3.6,rz=2.0,colors={'MapleTree_Leaves':LEAF_P2,'MapleTree_Bark':BARK},name='sakura_b')
for (f,x,y,h,r) in [('Bush_Large_Flowers',4.4,1.2,.9,.3),('Bush_Flowers',-4.5,-.4,.8,1.2),('Bush_Small_Flowers',-3.7,-2.9,.6,2.2),('Bush_Flowers',3.6,3.2,.8,.8),('Bush_Large_Flowers',1.4,4.6,.8,-.4),('Plant_Flowers',-4.2,2.9,.7,0)]:
    imp(QF+f+'.fbx',(x,y,0),height=h,rz=r,colors={'Bush_Leaves':BUSH,'Flowers':FLOW},name='bush')
for (f,x,y,h) in [('Rock_1',-3.25,-1.0,.45),('Rock_2',-.75,-2.1,.35),('Rock_3',-2.6,-2.45,.3),('Rock_2',4.9,-1.6,.6),('Rock_1',-1.3,5.2,.5),('Rock_3',2.6,-4.4,.4)]:
    imp(QF+f+'.fbx',(x,y,0),height=h,rz=x,colors={'Rock':ROCKQ},name='rock')
for (f,x,y,h) in [('Rock_2',4.6,1.0,1.2),('Rock_1',-4.0,3.4,1.0),('Rock_3',1.0,-5.0,1.1),('Rock_2',-4.6,-2.4,1.0),('Rock_1',3.4,-3.9,.9)]:
    o=imp(QF+f+'.fbx',(x*1.08,y*1.08,-2.6),height=h,rz=y,colors={'Rock':ROCKQ},name='under_rock')
random.seed(3)
for i in range(46):
    a=random.random()*math.tau; d=1.6+random.random()*4.1; x,y=math.cos(a)*d, math.sin(a)*d
    if abs(x-.5)<.9 and y<-.2: continue
    if math.hypot(x+1.9,y+1.4)<1.4: continue
    imp(QF+('Grass_Small' if i%3 else 'Grass_Large')+'.fbx',(x,y,0),height=.22+random.random()*.12,rz=a,colors={'Grass':GRASSQ},name='grass')
for (x,y) in [(-1.0,-2.7),(.9,-2.6),(2.9,.1),(-3.4,.4)]:
    imp(QF+'Flower_3_Clump.fbx',(x,y,0),height=.3,colors={'Bush_Leaves':BUSH,'Flowers':FLOW},name='flowers')

# the stall: Quaternius market stand, recoloured as a festival yatai
STAND=imp(QG+'medieval-market-stand.glb',(0,0,0),height=2.4,rz=0,
    colors={'RoofTiles_Red':SHU,'Beige':WHITE},name='stand',parent=Y)
bpy.context.view_layer.update()
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
for o in STAND.children_recursive:
    if o.type=='MESH':
        for c in o.bound_box:
            w=o.matrix_world@Vector(c); mn=Vector(map(min,mn,w)); mx=Vector(map(max,mx,w))
zs=[]
for o in STAND.children_recursive:
    if o.type=='MESH':
        for pg in o.data.polygons:
            n=(o.matrix_world.to_3x3()@pg.normal).normalized(); c=o.matrix_world@pg.center
            if n.z>.95 and .5<c.z<1.6 and pg.area*o.matrix_world.median_scale**2>.01: zs.append(round(c.z,2))
from collections import Counter
print('COUNTER_Z', Counter(zs).most_common(4))
FOODZ=(Counter(zs).most_common(1)[0][0] if zs else .9)
print('STAND_BBOX', tuple(round(v,2) for v in mn), tuple(round(v,2) for v in mx))
for (f,x,y,z,h,r) in [('dango-skewer',-.6,-.35,.0,.18,0),('udon-noodle-bowl',.1,-.35,.0,.2,.5),('onigiri-rice-ball',.6,-.35,.0,.16,0),('onigiri-rice-ball',.75,-.25,.0,.16,.6)]:
    imp(QG+f+'.glb',(x,y,FOODZ),height=h,rz=r,name='food',parent=Y)
# shiba sitting by the torii (Quaternius)
imp(QG+'low-poly-shiba-inu.glb',(1.25,-4.25,0),height=.62,rz=-.9,name='shiba')

# ---------- string of paper lanterns: stall roof -> tree ----------
A = Vector((1.0,1.2,3.0)); B = Vector((-2.4,1.7,3.6))
N = 6
for i in range(N+1):
    pass
prev=None
segs=24
for s in range(segs):
    t0, t1 = s/segs, (s+1)/segs
    p0 = A.lerp(B,t0); p0.z -= math.sin(t0*math.pi)*.45
    p1 = A.lerp(B,t1); p1.z -= math.sin(t1*math.pi)*.45
    mid=(p0+p1)/2; d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=.012, depth=d.length, location=mid)
    c=bpy.context.object; c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); put(c,KURO)
for i in range(N):
    t=(i+.5)/N; p=A.lerp(B,t); p.z -= math.sin(t*math.pi)*.45
    L = empty(f'lantern_{i}', p)
    cyl(.01,.12,(0,0,-.06), KURO, v=4, parent=L)
    cyl(.1,.05,(0,0,-.14), KURO, v=10, parent=L)
    ico(.2,(0,0,-.36), LANT if i%2==0 else LANTW, sub=2, scale=(1,1,1.2), name=f'lantern_{i}_body', parent=L)
    cyl(.1,.05,(0,0,-.6), KURO, v=10, parent=L)
    cyl(.03,.14,(0,0,-.7), GOLD, v=6, parent=L)
# two big lanterns at the stall front
for k,x in enumerate(()):
    L = empty(f'lantern_{N+k}', (0,0,0), parent=Y); L.location=(x,-.85,2.55)
    cyl(.13,.06,(0,0,-.05), KURO, v=12, parent=L)
    ico(.26,(0,0,-.36), LANT, sub=2, scale=(1,1,1.3), name=f'lantern_{N+k}_body', parent=L)
    cyl(.13,.06,(0,0,-.68), KURO, v=12, parent=L)

# ---------- background: Fuji and clouds (separate root so the page can move them) ----------
BG = empty('backdrop', (0,0,0))
cyl(30,16,(10,70,-4), FUJI, v=12, r2=2.6, parent=BG)
cyl(10.6,5.2,(10,70,1.55), SNOW, v=12, r2=2.55, parent=BG)
for (x,y,z,s) in [(-16,18,4,1.6),(15,20,3,1.6),(-24,30,7,2.0),(22,34,8,2.2)]:
    C = empty('cloud', (x,y,z), parent=BG)
    for j in range(4):
        ico(s*(.7+random.random()*.5),(j*s*.9-1.3*s, random.random()*.4, random.random()*.3), CLOUD, sub=1, scale=(1,.8,.6), parent=C)

# ---------- export ----------
bpy.ops.export_scene.gltf(filepath=OUT+'/festival.glb', export_format='GLB', export_apply=True, export_yup=True)
print('exported')

# ---------- quick Cycles still for the poster / no-WebGL fallback ----------
if '--render' in sys.argv:
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co)
    co.location=(9,-15,7.5); S.camera=co; cam.lens=40
    tgt = empty('tgt',(0,0,1.2)); c = co.constraints.new('TRACK_TO'); c.target=tgt
    sun = bpy.data.lights.new('sun','SUN'); sun.energy=3.2; sun.angle=.2
    so = bpy.data.objects.new('sun', sun); so.rotation_euler=(math.radians(50),0,math.radians(35)); S.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.78,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
    S.render.engine='CYCLES'; S.cycles.samples=48; S.cycles.device='CPU'
    try: S.cycles.use_denoising=True
    except: pass
    S.render.resolution_x=1600; S.render.resolution_y=1000
    S.view_settings.view_transform='Standard'
    S.render.filepath=OUT+'/still.png'; bpy.ops.render.render(write_still=True)
    print('rendered')
