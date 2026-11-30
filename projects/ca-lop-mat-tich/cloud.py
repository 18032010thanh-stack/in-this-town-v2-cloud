import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import staging_fixes

ROOT = Path(__file__).resolve().parent
PROFILES = {"540p": ("preview", 540, 960), "1080p": ("final", 1080, 1920)}
FPS = 24
LENGTH = 3600
SHARD_SIZE = 200
FFMPEG = os.environ.get("TOWN_FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("TOWN_FFPROBE", "ffprobe")
BLENDER = os.environ.get("TOWN_BLENDER", "blender")
PILOT = (12, 91, 180, 438, 655, 1070, 1514, 1763, 1914, 2046, 2154, 2852, 3280, 3588)


def run(args, capture=False):
    return subprocess.run([str(v) for v in args], cwd=ROOT, check=True,
                          capture_output=capture, text=capture, encoding="utf-8" if capture else None)


def shots():
    for file in sorted(ROOT.glob("shot-[0-9][0-9].json")):
        yield file, json.loads(file.read_text(encoding="utf-8"))


def check(profile):
    total = 0
    count = 0
    asset_missing = set()
    for file, shot in shots():
        count += 1
        depth = len(shot["frames"])
        if shot["start"] != total or depth == 0:
            raise ValueError(f"Khung hình không liền nhau ở {file.name}")
        total += depth
        for spec in shot["defs"]:
            if spec[3] and not spec[9] and not (ROOT / f"mesh-{spec[3]}.bin").is_file():
                asset_missing.add(spec[3])
    if total != LENGTH or count != 27 or asset_missing:
        raise ValueError((total, count, sorted(asset_missing)))
    audio = run([FFPROBE,"-v","error","-show_format","-of","json","audio.m4a"], True) if profile != "kiem-tra" else None
    if audio and abs(float(json.loads(audio.stdout)["format"]["duration"])-150) > .04:
        raise ValueError("Âm thanh phải dài 150 giây")
    matrix = [{"first": 1, "last": LENGTH}] if profile=="kiem-tra" else [
        {"first": start, "last": min(start+SHARD_SIZE-1,LENGTH)}
        for start in range(1,LENGTH+1,SHARD_SIZE)
    ]
    print(f"Check đạt: {count} cảnh, {total} khung, {total/FPS:.2f} giây.", flush=True)
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as out:
            out.write(f"matrix={json.dumps(matrix,separators=(',', ':'))}\n")


def render(profile, first, last):
    mode, _, _ = PROFILES["540p" if profile == "kiem-tra" else profile]
    destination = ROOT / "delivery"
    destination.mkdir(exist_ok=True)
    base = [BLENDER,"--background","--factory-startup","-t","4","--python-exit-code","9",
            "--python",ROOT/"render_episode.py","--",mode]
    run([*base,"--portal"])
    if profile == "kiem-tra":
        flags = [param for i in PILOT for param in ("--frame",str(i))]
        run([*base,"--qa",*flags])
        folder = ROOT/"preview-qa"
        for frame in PILOT:
            (folder/f"{frame:04}.png").replace(destination/f"frame-{frame:04}.png")
        return
    active = [i for i, (_, s) in enumerate(shots(), 1)
              if s["start"]+len(s["frames"])>=first and s["start"]<last]
    flags = [param for i in active for param in ("--shot",str(i))]
    run([*base,"--first",first,"--last",last,*flags])
    folder = ROOT / f"{mode}-frames"
    expected = range(first,last+1)
    if any(not (folder/f"{f:04}.png").is_file() for f in expected):
        raise ValueError(f"Thiếu khung {first}–{last}")
    run([FFMPEG,"-v","error","-y","-framerate",FPS,"-start_number",first,
         "-i",folder/"%04d.png","-frames:v",len(expected),"-c:v","libx264",
         "-preset","fast","-crf","12","-pix_fmt","yuv420p",destination/f"part-{first:04}.mp4"])


def stamp(frame):
    cs = round(frame * 100/FPS)
    h, cs = divmod(cs,360000)
    m, cs = divmod(cs,6000)
    s, cs = divmod(cs,100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def localized(text):
    return re.sub(r"\b(?:minh|linh)\b",lambda m:"JAX" if m[0].lower()=="minh" else "LILY",text,
                  flags=re.IGNORECASE)


def project(cf, fov, point):
    dx,dy,dz = (p-c for p,c in zip(point,cf[:3]))
    local_x = dx*cf[3]+dy*cf[6]+dz*cf[9]
    local_y = dx*cf[4]+dy*cf[7]+dz*cf[10]
    local_z = dx*cf[5]+dy*cf[8]+dz*cf[11]
    if local_z > -0.06:
        return None
    lens = -960/(local_z*math.tan(math.radians(fov/2)))
    x,y = round(540+local_x*lens),round(960-local_y*lens)
    return (min(1010,max(70,x)),y) if -20 < x < 1100 and 60 < y < 1680 else None


def overlays():
    ass=(ROOT/"captions_vi.ass").read_text(encoding="utf-8")
    ass=ass.replace("[Events]", "Style: Game,Liberation Sans,46,&H00E8FBFF,&H00E8FBFF,"
                    "&H8A22304A,&H88242B45,-1,0,0,0,100,100,0,0,3,6,0,5,10,10,10,1\n"
                    "Style: HUD,Liberation Sans,64,&H00FFFFFF,&H00FFFFFF,&H002B2752,"
                    "&H8021263B,-1,0,0,0,100,100,0,0,3,10,0,5,10,10,10,1\n\n[Events]")
    events=[]
    for _,shot in shots():
        current,last_hud,from_frame="",None,0
        for k,(cf,fov,_,_,_,_,labels,hud) in enumerate(shot["frames"]):
            frame=shot["start"]+k
            for text,point,color in labels:
                loc=project(cf,fov,point)
                if loc:
                    events.append(f"Dialogue: 2,{stamp(frame)},{stamp(frame+1)},Game,,0,0,0,,"
                                  +r"{\pos("+f"{loc[0]},{loc[1]}"+")}"
                                  +localized(text))
            if hud != last_hud:
                if current:
                    events.append(f"Dialogue: 3,{stamp(from_frame)},{stamp(frame)},HUD,,0,0,0,,"
                                  +r"{\pos(540,280)}"+localized(current))
                current,last_hud,from_frame=hud,hud,frame
        if current:
            events.append(f"Dialogue: 3,{stamp(from_frame)},{stamp(shot['start']+len(shot['frames']))},"
                          +r"HUD,,0,0,0,,{\pos(540,280)}"+localized(current))
    (ROOT/"program.ass").write_text(ass.rstrip()+"\n"+"\n".join(events)+"\n",encoding="utf-8")


def assemble(profile):
    _,width,height=PROFILES[profile]
    incoming=ROOT/"delivery"
    paths = [incoming/f"part-{n:04}.mp4" for n in range(1,LENGTH+1,SHARD_SIZE)]
    if not all(p.is_file() for p in paths):
        raise ValueError("Chưa tải đủ các đoạn render")
    (ROOT/"parts.txt").write_text("".join(f"file 'delivery/{p.name}'\n" for p in paths),encoding="utf-8")
    overlays()
    out=ROOT/"deliverable"
    out.mkdir(exist_ok=True)
    result=out/f"Ca Lop Mat Tich - {profile}.mp4"
    run([FFMPEG,"-v","error","-y","-f","concat","-safe","0","-i","parts.txt",
         "-i","audio.m4a","-vf","ass=program.ass","-map","0:v:0","-map","1:a:0","-r",FPS,
         "-t","150","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",
         "-c:a","copy","-movflags","+faststart",result])
    data=json.loads(run([FFPROBE,"-v","error","-show_streams","-of","json",result],True).stdout)
    picture,sound=data["streams"]
    assert (picture["width"],picture["height"],picture["r_frame_rate"],int(picture["nb_frames"])) == (
        width,height,"24/1",LENGTH), picture
    assert abs(float(sound["duration"])-150) < .05 and sound["codec_type"]=="audio", sound
    print(f"Đã kiểm video {width} × {height} · {FPS} fps · 150 giây.",flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["check","render","assemble"])
    parser.add_argument("profile",choices=[*PROFILES,"kiem-tra"])
    parser.add_argument("first",type=int,nargs="?",default=1)
    parser.add_argument("last",type=int,nargs="?",default=LENGTH)
    args=parser.parse_args()
    staging_fixes.apply(ROOT)
    if args.command=="check":
        check(args.profile)
    elif args.command=="render":
        render(args.profile,args.first,args.last)
    else:
        assemble(args.profile)


if __name__ == "__main__":
    main()
