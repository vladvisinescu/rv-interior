"""Installed driver leaves preserve the approved assembly and native door rig."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
checks = runpy.run_path(str(ROOT/'tools/cortado/doors/check-assembly.py'))
for edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'):
    result = checks['check_installed'](edition)
    assert result['protected_fixed'] > 25000 and result['protected_moving'] > 1000
    assert result['aperture_rays'] == 9
    if 'omitted_cab_owners' in result:
        assert result['omitted_cab_owners'] == 31, edition+': modeled cab contents remain'
    else:
        assert result['removed_cab_faces'] == 522, edition+': modeled cab contents remain'
    assert result['skeletal']['rigid_clusters'] == 1
    print('Cortado', edition, 'driver door:', result)
print('Cortado driver doors: exact protected closed surfaces, bounded native-triangulated jambs, real apertures, rigid weights and native part clips')
