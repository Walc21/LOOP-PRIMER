#!/bin/sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)
if [ "$#" -gt 1 ]; then
    printf 'Uso: %s [diretório de executáveis]\n' "$0" >&2
    exit 2
fi
DESTINATION=${1:-${XDG_BIN_HOME:-$HOME/.local/bin}}
mkdir -p -- "$DESTINATION"
DESTINATION=$(CDPATH='' cd -- "$DESTINATION" && pwd -P)
COMMAND="$DESTINATION/loop-primer"
TARGET="$ROOT/bin/loop-primer"
if [ -L "$COMMAND" ] && [ "$(readlink -- "$COMMAND")" = "$TARGET" ]; then
    printf 'Comando disponível em %s\n' "$COMMAND"
    exit 0
fi
ln -sT -- "$TARGET" "$COMMAND"
printf 'Comando instalado em %s\n' "$COMMAND"
