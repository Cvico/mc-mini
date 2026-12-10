#!/bin/bash
set -e
ref=$(cd "$(dirname "$0")" && pwd)
exe=$ref/POWHEG-BOX-V2/hvq/pwhg_main
[ -x "$exe" ] || { echo "$exe not found: run reference/install_hvq.sh first" >&2; exit 1; }
source "$ref/../setup.sh"
cd "$ref/$1"
rm -f pwg*
"$exe" > run.log 2>&1
