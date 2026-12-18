"""Bake the station into four cullable cells. Each cell has one opaque surface.

Run with Python 3 from any directory. Blender source meshes retain their original
silhouettes. Vertex colours hold light pools and contact shading in linear RGB.
"""
import array
import json
import math
import struct
from pathlib import Path

ART=Path(__file__).resolve().parents[1]/'art'
UVS=((0,0),(0,1),(1,1),(1,0))
def srgb(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def rgb(s):
    return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
WHITE=(1.,1.,1.)
def atlas(slot,u,v):
    return ((slot%4+(2+252*u)/256)/4,(slot//4+(2+252*v)/256)/4)
def shading(p,n,color,lit):
    x,y,z=p
    # Light bounces from warm platform lamps and cyan carriage windows.
    dz=(z+22+3)%6-3
    pool=math.exp(-((x+.4)/4.6)**2-(dz/2.45)**2)
    train=math.exp(-((x-5.65)/3.4)**2)*(.5+.5*math.cos(z*1.6)**2)
    form=.84+.16*n[1]+.05*n[0]+.045*n[2]
    shadow=1.
    if y<.07 and x<0:
        for bz in (-13,5,11):
            shadow-=.43*math.exp(-((x+3.9)/.75)**2-((z-bz)/1.4)**2)
    if y<.07 and x>2:
        shadow-=.32*math.exp(-((x-3.95)/.54)**2-(dz/.63)**2)
    base=(.46+.53*pool+.13*train,.54+.40*pool+.26*train,.58+.22*pool+.28*train)
    return tuple(round(255*srgb(min(1,max(0,c*(1 if lit else b*form*shadow))))) for c,b in zip(color,base))+(255,)
class Cell:
    def __init__(self):
        self.pos=[]; self.uv=[]; self.col=[]; self.idx=[]
    def vertex(self,p,n,c,uv,lit=False):
        self.pos.extend(p); self.uv.extend(uv); self.col.extend(shading(p,n,c,lit))
    def quad(self,points,n,c,slot=0,lit=False):
        a=len(self.col)//4
        for p,uv in zip(points,UVS): self.vertex(p,n,c,atlas(slot,*uv),lit)
        self.idx.extend((a,a+1,a+2,a,a+2,a+3))
cells=[Cell() for _ in range(4)]
def cell(z):return cells[min(3,max(0,int((z+26)//13)))]
def face(p,n,c,slot=0,lit=False):
    cell(sum(a[2] for a in p)/4).quad(p,n,c,slot,lit)
def box(x,y,z,w,h,d,tint,slot=0,lit=False):
    c=rgb(tint); a,b=x-w/2,x+w/2; l,t=y-h/2,y+h/2; f,k=z-d/2,z+d/2
    for p,n in [
        ([(a,t,k),(a,l,k),(b,l,k),(b,t,k)],(0,0,1)),
        ([(b,t,f),(b,l,f),(a,l,f),(a,t,f)],(0,0,-1)),
        ([(b,t,k),(b,l,k),(b,l,f),(b,t,f)],(1,0,0)),
        ([(a,t,f),(a,l,f),(a,l,k),(a,t,k)],(-1,0,0)),
        ([(a,t,f),(a,t,k),(b,t,k),(b,t,f)],(0,1,0)),
        ([(a,l,k),(a,l,f),(b,l,f),(b,l,k)],(0,-1,0))]:
        face(p,n,c,slot,lit)
def wall_panel(z,y,w,h,slot):
    box(-4.94,y,z,.12,h+.1,w+.1,'405054')
    x=-4.871
    face([(x,y+h/2,z+w/2),(x,y-h/2,z+w/2),(x,y-h/2,z-w/2),(x,y+h/2,z-w/2)],(1,0,0),WHITE,slot,True)
# Lay out contiguous surfaces rather than intersecting rows of individual tile boxes.
for z in range(-26,26):
    for x in range(-5,5):
        face([(x,0,z),(x,0,z+1),(x+1,0,z+1),(x+1,0,z)],(0,1,0),WHITE,1)
    face([(4.32,.012,z),(4.32,.012,z+1),(4.65,.012,z+1),(4.65,.012,z)],(0,1,0),WHITE,3)
    for y in range(5):
        face([(-5,y+1,z+1),(-5,y,z+1),(-5,y,z),(-5,y+1,z)],(1,0,0),WHITE,2)
    for x in range(-5,11,2):
        face([(x,4.48,z+1),(x,4.48,z),(x+2,4.48,z),(x+2,4.48,z+1)],(0,-1,0),WHITE,4)
    box(7,-.64,z,3.7,.16,.30,'70675a')
for z in [-19.5,-6.5,6.5,19.5]:
    box(-4.975,1.34,z,.035,.17,13,'c2754f')
    box(-4.973,1.47,z,.036,.036,13,'dfbc7e')
    box(4.95,-.31,z,.1,.62,13,'566065')
    for x in (6.50,8.10):box(x,-.49,z,.13,.18,13,'a0a8a6')
    for y in (3.78,3.91):box(-4.9,y,z,.09,.075,13,'6d7370')
    for x in (-2.4,2.4):box(x,4.25,z,.17,.18,13,'586963')
for z in (-26,26):box(0,2,z,10,4,.42,'58706c',2)
for z in range(-22,24,6):
    box(3.95,2.13,z,.32,4.26,.38,'66817e')
    for y,w,h in [(.13,.50,.26),(1.48,.34,.22),(4.07,.64,.24)]:
        box(3.95,y,z,w,h,w,'d5a45f' if y==1.48 else '506364')
    box(0,4.27,z,10,.25,.27,'536568')
    box(-.4,4.10,z,2.66,.12,.32,'263b40')
    # Polished window dividers, painted pinstripes and warm interior transoms.
    for dz in (-2.28,-1.16,1.16,2.28):
        box(5.877,1.48,z+dz,.023,.035,.84,'85ac9e',lit=True)
        box(5.87,1.5,z+dz,.02,.72,.035,'657879')
    box(5.93,.85,z,.035,.035,5.95,'f9c676')
for z,slot in [(-21,7),(-15,6),(-9,5),(-4,9),(3,8),(9,5),(16,6),(21,7)]:
    wall_panel(z,2.42,1.16 if slot==9 else 1.6,1.16 if slot==9 else 1.44,slot)
for z in [-18,0,16]:
    box(3.95,3.1,z,.46,.8,.11,'31474c')
    face([(3.73,3.48,z+.06),(3.73,2.72,z+.06),(4.17,2.72,z+.06),(4.17,3.48,z+.06)],(0,0,1),WHITE,8,True)
box(3.25,.038,-6,2.50,.07,1.2,'e9b46d',3)
def read_model(name):
    b=(ART/(name+'.glb')).read_bytes()
    size=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+size]); begin=28+size
    def values(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        fmt={5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'VEC3':3,'SCALAR':1}[a['type']]
        stride=v.get('byteStride',struct.calcsize('<'+fmt))
        off=begin+v.get('byteOffset',0)+a.get('byteOffset',0)
        return [struct.unpack_from('<'+fmt,b,off+k*stride) for k in range(a['count'])]
    ret=[]
    sc=doc['nodes'][0]['scale']
    for prim in doc['meshes'][0]['primitives']:
        pos=[tuple(a*b for a,b in zip(p,sc)) for p in values(prim['attributes']['POSITION'])]
        normals=[tuple(a/b for a,b in zip(n,sc)) for n in values(prim['attributes']['NORMAL'])]
        mat=doc['materials'][prim['material']]
        tint=tuple(v**(1/2.2) for v in mat['pbrMetallicRoughness']['baseColorFactor'][:3])
        ret.append((pos,normals,[a[0] for a in values(prim['indices'])],tint,mat['name']))
    return ret
def model(name,places):
    original=read_model(name)
    for x,y,z,angle in places:
        dest=cell(z);co,si=math.cos(angle),math.sin(angle)
        for pos,norm,indices,tint,mat in original:
            a=len(dest.col)//4
            for p,n in zip(pos,norm):
                point=(x+co*p[0]+si*p[2],y+p[1],z-si*p[0]+co*p[2])
                den=math.sqrt(sum(q*q for q in n)) or 1
                normal=((co*n[0]+si*n[2])/den,n[1]/den,(-si*n[0]+co*n[2])/den)
                color=tint
                if mat=='glass':
                    # Lit cabin blinds reflected in the dark side windows.
                    t=min(1,max(0,(p[1]-1.4)/.9))
                    color=(.14+.32*t,.29+.30*t,.32+.22*t)
                dest.vertex(point,normal,color,atlas(0,.5,.5),mat in ('lamp','glass'))
            dest.idx.extend(i+a for i in indices)
model('carriage',[(7.3,-.35,z,math.pi) for z in range(-22,24,6)])
model('bench',[(-3.9,0,z,math.pi/2) for z in [-13,5,11]])
model('validator',[(x,0,z,0) for x,z in [(-3,0),(2,-19),(-3,17)]])
def save(i,g):
    binary=bytearray();views=[];access=[]
    def write(data,typ,code,fmt,dim,normalized=False,bounds=False):
        while len(binary)%4:binary.append(0)
        buf=array.array(fmt,data).tobytes()
        views.append(dict(buffer=0,byteOffset=len(binary),byteLength=len(buf)))
        binary.extend(buf)
        a=dict(bufferView=len(views)-1,componentType=code,count=len(data)//dim,type=typ)
        if normalized:a['normalized']=True
        if bounds:
            a['min']=[min(data[k::dim]) for k in range(dim)];a['max']=[max(data[k::dim]) for k in range(dim)]
        access.append(a);return len(access)-1
    attrs={'POSITION':write(g.pos,'VEC3',5126,'f',3,bounds=True),'TEXCOORD_0':write(g.uv,'VEC2',5126,'f',2),'COLOR_0':write(g.col,'VEC4',5121,'B',4,True)}
    indices=write(g.idx,'SCALAR',5123,'H',1)
    doc=dict(asset=dict(version='2.0'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='PlatformCell'+str(i))],meshes=[dict(primitives=[dict(attributes=attrs,indices=indices,material=0)])],materials=[dict(name='PlatformAtlas',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],textures=[dict(source=0)],images=[dict(uri='station_atlas.jpg')],buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=access)
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4);binary+=b'\0'*(-len(binary)%4)
    total=28+len(j)+len(binary)
    (ART/f'platform_{i}.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,total,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
for i,g in enumerate(cells): save(i,g)
