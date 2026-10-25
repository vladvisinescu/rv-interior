"""Original mesh construction and vehicle-local inspection for Blender reviews."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def model_matrix(obj):
    """Compose authored transforms up to, but excluding, the vehicle root."""
    result=Matrix.Identity(4)
    current=obj
    while current.parent is not None:
        result=current.matrix_parent_inverse @ current.matrix_basis @ result
        current=current.parent
    return result


def model_points(obj):
    transform=model_matrix(obj)
    return [transform @ v.co for v in obj.data.vertices]


class ModelBuilder:
    def __init__(self,collection,root,factor=1):
        self.collection,self.root,self.factor=collection,root,factor

    def mesh(self,name,vertices,faces,mat,scaled=False,role=None):
        data=bpy.data.meshes.new(name)
        data.from_pydata(vertices if scaled else [(x,y*self.factor,z) for x,y,z in vertices],[],faces)
        data.update()
        bm=bmesh.new();bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data);bm.free()
        obj=bpy.data.objects.new(name,data)
        self.collection.objects.link(obj);obj.parent=self.root
        if mat:data.materials.append(mat)
        if role:obj['model_role']=role
        return obj

    def box(self,name,pos,dims,mat,bevel=0,role=None):
        signs=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),
               (1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
        obj=self.mesh(name,[tuple(pos[i]+s[i]*dims[i]/2 for i in range(3)) for s in signs],
            [(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],mat,role=role)
        if bevel:
            mod=obj.modifiers.new('Manufactured edge','BEVEL');mod.width=bevel;mod.segments=2
        return obj

    def rod(self,name,a,b,radius,mat,sides=16,scaled=False,role=None):
        a,b=Vector(a),Vector(b)
        if not scaled:a.y*=self.factor;b.y*=self.factor
        axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)))
        if u.length<.1:u=axis.cross(Vector((0,1,0)))
        u.normalize();v=axis.cross(u)
        points=[tuple(p+radius*(math.cos(i*math.tau/sides)*u+math.sin(i*math.tau/sides)*v))
                for p in (a,b) for i in range(sides)]
        return self.mesh(name,points,[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+
            [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)],mat,True,role)

    def panel(self,name,axis,depth,thickness,rect,holes,mat,inside=None,outside=1,role=None):
        """Watertight rectangular plate with actual through apertures, all quads."""
        u0,u1,v0,v1=rect
        us=sorted({u0,u1,*[max(u0,min(u1,p)) for h in holes for p in h[:2]]})
        vs=sorted({v0,v1,*[max(v0,min(v1,p)) for h in holes for p in h[2:]]})
        filled={(i,j) for i in range(len(us)-1) for j in range(len(vs)-1)
                if not any(h[0]<(us[i]+us[i+1])/2<h[1] and
                           h[2]<(vs[j]+vs[j+1])/2<h[3] for h in holes)}
        verts,faces,indices=[],[],{}
        def vertex(layer,i,j):
            key=(layer,i,j)
            if key not in indices:
                d=depth+(-.5 if layer==0 else .5)*thickness
                indices[key]=len(verts)
                verts.append((d,us[i],vs[j]) if axis=='X' else (us[i],d,vs[j]))
            return indices[key]
        for i,j in sorted(filled):
            for layer in (0,1):
                faces.append(tuple(vertex(layer,a,b) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
            for neighbor,edge in [((i,j-1),((i,j),(i+1,j))),((i+1,j),((i+1,j),(i+1,j+1))),
                                  ((i,j+1),((i+1,j+1),(i,j+1))),((i-1,j),((i,j+1),(i,j)))]:
                if neighbor not in filled:
                    (a,b),(c,d)=edge
                    faces.append((vertex(0,a,b),vertex(0,c,d),vertex(1,c,d),vertex(1,a,b)))
        obj=self.mesh(name,verts,faces,mat,role=role)
        if inside:
            obj.data.materials.append(inside)
            dimension=0 if axis=='X' else 1
            for face in obj.data.polygons:
                face.material_index=0 if face.normal[dimension]*outside>.5 else 1
        return obj

    def reveal(self,name,path,z,depth,height,mat):
        outer=[Vector(p) for p in path];inner=[]
        for i,p in enumerate(outer):
            tangent=outer[min(i+1,len(outer)-1)]-outer[max(0,i-1)]
            normal=Vector((tangent.y,-tangent.x)).normalized()
            inner.append(p+normal*depth)
        n=len(path)
        verts=[(p.x,p.y,zz) for zz in (z-height/2,z+height/2) for loop in (outer,inner) for p in loop]
        faces=[]
        for i in range(n-1):
            faces.extend([(i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1),
                          (i,2*n+i,2*n+i+1,i+1),(n+i,n+i+1,3*n+i+1,3*n+i)])
        faces.extend([(0,n,3*n,2*n),(n-1,2*n-1,4*n-1,3*n-1)])
        return self.mesh(name,verts,faces,mat,role='glazing_reveal')
