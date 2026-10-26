"""Cortado equipped/stock identities and explicit exterior equipment policy."""
REVISION='six-cortado-20261026'
MASTER_SHA='e0401c4b59277723391333edad986b921168c78f53eb8b4a150ec4bff3eb59e7'
COLORS=('Nightcap','Sunbrew','CriticalBrew')
EDITIONS=COLORS+tuple(e+'Stock' for e in COLORS)
DISPLAY={'Nightcap':'Pewter','Sunbrew':'Sunbrew','CriticalBrew':'Critical Brew'}

def color_key(edition):
    assert edition in EDITIONS
    return edition.removesuffix('Stock')

def semantic(name):
    for prefix in ('Nightcap preview | ','Vehicle roof | '):
        if name.startswith(prefix):return name[len(prefix):]
    return name

# No positional/substring guesses for structural shells, seals or door hardware.
STOCK_REMOVE=(
    'Armor ', 'Driver armor panel', 'Passenger armor panel',
    'Headlamp guard ', 'Headlamp protective hoop', 'Ladder rung',
    'Living shutter ', 'Rear door armor fixing', 'Rear door lower armor',
    'Rear door shutter ', 'Rear door window guard', 'Rear guard ',
    'Rear ladder rail', 'Rear spare ', 'Recovery ', 'Shackle pin',
    'Shutter ', 'Spare mounting cradle', 'Winch ', 'Wound steel recovery cable',
    'Windscreen frame anchor', 'Windscreen guard frame', 'Windscreen horizontal guard',
    'Fold-out entry step', 'Entry step support',
    'Door concept | Rear folding step pivot', 'Door concept | Rear step anti slip tread',
    'Detail fix | Ladder ', 'Nightcap vent | ',
)
AUDIT_FACTORY=(
    'Audit fix | Clearance lamp ', 'Audit fix | Driver fixed sill groove ',
    'Audit fix | Passenger fixed sill groove ', 'Audit fix | Driver mirror mounting boss',
    'Audit fix | Passenger mirror mounting boss', 'Audit fix | Wiper pivot boot ',
    'Audit fix | Rear hinge ',
)

def stock_equipment(name, ancestors=()):
    if name.startswith('Vehicle roof | ') or any(n.startswith('Vehicle roof | ') for n in ancestors):return True
    n=semantic(name)
    if n.startswith('Audit fix | '):return not n.startswith(AUDIT_FACTORY)
    return n.startswith(STOCK_REMOVE)
