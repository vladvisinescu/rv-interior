"""Original material encoding for the Cortado satin shader; RGB keeps lamp IDs.

Mask alpha stores perceptual roughness. Optical/lamp RGB zones retain the native
bindings; custom material zones do not overlap them. No extra texture is needed.
"""
MATERIAL_ZONES={
    'paint':(.125,.125,.125),
    'metal':(.125,.75,.875),
    'rubber':(.375,.875,.125),
    'solar':(.375,.125,.875),
    'cloth':(.875,.375,.125),
}

def finish_profile(name,surface=None):
    name=name.lower()
    if surface in ('glass','privacy_glass'):return 'glass',.24
    if surface=='mirror':return 'mirror',.12
    if any(w in name for w in ('glazing','glass','lens')):return 'glass',.25
    if any(w in name for w in ('rubber','tire')):return 'rubber',.94
    if any(w in name for w in ('canvas','upholstery','seat')):return 'cloth',.96
    if 'photovoltaic' in name:return 'solar',.36
    if any(w in name for w in ('paint','roof','stripe','ribbon','ivory','hobby','window band','fuel can')):return 'paint',.60
    if any(w in name for w in ('steel','metal','armor','charcoal','slate','cases')):return 'metal',.64
    return 'paint',.78
