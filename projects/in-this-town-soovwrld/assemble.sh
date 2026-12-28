#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/kit"
mode="$1"; frames="$2"; out="$3";step=1
[[ "$mode" != draft ]] || step=2
python - "$frames" "$step" <<'PY'
import sys
from pathlib import Path
from PIL import Image
p=Path(sys.argv[1]);step=int(sys.argv[2]);expected={f'{i:04}.jpg' for i in range(1,687,step)}
actual={f.name for f in p.glob('*.jpg')};assert expected==actual,(len(expected),len(actual))
sz=(356,633) if step==2 else (810,1440)
for f in sorted(p.glob('*.jpg')):
    im=Image.open(f);assert im.size==sz,(f,im.size);im.verify()
print('All input plates decoded at exact resolution',len(actual))
PY
sha256sum --check LOCKED-AUDIO.sha256
ffmpeg -v error -y -i locked-mix.flac -c:a pcm_s16le mix2.wav
CAPTION_FONT="${CAPTION_FONT:-/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf}" python post.py "$frames" "$out" "$step"
ffprobe -v error -show_format -show_streams -of json "$out" > "${out%.mp4}.probe.json"
python - "${out%.mp4}.probe.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));v=next(x for x in p['streams'] if x['codec_type']=='video');a=next(x for x in p['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',720),v
assert abs(float(p['format']['duration'])-30)<.06 and int(a['sample_rate'])==48000
print('Verified finished stream',v['nb_frames'],p['format']['duration'],v['width'],v['height'],a['codec_name'])
PY
