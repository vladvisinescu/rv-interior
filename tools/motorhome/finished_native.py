"""Pure native atlas/vehicle helpers for the original finished-model preview."""
from camper_materials import atlas_texel
import hashlib

SIZE=1024
TILE_W,TILE_H,COLUMNS=128,64,8
MAX_MATERIALS=64
GLASS_MASK=(.125,.5,.875)
MIRROR_MASK=(.875,.5,.125)


def rendering_record(root):
    """Bind a delivery to actual shader bytes without carrying old acceptance."""
    files = ['common/media/shaders/NW_MotorhomeBody' + suffix
             for suffix in ('.frag', '_static.vert')]
    return dict(native_acceptance='pending for each delivery; consult dated evidence for scoped native results',
                evidence='docs/motorhome-cortado-transfer-20261026.md',
                shader_files=[dict(path=p, sha256=hashlib.sha256((root / p).read_bytes()).hexdigest()) for p in files])


def surface_role(material,object_name):
    if material.startswith(('Nomad cab optical glazing','Nomad living optical glazing')):return 'glass'
    if object_name.startswith('Rear-facing cab mirror pane'):return 'mirror'
    return None


def texel(material,color,aged,u,v,surface=None):
    result=atlas_texel(material,color,aged,u,v)
    if surface=='glass':
        result=result[:3]+[.55 if 'cab optical' in material else .62]
    return result


def face_uvs(coords,normal,tile):
    assert 0<=tile<MAX_MATERIALS
    dominant=max(range(3),key=lambda i:abs(normal[i]))
    axes=(1,2) if dominant==0 else ((0,2) if dominant==1 else (0,1))
    points=[(p[axes[0]],p[axes[1]]) for p in coords]
    low=[min(p[i] for p in points) for i in range(2)]
    high=[max(p[i] for p in points) for i in range(2)]
    spans=[high[i]-low[i] for i in range(2)]
    scale=min(24,(TILE_W-5)/max(spans[0],1e-8),(TILE_H-5)/max(spans[1],1e-8))
    center=[(a+b)/2 for a,b in zip(low,high)]
    return [((tile%COLUMNS*TILE_W+TILE_W/2+(p[0]-center[0])*scale)/SIZE,
             (tile//COLUMNS*TILE_H+TILE_H/2+(p[1]-center[1])*scale)/SIZE) for p in points]


def wheel_role(axle,large):
    """The rearmost modeled pair is cosmetic on the four-contact native car."""
    if large and axle < -2:return 'cosmetic'
    return 'physics'


def vehicle_dimensions(large):
    factor=1.18 if large else 1
    return dict(factor=factor,length=6.35 if large else 5.35,
                front=1.66*factor,rear=(-1.30 if large else -1.70)*factor,
                door=.75*factor,cargo=-3.15*factor)
