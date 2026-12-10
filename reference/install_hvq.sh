#!/bin/bash
set -euo pipefail

BOX_URL=https://gitlab.com/POWHEG-BOX/V2/POWHEG-BOX-V2.git
BOX_COMMIT=3bd199236157a5b95e15af3ae2f6a6bd9eb77e19
HVQ_URL=https://gitlab.com/POWHEG-BOX/V2/User-Processes/hvq.git
HVQ_COMMIT=21b3dd9baf2290db412687854606ac967a92b10b

ref=$(cd "$(dirname "$0")" && pwd)
box=$ref/POWHEG-BOX-V2

fetch() { # url commit directory
    [ -e "$3/.git" ] || git clone "$1" "$3"
    git -C "$3" checkout --quiet --detach "$2"
}

fetch "$BOX_URL" "$BOX_COMMIT" "$box"
fetch "$HVQ_URL" "$HVQ_COMMIT" "$box/hvq"

# the LCG setup script reads unset variables
set +u
source "$ref/../setup.sh"
set -u

make -C "$box/hvq" -j8 pwhg_main
echo "Built $box/hvq/pwhg_main"
