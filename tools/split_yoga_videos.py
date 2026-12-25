#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""无损拆分超过 36 MB 的瑜伽视频段，保证每段可通过 GitHub API 上传。"""
import json, math, re, subprocess, sys
from pathlib import Path

FF = r"C:\Users\JY-zqx\AppData\Roaming\Python\Python313\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
ROOT = Path(r"D:/00手工站点/手工与瑜伽站点")
DATA = ROOT / "assets/data/yoga.json"
VIDEO_DIR = ROOT / "assets/videos/yoga"
POSTER_DIR = ROOT / "assets/images/yoga"
LIMIT_MB = 36.0


def probe_duration(path):
    p = subprocess.run([FF, "-hide_banner", "-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", p.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {cmd[:8]}\n{p.stderr[-1000:]}")


def main():
    items = json.loads(DATA.read_text(encoding="utf-8"))
    out = []
    for d in items:
        src = ROOT / d["file"]
        size = src.stat().st_size / 1048576
        if size <= LIMIT_MB:
            out.append(d)
            continue
        dur = probe_duration(src)
        n = max(2, math.ceil(size / LIMIT_MB))
        seg = dur / n
        tmp = VIDEO_DIR / (d["id"] + "_seg%02d.mp4")
        for old in VIDEO_DIR.glob(d["id"] + "_seg*.mp4"):
            old.unlink()
        run([FF, "-hide_banner", "-loglevel", "error", "-i", str(src),
             "-f", "segment", "-segment_time", f"{seg:.3f}", "-c", "copy",
             "-reset_timestamps", "1", "-y", str(tmp)])
        chunks = sorted(VIDEO_DIR.glob(d["id"] + "_seg*.mp4"))
        print(f"{d['id']} ({size:.1f} MB) -> {len(chunks)} parts", flush=True)
        for i, chunk in enumerate(chunks):
            fid = f"{d['id']}-s{i+1}"
            final = VIDEO_DIR / (fid + ".mp4")
            chunk.replace(final)
            poster = POSTER_DIR / (fid + ".jpg")
            run([FF, "-hide_banner", "-loglevel", "error", "-ss", "3", "-i", str(final),
                 "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "4", "-y", str(poster)])
            csize = round(final.stat().st_size / 1048576, 1)
            title = d["title"] + f" · 第{i+1}/{len(chunks)}节"
            out.append({
                "id": fid, "title": title, "kind": d["kind"], "part": d["part"], "parts": d["parts"],
                "startMin": round(d["startMin"] + i * seg / 60), "durationMin": round(seg / 60),
                "file": f"assets/videos/yoga/{fid}.mp4",
                "poster": f"assets/images/yoga/{fid}.jpg",
                "sizeMB": csize,
            })
            print(f"    {fid}: {csize} MB", flush=True)
        src.unlink()
        (POSTER_DIR / (d["id"] + ".jpg")).unlink(missing_ok=True)

    DATA.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "assets/js/yoga-data.js").write_text(
        "/* 自动生成：由 tools/build_yoga_videos.py 同步 */\nwindow.YOGA_DATA = " +
        json.dumps(out, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    print(f"TOTAL {len(out)} videos, {sum(i['sizeMB'] for i in out):.1f} MB, max {max(i['sizeMB'] for i in out):.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
