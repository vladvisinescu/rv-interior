#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
MAC_ROOT="/Users/visinescu/Applications/PZ Testing"
DECK_HOST="steamdeck"
STEAM_ROOT="/home/deck/.local/share/Steam"
PZ_ROOT="${STEAM_ROOT}/steamapps/compatdata/108600/pfx/drive_c/users/steamuser/Zomboid"
MODE="${1:---all}"
case "${MODE}" in
    --all|--mac|--deck|--mac-pewter|--deck-pewter) MOD_ID=NomadWheels; MOD_DIR=RVInteriorRepair; SOURCE_ROOT="${REPO_ROOT}" ;;
    --all-cortado|--mac-cortado|--deck-cortado) MOD_ID=Cortado; MOD_DIR=Cortado; SOURCE_ROOT="${REPO_ROOT}/packages/Cortado" ;;
    *) echo 'Usage: sync-previews.sh [--all|--mac|--deck|--all-cortado|--mac-cortado|--deck-cortado|--mac-pewter|--deck-pewter]' >&2; exit 2 ;;
esac
# Keep the existing install directories independent of the in-game selection ID.
MAC_MOD="${MAC_ROOT}/UserData/mods/${MOD_DIR}"
DECK_MOD="${PZ_ROOT}/mods/${MOD_DIR}"
test "$#" -le 1
test -d "${SOURCE_ROOT}/common/media"
grep -qx "id=${MOD_ID}" "${SOURCE_ROOT}/42/mod.info"
"${SCRIPT_DIR}/validate.sh"

# A reviewed grey-only delivery must not deploy another chat's concurrent
# motorhome work. The allowlist is fixed, hash-checked and never deletes files.
PEWTER_LIST=""
if [[ "${MODE}" == *-pewter ]]; then
    PEWTER_LIST=$(mktemp)
    trap 'rm -f -- "${PEWTER_LIST}"' EXIT
    python3 - "${REPO_ROOT}" > "${PEWTER_LIST}" <<'PY'
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]);m=json.loads((root/'tools/cortado/native-assets.json').read_text())
assert m['appearance_revision']=='pewter-armour-v4-20261027'
assert not m.get('bodywork_revision'), 'Removable Cortado bodywork requires a complete common/42 sync; a six-file grey transfer would leave missing parts/scripts'
paths=['common/media/models_X/vehicles/Cortado_Nightcap'+s+'.fbx' for s in ('','_DriverDoor')]
paths+=['common/media/textures/Vehicles/Cortado_Nightcap'+s+'.png' for s in ('','_Mask','_Lights','_Surface')]
recorded={f['path']:f['sha256'] for f in m['files']}
for name in paths:
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==recorded[name], name
    print(name)
PY
fi

sync_pewter() {
    local destination="$1"
    case "${destination}" in "${MAC_MOD}/"|"${DECK_HOST}:${DECK_MOD}/") ;; *) return 2 ;; esac
    rsync -a --files-from="${PEWTER_LIST}" "${REPO_ROOT}/" "${destination}"
    local differences
    differences=$(rsync -acni --files-from="${PEWTER_LIST}" "${REPO_ROOT}/" "${destination}")
    [[ -z "${differences}" ]] || { printf '%s\n' "${differences}" >&2; return 1; }
    echo "[RVInteriorRepair deploy] Verified six grey equipped files at ${destination}"
}

sync_payload() {
    local payload="$1" destination="$2"
    case "${payload}" in common|42) ;; *) return 2 ;; esac
    # Deletion is restricted to one named runtime payload directory.
    case "${destination}" in
        "${MAC_MOD}/${payload}/"|"${DECK_HOST}:${DECK_MOD}/${payload}/") ;;
        *) echo 'Unexpected preview destination' >&2; return 2 ;;
    esac
    rsync -a --delete --exclude=.DS_Store "${SOURCE_ROOT}/${payload}/" "${destination}"
    local differences
    differences=$(rsync -acni --delete --exclude=.DS_Store "${SOURCE_ROOT}/${payload}/" "${destination}")
    if [[ -n "${differences}" ]]; then
        printf '%s\n' "${differences}" >&2
        echo '[RVInteriorRepair deploy] Checksum parity failed.' >&2
        return 1
    fi
    echo "[RVInteriorRepair deploy] Verified ${destination}"
}

if [[ "${MODE}" != --deck* ]]; then
    test -f "${MAC_ROOT}/AGENTS.md"
    test -d "${MAC_ROOT}/Game/PZ Testing.app"
    test -d "${MAC_ROOT}/UserData/mods"
    test ! -L "${MAC_ROOT}"
    test ! -L "${MAC_ROOT}/UserData"
    test ! -L "${MAC_ROOT}/UserData/mods"
    test ! -L "${MAC_MOD}"
    test ! -L "${MAC_MOD}/common"
    test ! -L "${MAC_MOD}/42"
    mkdir -p "${MAC_MOD}/common" "${MAC_MOD}/42"
    if [[ -n "${PEWTER_LIST}" ]]; then
        sync_pewter "${MAC_MOD}/"
    else
        sync_payload common "${MAC_MOD}/common/"
        sync_payload 42 "${MAC_MOD}/42/"
    fi
    if grep -Eq "^[[:space:]]*mod = ${MOD_ID}([,[:space:]]|$)" "${MAC_ROOT}/UserData/mods/default.txt"; then
        echo '[RVInteriorRepair deploy] Mac preview ENABLED in default.txt; no configuration changed.'
    else
        echo '[RVInteriorRepair deploy] Mac preview disabled in default.txt; no configuration changed.'
    fi
fi

if [[ "${MODE}" != --mac* ]]; then
    REMOTE_CHECK=$(cat <<EOF
set -eu
test -f '${STEAM_ROOT}/steamapps/libraryfolders.vdf'
test -f '${STEAM_ROOT}/steamapps/appmanifest_108600.acf'
test -d '${PZ_ROOT}'
test -f '${PZ_ROOT}/mods/default.txt'
test ! -L '${PZ_ROOT}'
test ! -L '${PZ_ROOT}/mods'
test ! -L '${DECK_MOD}'
test ! -L '${DECK_MOD}/common'
test ! -L '${DECK_MOD}/42'
mkdir -p '${DECK_MOD}/common' '${DECK_MOD}/42'
if grep -Eq '^[[:space:]]*mod = ${MOD_ID}([,[:space:]]|$)' '${PZ_ROOT}/mods/default.txt'; then
    echo '[RVInteriorRepair deploy] Deck preview ENABLED in default.txt; no configuration changed.'
else
    echo '[RVInteriorRepair deploy] Deck preview disabled in default.txt; no configuration changed.'
fi
EOF
)
    if [[ "${MODE}" == --deck-pewter ]]; then
        ssh -o BatchMode=yes -o ConnectTimeout=8 "${DECK_HOST}" python3 - <<'PY'
import subprocess
rows=subprocess.check_output(['ps','-axo','comm=,args='],text=True).splitlines()
names=('ProjectZomboid64.exe','ProjectZomboid32.exe','zombie.gameStates.MainScreenState','zombie.GameWindow')
assert not any(any(name in row for name in names) for row in rows), 'Quit Project Zomboid on the Deck before syncing grey assets'
print('[RVInteriorRepair deploy] Deck PZ is closed.')
PY
    fi
    echo '[RVInteriorRepair deploy] Validating Steam Deck Steam/Proton paths.'
    ssh -o BatchMode=yes -o ConnectTimeout=8 "${DECK_HOST}" "${REMOTE_CHECK}"
    if [[ -n "${PEWTER_LIST}" ]]; then
        sync_pewter "${DECK_HOST}:${DECK_MOD}/"
    else
        sync_payload common "${DECK_HOST}:${DECK_MOD}/common/"
        sync_payload 42 "${DECK_HOST}:${DECK_MOD}/42/"
    fi
fi
echo '[RVInteriorRepair deploy] Selected previews verified. No game launched or mod lists changed.'
