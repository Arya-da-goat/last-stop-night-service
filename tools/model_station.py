"""Build the Kestrel Quay asset collection in Blender. Run from the project root."""
import bpy, math
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
ROOT=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
mats={}
def material(key,hexcode,metal=0,rough=.45,emit=0):
    m=bpy.data.materials.new(key)
    rgb=[(int(hexcode[k:k+2],16)/255)**2.2 for k in (0,2,4)]
    m.diffuse_color=(*rgb,1); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    if emit:
        b.inputs['Emission Color'].default_value=(*rgb,1)
        b.inputs['Emission Strength'].default_value=emit
    mats[key]=m
for args in [('enamel','376d69',.32),('ivory','dfd6bb',.26),('oxblood','963e32',.25),('iron','354448',.6),('rubber','20282c'),('brass','cf9e58',.66),('steel','97aca8',.65),('glass','447279',.45,.19),('wood','92603f'),('honey','ba8657'),('coat','33404b'),('seam','51636c'),('leather','593d33'),('skin','a69a83'),('mask','c5c1a9',.20),('visor','18292d',.35),('lamp','ffd596',.12,.32,1),('mint','ade1ba',0,.42,.35)]:
    material(*args)
def mesh(name,vertices,faces,mat,smooth=False):
    data=bpy.data.meshes.new(name); data.from_pydata(vertices,[],faces); data.update()
    obj=bpy.data.objects.new(name,data);group.objects.link(obj);data.materials.append(mats[mat])
    if smooth:
        for f in data.polygons:f.use_smooth=True
    return obj
def bevel(obj,width):
    if width:
        m=obj.modifiers.new('Cast edge radius','BEVEL');m.width=width;m.segments=1;m.angle_limit=.9
        m=obj.modifiers.new('Face normals','WEIGHTED_NORMAL');m.keep_sharp=True
    return obj
def loft(name,rings,mat,smooth=False):
    n=len(rings[0]);faces=[tuple(reversed(range(n)))]
    for r in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n; a=r*n
            faces.append((a+i,a+j,a+n+j,a+n+i))
    faces.append(tuple(range(n*(len(rings)-1),n*len(rings))))
    return mesh(name,[p for ring in rings for p in ring],faces,mat,smooth)
def section(x,y,z,w,d,r=.05):
    ring=[]
    for cx,cy,a in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
        for step in range(3):
            t=math.radians(a+step*45);ring.append((x+cx+r*cos(t),y+cy+r*sin(t),z))
    return ring
def shell(name,sections,mat):
    return loft(name,[section(*s) for s in sections],mat)
def block(name,p,size,mat,r=.012):
    x,y,z=p;w,d,h=size
    rad=max(.0001,min(r,w*.48,d*.48))
    return bevel(loft(name,[section(x,y,z-h/2,w,d,rad),section(x,y,z+h/2,w,d,rad)],mat),min(r*.4,h*.2) if min(size)>.07 else 0)
def oval(name,rows,mat,n=14):
    return loft(name,[[(x+w*cos(2*pi*i/n),y+d*sin(2*pi*i/n),z) for i in range(n)] for x,y,z,w,d in rows],mat,True)
def tube(name,path,r,mat,n=8):
    rings=[]
    for i,p in enumerate(path):
        v=Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])
        v.normalize();ref=Vector((0,1,0)) if abs(v.y)<.85 else Vector((1,0,0))
        a=v.cross(ref).normalized();b=v.cross(a)
        rings.append([tuple(Vector(p)+r*(a*cos(j*2*pi/n)+b*sin(j*2*pi/n))) for j in range(n)])
    return loft(name,rings,mat,True)
def badge(name,txt,p,size,mat,rot=(pi/2,0,0)):
    curve=bpy.data.curves.new(name,'FONT');curve.body=txt;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.size=size;curve.extrude=.0006;curve.resolution_u=2
    o=bpy.data.objects.new(name,curve);group.objects.link(o);o.location=p;o.rotation_euler=rot;curve.materials.append(mats[mat])
def start(name):
    g=bpy.data.collections.new(name);scene.collection.children.link(g);return g
def finish(name):
    # Keep independent components and live bevels in the master; flatten evaluated copies only for runtime.
    deps=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    copies=[]
    for item in list(group.objects):
        data=bpy.data.meshes.new_from_object(item.evaluated_get(deps),depsgraph=deps)
        data.transform(item.matrix_world);obj=bpy.data.objects.new(item.name+'_export',data)
        scene.collection.objects.link(obj);copies.append(obj)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in copies:obj.select_set(True)
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join()
    obj=bpy.context.object;obj.name=name;obj.data.validate();obj.data.update()
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'art'/f'{name}.glb'),use_selection=True,export_format='GLB')
    bpy.data.objects.remove(obj,do_unlink=True)

group=start('01 · Tideway electric carriage')
# The hull is lofted across its length. Tumblehome, roof shoulders and tapered ends are continuous.
profile=[(-1.20,.55),(-1.33,.69),(-1.37,1.22),(-1.35,2.04),(-1.23,2.31),(-.98,2.49),(-.55,2.58),(0,2.61),(.55,2.58),(.98,2.49),(1.23,2.31),(1.35,2.04),(1.37,1.22),(1.33,.69),(1.20,.55)]
rings=[[(x*s,y,z*sz+rise) for x,z in profile] for y,s,sz,rise in [(-2.98,.87,.91,.04),(-2.78,.97,.98,.01),(-2.55,1,1,0),(2.55,1,1,0),(2.78,.97,.98,.01),(2.98,.87,.91,.04)]]
loft('Pressed body shell',rings,'ivory')
block('Underframe',(0,0,.45),(2.22,5.5,.34),'iron',.1)
for y in (-1.9,1.9):
    block('Bogie casting',(0,y,.36),(2.1,.93,.3),'iron',.08)
    for x in (-1.04,1.04):
        for axle in (-.28,.28):
            tube('Wheel tyre',[(x-.09,y+axle,.32),(x+.09,y+axle,.32)],.31,'rubber',16)
for side in (-1,1):
    x=side*1.363
    block('Coach belt',(x,0,1.1),(.045,5.46,.245),'enamel',.017)
    block('Coach waist beading',(x*1.017,0,1.23),(.023,5.47,.025),'brass',.008)
    for y in (-2.12,-1.10,1.10,2.12):
        # Rounded rectangles are built in XY then rotated onto each side wall.
        for layer,depth,w,h,mat in [('Gasket',.007,.88,.70,'rubber'),('Pane',.028,.78,.60,'glass')]:
            o=block(layer,(0,0,0),(w,h,.04),mat,.085)
            o.rotation_euler=(pi/2,0,pi/2);o.location=(x+side*depth,y,1.79)
        block('Sliding sash',(x+side*.056,y,1.88),(.014,.76,.025),'steel',.006)
    for y in (-.296,.296):
        block('Door leaf',(x+side*.035,y,1.40),(.055,.57,1.62),'enamel',.022)
        o=block('Door light',(0,0,0),(.39,.60,.035),'glass',.075)
        o.rotation_euler=(pi/2,0,pi/2);o.location=(x+side*.08,y,1.78)
        tube('Boarding handle',[(x+side*.08,y*.48,1.28),(x+side*.14,y*.48,1.25),(x+side*.14,y*.48,1.05),(x+side*.08,y*.48,1.02)],.018,'brass')
    for y in (-1.58,1.58):
        block('Operator plaque',(x+side*.036,y,.91),(.035,.63,.17),'enamel')
        badge('Fleet crest','K Q R',(x+side*.062,y,.91),.12,'ivory',(pi/2,0,side*pi/2))
for end in (-1,1):
    y=end*2.997
    for x in (-.49,.49):
        o=block('Cab windscreen',(0,0,0),(.87,.48,.052),'glass',.09)
        o.rotation_euler.x=pi/2;o.location=(x,y,1.78)
        tube('Headlamp rim',[(x,y,1.10),(x,y+end*.055,1.10)],.115,'steel',16)
        tube('Headlamp lens',[(x,y+end*.056,1.10),(x,y+end*.065,1.10)],.088,'lamp',16)
for y in [-1.5,0,1.5]:
    block('Roof ventilator',(0,y,2.64),(.7,.54,.15),'iron',.09)
    for j in range(4):block('Louvre',(0,y-.16+j*.105,2.73),(.51,.036,.033),'steel')
finish('carriage')

group=start('02 · Cast-iron waiting bench')
for x in (-.89,.89):
    for y in (-.24,.25):
        block('Bolt-down foot',(x,y,.044),(.23,.20,.085),'iron',.05)
        tube('Flared iron leg',[(x,y,.07),(x,y*.88,.20),(x,y*.60,.37),(x,y*.92,.47)],.045,'enamel')
    tube('Cast continuous arm',[(x,-.22,.45),(x,-.26,.60),(x,-.23,.69),(x,-.15,.72),(x,.20,.72),(x,.27,.68),(x,.29,.57)],.036,'enamel')
    tube('Raked back upright',[(x,.18,.30),(x,.24,.47),(x,.36,.81),(x,.43,1.03)],.04,'iron')
tube('Underslung stretcher',[(-.9,0,.28),(.9,0,.28)],.049,'iron')
for j in range(5):
    y=-.245+j*.107;z=.50+.045*(y/.27)**2
    block('Shaped teak seat', (0,y,z),(2.28,.094,.068),'wood' if j%2 else 'honey',.039)
for j in range(3):
    z=.69+j*.135;y=.29+j*.048
    o=block('Backrest rail',(0,0,0),(2.28,.067,.113),'honey' if j==1 else 'wood',.03)
    o.rotation_euler.x=-.23;o.location=(0,y,z)
    for x in (-.89,.89):tube('Brass carriage bolt',[(x,y-.038,z),(x,y-.048,z)],.016,'brass')
finish('bench')

group=start('03 · Mechanical ticket validator')
shell('Cast plinth',[(0,0,0,.79,.58,.10),(0,0,.07,.79,.58,.10),(0,0,.14,.68,.48,.09)],'iron')
shell('Enamel pedestal',[(0,0,.12,.59,.43,.07),(0,.02,.24,.50,.38,.07),(0,.03,.85,.46,.35,.07),(0,0,1.02,.67,.47,.10)],'enamel')
shell('Sloping mechanism case',[(0,-.01,.94,.67,.48,.09),(0,-.03,1.10,.73,.55,.10),(0,.01,1.36,.69,.47,.09),(0,.055,1.57,.63,.37,.08)],'ivory')
shell('Hood',[(0,.05,1.55,.65,.39,.07),(0,.045,1.62,.69,.43,.08),(0,.06,1.67,.59,.34,.08)],'enamel')
block('Receipt mouth',(0,-.30,1.09),(.48,.076,.105),'iron',.028)
block('Ticket stock',(-.045,-.362,1.08),(.21,.12,.018),'ivory',.007)
block('Counter plate',(0,-.21,1.4),(.43,.07,.20),'brass',.018)
block('Counter inset',(0,-.254,1.415),(.36,.03,.114),'visor')
badge('Counter drums','0 0 1 3',(0,-.273,1.415),.067,'mint')
badge('Cast plate','K Q R',(0,-.183,.65),.09,'ivory')
for z in (.28,.325,.37,.415):block('Panel vent',(0,-.177,z),(.29,.021,.018),'rubber',.006)
tube('Punch shaft',[(.31,0,1.19),(.43,0,1.19)],.061,'steel',12)
tube('Crank arm',[(.43,0,1.19),(.43,-.09,1.26),(.43,-.19,1.37)],.025,'brass')
tube('Turned crank grip',[(.40,-.19,1.37),(.54,-.19,1.37)],.044,'oxblood',12)
finish('validator')

group=start('04 · The night inspector')
for s in (-1,1):
    x=.127*s
    oval('Leather boot',[(x,-.055,.04,.115,.179),(x,-.079,.10,.118,.182),(x,-.062,.16,.103,.145),(x,0,.23,.084,.09)],'leather')
    oval('Trouser',[(x,0,.14,.084,.09),(x,0,.34,.086,.088),(x,-.02,.51,.10,.105),(x,0,.79,.132,.135),(x*.8,0,.96,.143,.134)],'iron')
# An asymmetric tailored hem and varying pleats prevent the bell-shaped silhouette of a cone.
rows=[(.48,.36,.216),(.53,.375,.213),(.76,.316,.184),(.99,.269,.155),(1.14,.22,.142),(1.33,.255,.169),(1.51,.32,.165),(1.60,.29,.135),(1.665,.13,.113)]
rings=[]
for z,w,d in rows:
    ring=[]
    for j in range(24):
        a=2*pi*j/24;fold=max(0,1-(z-.49)/.60);r=1+.081*cos(a*8+.27)*fold
        ring.append((w*cos(a)*r,d*sin(a)*r,z+fold*(.023*sin(3*a)-.035*sin(a))))
    rings.append(ring)
loft('Wool greatcoat with fluted skirt',rings,'coat',True)
for s in (-1,1):
    oval('Shaped sleeve',[(s*.404,-.070,.91,.056,.063),(s*.405,-.059,.98,.076,.078),(s*.38,-.029,1.22,.076,.086),(s*.355,.014,1.32,.10,.098),(s*.30,0,1.50,.11,.11),(s*.28,0,1.56,.09,.09)],'coat')
    oval('Glove',[(s*.406,-.07,.82,.044,.047),(s*.412,-.086,.88,.065,.069),(s*.405,-.066,.97,.056,.055)],'leather')
    pts=[(s*.055,-.143,1.63),(s*.223,-.118,1.49),(s*.137,-.163,1.44),(s*.195,-.155,1.41),(s*.035,-.17,1.225)]
    ob=mesh('Folded lapel',pts,[tuple(range(5))],'seam')
    tube('Collar piping',pts[:3],.008,'iron')
    for z in (1.09,1.22,1.35):
        tube('Braided uniform button',[(s*.081,-.152,z),(s*.081,-.178,z)],.021,'brass',12)
oval('Belt',[(0,0,1.07,.246,.157),(0,0,1.13,.242,.158)],'leather')
block('Buckle',(0,-.162,1.102),(.105,.035,.063),'brass')
oval('Standing collar',[(0,0,1.55,.15,.11),(0,0,1.70,.126,.107)],'seam')
# A milled porcelain face with brow, cheek and jaw profiles and a swept visor.
oval('Porcelain face',[(0,-.045,1.65,.064,.065),(0,-.04,1.70,.097,.101),(0,-.018,1.78,.129,.122),(0,0,1.87,.143,.138),(0,.008,1.97,.137,.128),(0,.008,2.027,.084,.086)],'mask',18)
for s in (-1,1):
    tube('Deep eye recess',[(s*.025,-.139,1.866),(s*.069,-.135,1.872),(s*.102,-.103,1.874)],.014,'visor')
mesh('Carved nose',[(-.02,-.134,1.868),(.02,-.134,1.868),(.024,-.144,1.795),(0,-.179,1.805),(-.024,-.144,1.795)],[(0,1,3),(1,2,3),(0,3,4),(4,3,2)],'skin')
tube('Lip seam',[(-.042,-.123,1.756),(0,-.141,1.751),(.042,-.123,1.756)],.005,'iron')
oval('Peaked cap',[(0,0,1.951,.143,.142),(0,0,1.988,.15,.146),(0,-.014,2.036,.188,.18),(0,-.017,2.075,.175,.164),(0,0,2.092,.113,.114)],'coat',20)
oval('Cap welt',[(0,0,1.965,.148,.144),(0,0,1.979,.152,.147)],'brass',20)
oval('Leather peak',[(0,-.114,1.948,.153,.114),(0,-.105,1.965,.147,.116)],'visor',20)
tube('Cap insignia',[(0,-.177,2.025),(0,-.185,2.025)],.033,'brass',12)
x=.412;y=-.086
tube('Swing handle',[(x-.083,y,.70),(x-.078,y,.79),(x-.04,y,.834),(x+.04,y,.834),(x+.078,y,.79),(x+.083,y,.70)],.012,'brass')
oval('Lamp chimney',[(x,y,.46,.068,.068),(x,y,.50,.083,.083),(x,y,.63,.064,.064),(x,y,.67,.052,.052)],'lamp',12)
for z in (.449,.677):
    oval('Spun brass housing',[(x,y,z-.026,.073,.073),(x,y,z,.096,.096),(x,y,z+.024,.075,.075)],'brass',14)
for j in range(4):
    a=j*pi/2; tube('Wire guard',[(x+.079*cos(a),y+.079*sin(a),.455),(x+.088*cos(a+.4),y+.088*sin(a+.4),.57),(x+.074*cos(a+.8),y+.074*sin(a+.8),.676)],.007,'iron')
finish('inspector')
# Arrange the editable collections for inspection and frame the opening viewport.
for collection,offset in zip([g for g in bpy.data.collections if g.name[:2] in ('01','02','03','04')],[-4,0,2.4,4.0]):
    for obj in collection.objects:obj.location.x+=offset
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_distance=12
        area.spaces.active.region_3d.view_rotation=Vector((7,-11,6)).to_track_quat('Z','Y')
        area.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tools'/'StationModels.blend'),compress=True)
