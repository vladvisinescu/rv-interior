#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
MAC_ROOT="/Users/visinescu/Applications/PZ Testing"
MAC_MOD="${MAC_ROOT}/UserData/mods/RVInteriorRepair"
DECK_HOST="steamdeck"
STEAM_ROOT="/home/deck/.local/share/Steam"
PZ_ROOT="${STEAM_ROOT}/steamapps/compatdata/108600/pfx/drive_c/users/steamuser/Zomboid"
DECK_MOD="${PZ_ROOT}/mods/RVInteriorRepair"
MODE="${1:---all}"
case "${MODE}" in --all|--mac|--deck) ;; *) echo 'Usage: sync-previews.sh [--all|--mac|--deck]' >&2; exit 2 ;; esac
test "$#" -le 1
test -d "${REPO_ROOT}/common/media"
grep -qx 'id=RVInteriorRepair' "${REPO_ROOT}/42/mod.info"
"${SCRIPT_DIR}/validate.sh"

sync_payload() {
    local payload="$1" destination="$2"
    case "${payload}" in common|42) ;; *) return 2 ;; esac
    # Deletion is restricted to one named runtime payload directory.
    case "${destination}" in
        "${MAC_MOD}/${payload}/"|"${DECK_HOST}:${DECK_MOD}/${payload}/") ;;
        *) echo 'Unexpected preview destination' >&2; return 2 ;;
    esac
    rsync -a --delete --exclude=.DS_Store "${REPO_ROOT}/${payload}/" "${destination}"
    local differences
    differences=$(rsync -acni --delete --exclude=.DS_Store "${REPO_ROOT}/${payload}/" "${destination}")
    if [[ -n "${differences}" ]]; then
        printf '%s\n' "${differences}" >&2
        echo '[RVInteriorRepair deploy] Checksum parity failed.' >&2
        return 1
    fi
    echo "[RVInteriorRepair deploy] Verified ${destination}"
}

if [[ "${MODE}" != --deck ]]; then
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
    sync_payload common "${MAC_MOD}/common/"
    sync_payload 42 "${MAC_MOD}/42/"
    if grep -Eq '^[[:space:]]*mod = RVInteriorRepair([,[:space:]]|$)' "${MAC_ROOT}/UserData/mods/default.txt"; then
        echo '[RVInteriorRepair deploy] Mac preview ENABLED in default.txt; no configuration changed.'
    else
        echo '[RVInteriorRepair deploy] Mac preview disabled in default.txt; no configuration changed.'
    fi
fi

if [[ "${MODE}" != --mac ]]; then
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
if grep -Eq '^[[:space:]]*mod = RVInteriorRepair([,[:space:]]|$)' '${PZ_ROOT}/mods/default.txt'; then
    echo '[RVInteriorRepair deploy] Deck preview ENABLED in default.txt; no configuration changed.'
else
    echo '[RVInteriorRepair deploy] Deck preview disabled in default.txt; no configuration changed.'
fi
EOF
)
    echo '[RVInteriorRepair deploy] Validating Steam Deck Steam/Proton paths.'
    ssh -o BatchMode=yes -o ConnectTimeout=8 "${DECK_HOST}" "${REMOTE_CHECK}"
    sync_payload common "${DECK_HOST}:${DECK_MOD}/common/"
    sync_payload 42 "${DECK_HOST}:${DECK_MOD}/42/"
fi
echo '[RVInteriorRepair deploy] Selected previews verified. No game launched or mod lists changed.'
