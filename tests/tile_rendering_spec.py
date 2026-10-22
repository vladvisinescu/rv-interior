"""Check the native tile definitions without replacing the game renderer."""
from io import BytesIO
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent


def definitions(path):
    stream = BytesIO(path.read_bytes())

    def integer():
        return struct.unpack('<i', stream.read(4))[0]

    def line():
        return stream.readline().decode('utf-8').rstrip('\n')

    assert stream.read(4) == b'tdef' and integer() == 1
    result = {}
    for _ in range(integer()):
        name, image = line(), line()
        width, height, sheet_id, count = [integer() for _ in range(4)]
        tiles = []
        for _ in range(count):
            pairs = [(line(), line()) for _ in range(integer())]
            assert len(dict(pairs)) == len(pairs), 'duplicate tile property'
            tiles.append(dict(pairs))
        assert name not in result
        result[name] = (image, width, height, sheet_id, tiles)
    assert not stream.read(), 'unparsed tile-definition bytes'
    return result


original = definitions(ROOT / 'upstream/RV_Interior/media/rvinterior.tiles')
working = definitions(ROOT / 'common/media/rvinterior.tiles')
mask = working['f_rvinterior1'][4][0]
assert mask['RenderLayer'] == 'Floor', 'black exterior mask renders as a standing object'
assert 'diamondFloor' in mask, 'black diamond uses the rectangular floor shaper'
# The mask only changes rendering: no new collision, solidity or buildable floor.
assert set(mask) == {'RenderLayer', 'diamondFloor'}
working['f_rvinterior1'][4][0] = {}
assert working == original, 'unrelated tile properties, sheet IDs or artwork references changed'
print('Exterior mask uses the floor render pass and diamond shaper; all other tile definitions retained')
