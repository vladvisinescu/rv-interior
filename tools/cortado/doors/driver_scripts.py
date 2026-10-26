"""Development-only native driver-door bindings for the three Cortado editions."""
EDITIONS = ('Nightcap', 'Sunbrew', 'CriticalBrew')


def with_driver_door(script, edition):
    """Add one native part model without replacing inherited access/state rules."""
    assert edition in EDITIONS
    stem = 'Cortado_' + edition
    assert script.count('vehicle Cortado65' + edition) == 1
    assert 'template! = StepVan,' in script
    assert 'part DoorFrontLeft' not in script, 'Driver binding already present; start from its base definition'
    model = f'''    model {stem}_DriverDoor
    {{
        mesh = vehicles/{stem}_DriverDoor|{stem}_DriverDoor,
        texture = Vehicles/{stem},
        shader = CortadoDriverDoor,
        static = false,
        scale = 0.1,
    }}
'''
    part = f'''        /* Native driver door: inherited locks, keys, sounds and seat access. */
        part DoorFrontLeft
        {{
            setAllModelsVisible = true,
            model Default
            {{
                file = {stem}_DriverDoor,
                offset = 0.0 0.0 0.0,
                rotate = 0.0 0.0 0.0,
            }}
            anim Close {{ anim = CortadoDriverClosing, rate = 2.5, }}
            anim Open {{ anim = CortadoDriverClosing, reverse = true, rate = 2.0, }}
            anim Closed {{ anim = CortadoDriverClosing, reverse = true, animate = false, }}
            anim Opened {{ anim = CortadoDriverClosing, animate = false, }}
        }}
'''
    assert script.count('module Base\n{\n') == 1
    assert script.count('        passenger FrontLeft\n') == 1
    return script.replace('module Base\n{\n', 'module Base\n{\n' + model, 1).replace(
        '        passenger FrontLeft\n', part + '        passenger FrontLeft\n', 1)
