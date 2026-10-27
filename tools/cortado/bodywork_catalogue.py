"""Original Cortado fabrication catalogue; no DAMN/third-party dependency."""
PARTS=[
 dict(key='FrontDoor',label='Cortado front door',weight=10,icon='CarDoorFront',world='CarDoor',slots=['DoorFrontLeft','DoorFrontRight'],legacy='FrontCarDoor2',skill=5,metal=3,small=2,screws=6,hinges=2,fuel=8),
 dict(key='RearDoor',label='Cortado rear entry door',weight=10,icon='CarDoorRear',world='CarDoor',slots=['DoorRear'],legacy=['RearCarDoorDouble2','RearCarDoor2'],skill=5,metal=4,small=2,screws=6,hinges=3,fuel=10),
 dict(key='ServicePanels',label='Cortado service panel set',weight=8,icon='EngineDoor',world='CarHood',slots=['EngineDoor'],legacy='EngineDoor2',skill=4,metal=3,small=2,screws=6,hinges=2,fuel=6),
 dict(key='Windshield',label='Cortado split windshield set',weight=8,icon='CarWindshield',world='CarWindshield',slots=['Windshield'],legacy='Windshield2',skill=3,glass=4,tape=4),
 dict(key='RearWindshield',label='Cortado rear door glazing',weight=3,icon='SideWindow',world='CarWindow',slots=['WindshieldRear'],legacy='RearWindshield2',skill=3,glass=2,tape=2),
 dict(key='CabWindow',label='Cortado cab window',weight=3,icon='SideWindow',world='CarWindow',slots=['WindowFrontLeft','WindowFrontRight'],legacy='FrontWindow2',skill=3,glass=2,tape=2),
 dict(key='LivingWindow',label='Cortado living-area window',weight=3,icon='SideWindow',world='CarWindow',slots=['WindowRearLeft','WindowRearRight'],legacy='RearWindow2',skill=3,glass=3,tape=3),
 dict(key='FrontBumper',label='Cortado front bumper assembly',weight=12,icon='EngineDoor',world='CarHood',slots=['CortadoFrontAssembly'],skill=4,metal=4,small=2,screws=8,fuel=8,trim='stock'),
 dict(key='Plough',label='Cortado snowplough assembly',weight=35,icon='EngineDoor',world='CarHood',slots=['CortadoFrontAssembly'],skill=6,metal=10,small=4,screws=12,fuel=16,trim='equipped'),
 dict(key='RearBumper',label='Cortado rear bumper set',weight=8,icon='EngineDoor',world='CarHood',slots=['CortadoRearBumper'],skill=4,metal=3,small=2,screws=8,fuel=6),
 dict(key='BodyArmour',label='Cortado fixed armour and guard kit',weight=25,icon='EngineDoor',world='CarHood',slots=['CortadoBodyArmour'],skill=6,metal=8,small=4,screws=16,fuel=14,trim='equipped'),
]
for part in PARTS:
    part['item']='Cortado'+part['key']
    part['recipe']='CortadoMake'+part['key']

def bindings(equipped):
    return {slot:part for part in PARTS if part.get('trim') in (None,'equipped' if equipped else 'stock') for slot in part['slots']}
