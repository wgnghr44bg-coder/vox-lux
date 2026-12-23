#!/bin/sh
# 18 dec: stem opbouwen + woordtijden + tempowachter in één keer
cd "$(dirname "$0")"
python bouw_stem.py bouw && /c/Users/rane/whisper-venv/Scripts/python woordtijden_fw.py 2>&1 | tail -1 && python ../../../tools/tempowachter.py . ; cat TEMPOWACHTER.md
