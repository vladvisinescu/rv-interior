"""Exact decorative cab contents omitted from the exterior Cortado model.

These are source geometry names, not gameplay seats or walkable-map furniture.
Structural floor/sills, wheel tubs, pillars, window frames and door hardware are
intentionally absent from this list. Names are shared by all three palettes.
"""

def numbered(name,count):
    return [name]+[name+'.'+str(i).zfill(3) for i in range(1,count)]

CAB_CONTENT_OWNERS=frozenset(
    numbered('Cab seat backrest',2)+numbered('Cab seat cushion',2)+
    numbered('Cab seat pedestal',2)+['Dashboard']+
    numbered('Instrument chrome bezel',3)+numbered('Instrument dark face',3)+
    numbered('Instrument needle',3)+['Steering column','Steering wheel rim']+
    numbered('Steering wheel spoke',3)+numbered('Upholstery piping',10))
assert len(CAB_CONTENT_OWNERS)==31
EXPECTED_CAB_FACES=522


def omit_cab_contents(polygons,owners,source_faces):
    """Omit whole fixed source faces while retaining all surviving attributes."""
    assert len(polygons)==len(owners)==len(source_faces)
    found={owner for owner in owners if owner in CAB_CONTENT_OWNERS}
    assert found==CAB_CONTENT_OWNERS,('Cab content inventory changed',sorted(found^CAB_CONTENT_OWNERS))
    omitted=[i for i,owner in enumerate(owners) if owner in CAB_CONTENT_OWNERS]
    ids=[source_faces[i] for i in omitted]
    assert len(omitted)==len(set(ids))==EXPECTED_CAB_FACES,'Review a changed cab reduction'
    assert all(isinstance(i,int) and i>=0 for i in ids),'Cab contents must retain original source-face IDs'
    omitted_set=set(omitted)
    kept=[i for i in range(len(polygons)) if i not in omitted_set]
    return ([polygons[i] for i in kept],[owners[i] for i in kept],
        [source_faces[i] for i in kept],kept,
        dict(omitted_cab_owners=sorted(CAB_CONTENT_OWNERS),
             omitted_cab_source_faces=sorted(ids),omitted_cab_faces=len(omitted)))
