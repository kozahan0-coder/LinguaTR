#!/bin/sh
# This is a source-runtime launcher, not a frozen executable.
set -eu
ROOT=${LINGUATR_PREVIEW_ROOT:-/opt/linguatr-preview}
STATE=${XDG_DATA_HOME:-$HOME/.local/share}/LinguaTR/runtime9
if [ "${1:-}" = --diagnostics ]; then
    if [ -x "$STATE/venv/bin/python" ]; then exec "$STATE/venv/bin/python" "$ROOT/tools/preflight.py"; fi
    exec python3 "$ROOT/tools/preflight.py"
fi
umask 077
mkdir -p "$STATE"
# A failed or interrupted installation is retried. Never modify system Python.
exec 9>"$STATE/setup.lock"
flock 9
VENV="$STATE/venv"
if [ ! -x "$VENV/bin/python" ]; then python3 -m venv "$VENV"; fi
if ! "$VENV/bin/python" -c 'from PySide6 import QtCore, QtGui, QtQml, QtQuick, QtMultimedia, QtWidgets; assert (6,7) <= tuple(map(int,QtCore.qVersion().split(".")[:2])) < (7,0)' ; then
    printf '\nLinguaTR: İlk kullanım için Qt çalışma ortamı kuruluyor. İnternet gerekebilir.\n'
    if [ -n "${LINGUATR_WHEELHOUSE:-}" ]; then
        if ! "$VENV/bin/python" -m pip install --no-index --find-links "$LINGUATR_WHEELHOUSE" -r "$ROOT/requirements.txt"; then
            printf '\nYerel Qt paketleri kurulamadı; Python sürümü ve işletim sistemi ile uyumlu wheel dosyalarını kontrol edin.\n' >&2
            exit 1
        fi
    elif ! "$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"; then
        printf '\nQt kurulamadı. İnternet bağlantısını kontrol edip tekrar açın. Öğrenci dosyaları değiştirilmedi.\n' >&2
        exit 1
    fi
fi
flock -u 9
exec 9>&-
exec "$VENV/bin/python" "$ROOT/main.py" "$@"
