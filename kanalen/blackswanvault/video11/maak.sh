#!/bin/bash
# Video 11: render + samenvoegen (stem/mix al klaar). Log C:\Users\rane\bsv-v11.log
cd /c/Users/rane/Documents/vox-lux-routine/kanalen/blackswanvault/video11
export PYTHONUTF8=1
echo "=== $(date +%H:%M) render"; python render11.py > render-uit.log 2>&1; grep -v "Broken pipe" render-uit.log | tail -1
test -s video.mp4 || { echo "GESTOPT: render mislukt"; exit 1; }
ffmpeg -v error -y -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart blackswanvault-berkshire.mp4
ffmpeg -v error -y -i blackswanvault-berkshire.mp4 -vf scale=1280:-2 -c:v libx264 -b:v 400k -maxrate 450k -bufsize 900k -preset fast -c:a aac -b:a 64k -movflags +faststart blackswanvault-berkshire-klein.mp4
ls -la blackswanvault-berkshire*.mp4; echo "=== $(date +%H:%M) V11-KLAAR"
