#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 D:/00手工站点/瑜伽课 的原始课程视频压缩为适合 GitHub Pages 的轻量版本。

输出：
  assets/videos/yoga/*.mp4     压缩后的分段视频（单文件 < 100 MB）
  assets/images/yoga/*.jpg     每段视频的封面
  assets/data/yoga.json        瑜伽课程清单，供页面与 data.js 使用
"""
import glob
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

FF = r"C:\Users\JY-zqx\AppData\Roaming\Python\Python313\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
ROOT = Path(r"D:/00手工站点/手工与瑜伽站点")
SRC_DIR = Path(r"D:/00手工站点/瑜伽课")
VIDEO_DIR = ROOT / "assets/videos/yoga"
POSTER_DIR = ROOT / "assets/images/yoga"
DATA_OUT = ROOT / "assets/data/yoga.json"

# 讲座按最长 60 分钟切分，保证每段 < 100 MB
MAX_SEG_MIN = 60.0
SCALE = "scale='if(gt(iw,ih),640,-2)':'if(gt(iw,ih),-2,608)',fps=20"
PROFILES = {
    "lecture": {"vb": "112k", "maxrate": "140k", "bufsize": "280k"},
    "morning": {"vb": "182k", "maxrate": "220k", "bufsize": "440k"},
}


def probe_duration(path):
    p = subprocess.run([FF, "-hide_banner", "-i", str(path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", p.stderr)
    if not m:
        raise RuntimeError(f"无法读取时长: {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def parse_info(name):
    """从文件名提取课程类型、序号与显示名。"""
    m = re.search(r"瑜伽第(\d+)讲(?:《(.+?)》)?", name)
    if m:
        num = int(m.group(1))
        topic = m.group(2) or ""
        return "lecture", num, f"瑜伽第{num}讲《{topic}》" if topic else f"瑜伽第{num}讲"
    m = re.search(r"瑜伽第(\d+)天晨练", name)
    if m:
        num = int(m.group(1))
        return "morning", num, f"瑜伽第{num}天晨练"
    return "other", 0, Path(name).stem


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg 失败: {' '.join(cmd[:6])}\n{p.stderr[-1200:]}")


def main():
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    POSTER_DIR.mkdir(parents=True, exist_ok=True)
    srcs = sorted(glob.glob(str(SRC_DIR / "*.mp4")))
    srcs = [s for s in srcs if not Path(s).name.startswith("_")]
    if not srcs:
        print("未找到源视频", flush=True)
        return 1

    items = []
    for src in srcs:
        src = Path(src)
        kind, num, base_title = parse_info(src.name)
        if kind == "other":
            continue
        total = probe_duration(src)
        prof = PROFILES[kind]
        n = max(1, math.ceil((total / 60.0) / MAX_SEG_MIN))
        seg_len = total / n
        labels = ["上", "中", "下"] if n == 3 else (["上", "下"] if n == 2 else [""])

        for i in range(n):
            start = i * seg_len
            dur = seg_len if i < n - 1 else (total - start)
            fid = f"yoga-{kind}-{num}-{i + 1}"
            out = VIDEO_DIR / (fid + ".mp4")
            poster = POSTER_DIR / (fid + ".jpg")
            title = f"{base_title}（{labels[i]}）" if labels[i] else base_title

            print(f"[{len(items)+1}/{sum(1 for s in srcs if parse_info(Path(s).name)[0] != 'other') + 5}] "
                  f"{src.name} -> {out.name} ({dur/60:.1f} min)", flush=True)
            run([
                FF, "-hide_banner", "-loglevel", "error",
                "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                "-vf", SCALE,
                "-c:v", "libx264", "-preset", "veryfast",
                "-b:v", prof["vb"], "-maxrate", prof["maxrate"], "-bufsize", prof["bufsize"],
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "48k", "-ac", "1",
                "-movflags", "+faststart", "-y", str(out),
            ])
            run([
                FF, "-hide_banner", "-loglevel", "error",
                "-ss", "3", "-i", str(out), "-frames:v", "1",
                "-vf", "scale=480:-2", "-q:v", "4", "-y", str(poster),
            ])
            size_mb = round(out.stat().st_size / 1024 / 1024, 1)
            items.append({
                "id": fid,
                "title": title,
                "kind": "经络养护课" if kind == "lecture" else "晨练",
                "part": i + 1,
                "parts": n,
                "startMin": round(start / 60),
                "durationMin": round(dur / 60),
                "file": f"assets/videos/yoga/{fid}.mp4",
                "poster": f"assets/images/yoga/{fid}.jpg",
                "sizeMB": size_mb,
            })
            print(f"    done: {size_mb} MB", flush=True)

    DATA_OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    js_out = ROOT / "assets/js/yoga-data.js"
    js_out.write_text("/* 自动生成：由 tools/build_yoga_videos.py 同步 */\nwindow.YOGA_DATA = " +
                      json.dumps(items, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    total_mb = sum(i["sizeMB"] for i in items)
    print(f"完成: {len(items)} 个视频, 共 {total_mb:.1f} MB, 最大单文件 {max(i['sizeMB'] for i in items)} MB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
