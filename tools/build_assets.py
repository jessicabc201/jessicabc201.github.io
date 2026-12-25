# -*- coding: utf-8 -*-
"""从工作目录精选代表作并压缩为 WebP，生成站点画廊数据。"""
import os, re, json, hashlib, shutil, collections
from PIL import Image, ImageOps, ImageStat

ROOT = r"D:/00手工站点"
OUT = os.path.join(ROOT, "手工与瑜伽站点")
IMGDIR = os.path.join(OUT, "assets", "images")
DATADIR = os.path.join(OUT, "assets", "data")
if os.path.isdir(IMGDIR):
    shutil.rmtree(IMGDIR)
os.makedirs(IMGDIR, exist_ok=True)
os.makedirs(DATADIR, exist_ok=True)

IMGEXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
BAD_NAME = re.compile(r"安装|破解|说明|截图|软件|登录|二维码|qr|logo|ico|banner|封面|必看|注册|pat|license|证书|图解0\d", re.I)

# 类别定义：目录 -> (slug, 分组配额函数)
QUOTAS = {
    "钩编": {"per_group": 3, "min_side": 420, "max_total": 32},
    "中国结": {"per_group": lambda g: 8 if "徒手盘长实物图教程" in g else (7 if "基础教程" in g else 5), "min_side": 420, "max_total": 48},
    "十字绣": {"per_group": 2, "min_side": 480, "max_total": 64, "skip_groups": {"十字绣设计软件pcstitch 7.0 汉化破解云龙绿化版", "PCStitch 7", "针法图", "花边"}},
    "串珠作品": {"per_group": 18, "min_side": 600, "max_total": 20},
    "丝带绣针法": {"per_group": 20, "min_side": 400, "max_total": 20},
    "徐汇华泾杯参赛作品": {"per_group": lambda g: 20 if g == "(根目录)" else 2, "min_side": 600, "max_total": 22},
    "在线课程建设（中国结手工编织《冰花结饰品》）": {"per_group": 6, "min_side": 400, "max_total": 24},
    "娱乐七巧板": {"per_group": 8, "min_side": 100, "max_total": 8, "animated": True},
    "0德国人来访": {"per_group": 5, "min_side": 300, "max_total": 5},
}

CATEGORIES = {
    "钩编": ("crochet", "钩针编织", "一针一线，把柔软织成日常的温度"),
    "中国结": ("knots", "中国结艺", "绳结流转，藏着东方吉祥的纹理"),
    "十字绣": ("crossstitch", "十字绣", "方格之间，慢慢绣出四季与花鸟"),
    "串珠作品": ("beads", "串珠作品", "一颗一颗，串起晶莹的小世界"),
    "丝带绣针法": ("ribbon", "丝带绣针法", "丝带起落，让花瓣有了立体的光泽"),
    "徐汇华泾杯参赛作品": ("contest", "参赛作品", "徐汇华泾杯 · 以手作赴一场约定"),
    "在线课程建设（中国结手工编织《冰花结饰品》）": ("course", "在线课程", "《冰花结饰品》课程建设与步骤图"),
    "娱乐七巧板": ("tangram", "趣味七巧板", "七块几何，拼出无穷想象"),
    "0德国人来访": ("exchange", "交流留影", "德国弗莱辛中学来访 · 琵琶结编织交流"),
}

def clean_title(group, fname, cat):
    name = os.path.splitext(fname)[0]
    name = re.sub(r"^\d{6,}[-_\s]*", "", name)
    name = re.sub(r"^\s*[（(]?\d+[)）]?\s*[-_.]?\s*", "", name)
    name = re.sub(r"[_]+", " ", name).strip()
    name = re.sub(r"\s+", " ", name)
    if len(name) > 28:
        name = name[:28] + "…"
    if group and group != "(根目录)":
        return group.replace("（", " · ").replace("）", "") if not name or name.isdigit() else name
    return name or cat

def score_image(info):
    w, h, sz, stat = info["w"], info["h"], info["sz"], info["stat"]
    s = min(w, h) * 1.0 + (w * h) ** 0.5 * 0.35 + min(sz / 1000, 400) * 0.4
    # 惩罚极宽或极高图（多为截图/表格）
    ratio = max(w, h) / max(min(w, h), 1)
    if ratio > 2.6:
        s *= 0.45
    if stat < 6:  # 色彩过于单一，可能是线稿/空白截图
        s *= 0.6
    return s

def gather(top, cfg):
    base = os.path.join(ROOT, top)
    groups = collections.defaultdict(list)
    for dp, dn, fn in os.walk(base):
        rel = os.path.relpath(dp, base)
        group = "(根目录)" if rel == "." else rel.split(os.sep)[0]
        if group in cfg.get("skip_groups", set()):
            continue
        # 十字绣对最庞大的两个杂项目录限量抽取
        if top == "十字绣" and group in ("qq临时图像", "新建文件夹"):
            pass
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext not in IMGEXT or BAD_NAME.search(f):
                continue
            p = os.path.join(dp, f)
            try:
                sz = os.path.getsize(p)
                if sz < 8000:
                    continue
                with Image.open(p) as im:
                    w, h = im.size
                    if min(w, h) < cfg["min_side"]:
                        continue
                    # 计算色彩丰富度（缩小采样）
                    small = im.convert("RGB")
                    small.thumbnail((48, 48))
                    st = sum(ImageStat.Stat(small).stddev) / 3
                    fmt = im.format
            except Exception:
                continue
            groups[group].append({"path": p, "fname": f, "group": group, "w": w, "h": h, "sz": sz, "stat": st, "fmt": fmt})

    chosen = []
    for group, items in sorted(groups.items()):
        items.sort(key=score_image, reverse=True)
        q = cfg["per_group"]
        quota = q(group) if callable(q) else q
        if top == "十字绣" and group in ("qq临时图像", "新建文件夹"):
            quota = 4
        if not items or quota <= 0:
            continue
        # 从得分前 3*quota 中均匀取样，避免连号重复
        pool = items[: max(quota * 3, quota)]
        if len(pool) <= quota:
            picked = pool
        else:
            idxs = [round(i * (len(pool) - 1) / (quota - 1)) for i in range(quota)] if quota > 1 else [0]
            picked = [pool[i] for i in sorted(set(idxs))]
        chosen.extend(picked)
    # 总量控制：按组轮转裁剪
    if len(chosen) > cfg["max_total"]:
        byg = collections.defaultdict(list)
        for it in chosen:
            byg[it["group"]].append(it)
        ordered = []
        maxlen = max(len(v) for v in byg.values())
        for i in range(maxlen):
            for g in sorted(byg):
                if i < len(byg[g]):
                    ordered.append(byg[g][i])
        chosen = ordered[: cfg["max_total"]]
    return chosen

def export_item(it, slug, idx):
    ext = os.path.splitext(it["fname"])[1].lower()
    aid = hashlib.md5(it["path"].encode("utf-8")).hexdigest()[:10]
    dest = os.path.join(IMGDIR, slug)
    os.makedirs(dest, exist_ok=True)
    animated = bool(cfg_global.get("animated")) and ext == ".gif"
    if animated:
        tf = f"{aid}.gif"
        shutil.copy2(it["path"], os.path.join(dest, tf))
        return {"thumb": f"assets/images/{slug}/{tf}", "full": f"assets/images/{slug}/{tf}", "animated": True}
    with Image.open(it["path"]) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, (250, 247, 241))
            im = im.convert("RGBA")
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        tf = f"{aid}_t.webp"
        ff = f"{aid}_f.webp"
        th = im.copy()
        th.thumbnail((480, 640), Image.Resampling.LANCZOS)
        th.save(os.path.join(dest, tf), "WEBP", quality=78, method=5)
        fu = im.copy()
        fu.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        fu.save(os.path.join(dest, ff), "WEBP", quality=82, method=5)
        return {"thumb": f"assets/images/{slug}/{tf}", "full": f"assets/images/{slug}/{ff}", "animated": False}

records = []
summary = []
for top, cfg in QUOTAS.items():
    cfg_global = cfg
    slug, cname, tagline = CATEGORIES[top]
    items = gather(top, cfg)
    for i, it in enumerate(items):
        try:
            files = export_item(it, slug, i)
        except Exception as e:
            print("SKIP", it["path"], e)
            continue
        records.append({
            "id": f"{slug}-{i:03d}",
            "category": slug,
            "categoryName": cname,
            "title": clean_title(it["group"], it["fname"], cname),
            "group": it["group"] if it["group"] != "(根目录)" else "",
            "source": os.path.relpath(it["path"], ROOT).replace("\\", "/"),
            "w": it["w"], "h": it["h"],
            **files,
        })
    summary.append((cname, len(items)))
    print(f"{cname}: {len(items)}")

with open(os.path.join(DATADIR, "gallery.json"), "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)

total_size = sum(os.path.getsize(os.path.join(dp, f)) for dp, dn, fn in os.walk(IMGDIR) for f in fn)
print("TOTAL ITEMS:", len(records), "IMAGES SIZE: %.2f MB" % (total_size / 1024 / 1024))

# 同步生成可直接被 file:// 打开的 JS 数据文件
jspath = os.path.join(OUT, "assets", "js", "data.js")
archive_path = os.path.join(DATADIR, "archive.json")
archive = json.load(open(archive_path, encoding="utf-8")) if os.path.exists(archive_path) else {"summary": {}, "categories": []}
with open(jspath, "w", encoding="utf-8") as f:
    f.write("/* 自动生成：由 tools/build_assets.py 与 tools/build_archive.py 同步 */\n")
    f.write("window.GALLERY_DATA = " + json.dumps(records, ensure_ascii=False, separators=(",", ":")) + ";\n")
    f.write("window.ARCHIVE_DATA = " + json.dumps(archive, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("SYNCED:", jspath)
