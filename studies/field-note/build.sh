#!/bin/sh
set -eu
cd "$(dirname "$0")"
ffmpeg -v error -y -f lavfi -i "flite=voice=slt:text='Watch the bud.'" -af 'aresample=48000,highpass=f=85,acompressor=threshold=0.1:ratio=2:makeup=2,alimiter=limit=0.85:level=0' -ac 1 voice-a.wav
ffmpeg -v error -y -f lavfi -i "flite=voice=slt:text='Now the petals uncurl.'" -af 'aresample=48000,highpass=f=85,acompressor=threshold=0.1:ratio=2:makeup=2,alimiter=limit=0.85:level=0' -ac 1 voice-b.wav
python3 mix.py
node graphics.cjs | ffmpeg -v error -y -i flower.mp4 \
  -f rawvideo -pixel_format rgba -video_size 1280x720 -framerate 30 -i - \
  -i mix.wav -i captions.vtt \
  -filter_complex "[0:v]setpts=1.65*PTS,fps=30,scale=768:432,pad=1280:720:52:126,tpad=stop_mode=clone:stop_duration=2[plate];[plate][1:v]overlay=shortest=1[out]" \
  -map '[out]' -map 2:a -map 3:s -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -c:s mov_text -metadata:s:s:0 language=eng -movflags +faststart -t 10 field-note.mp4
