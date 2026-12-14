#!/usr/bin/env bash
# Mix + master + encode + QC sheet (adapted from the iOceane skill's finish.sh; no plate: the HTML frames are opaque).
# Usage: finish.sh <frames_dir> <vo_clean.wav> <music.wav> <out.mp4> <duration> [fps=30]
# - music ducked under the VO (sidechain), mastered to -14 LUFS / -1.5 dBTP (two-pass loudnorm)
# - vignette + film grain, two-pass x264 at 5.2 Mbps (~27 MB for 40 s)
# - writes <out>_qc.jpg: 18 frames from the FINAL file. Look at it before delivering.
set -eu
F=$1; VO=$2; MU=$3; OUT=$4; DUR=$5; FPS=${6:-30}; W=$(mktemp -d)
ffmpeg -v error -y -i "$VO" -i "$MU" -filter_complex "[0]aformat=channel_layouts=stereo,apad=whole_dur=$DUR,asplit=2[vo][sc];[1]volume=0.55,atrim=0:$DUR[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350:makeup=1[md];[vo][md]amix=inputs=2:normalize=0:weights=1 0.9,atrim=0:$DUR" -ar 48000 $W/pre.wav
J=$(ffmpeg -hide_banner -i $W/pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i $W/pre.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 $W/mix.wav
VF="split[m][g];[g]gblur=sigma=28[gb];[m][gb]blend=all_mode=screen:all_opacity=0.12,vignette=angle=PI/4.6:mode=forward,noise=alls=8:allf=t,format=yuv420p"   # soft bloom + film vignette + grain
ffmpeg -v error -y -framerate $FPS -i "$F/%05d.jpg" -vf "$VF" -c:v libx264 -preset slow -b:v 5200k -pass 1 -passlogfile $W/p -an -f mp4 /dev/null
ffmpeg -v error -y -framerate $FPS -i "$F/%05d.jpg" -i $W/mix.wav -vf "$VF" -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 5200k -maxrate 8000k -bufsize 10000k -pass 2 -passlogfile $W/p -profile:v high -pix_fmt yuv420p -r $FPS -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t $DUR "$OUT" 2>&1 | grep -v "2pass stats" || true
ls -la "$OUT"; ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:| Peak:" | tail -2
i=0; for t in $(python3 -c "print(' '.join(str(round(0.6+k*($DUR-1.2)/17,2)) for k in range(18)))"); do ffmpeg -v error -y -ss $t -i "$OUT" -frames:v 1 -vf scale=216:-1 $W/q_$(printf %02d $i).jpg; i=$((i+1)); done
ffmpeg -v error -y -pattern_type glob -i "$W/q_*.jpg" -vf tile=9x2 "${OUT%.mp4}_qc.jpg"; echo "QC sheet: ${OUT%.mp4}_qc.jpg"
rm -rf "$W"
