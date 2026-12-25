# -*- coding: utf-8 -*-
"""生成完整资料目录索引（只含目录统计，不含敏感文件名）。"""
import os, json, collections

ROOT = r"D:/00手工站点"
OUT = os.path.join(ROOT, "手工与瑜伽站点", "assets", "data")
os.makedirs(OUT, exist_ok=True)

SENSITIVE = ("登录", "密码", "破解", "注册机", "序列号", "必看", "QQ", "相册")
IMGEXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff"}

DESC = {
    "钩编": "钩针衣物、披肩、玩偶与配饰，含教程图解与视频",
    "中国结": "基础结、盘长、盘扣、双钱结、五彩绳与自制作品",
    "十字绣": "花鸟、人物、生肖、挂钟、卡套等图纸与用线笔记",
    "串珠作品": "串珠小动物与立体摆件实拍",
    "丝带绣针法": "丝带绣基础针法图解与演示视频",
    "徐汇华泾杯参赛作品": "参赛作品成品图与素材",
    "在线课程建设（中国结手工编织《冰花结饰品》）": "课程方案、步骤说明与作品展示",
    "娱乐七巧板": "七巧板拼图动图与图样",
    "0德国人来访": "琵琶结编织交流活动方案与实物照片",
    "wilcom绣花制版软件": "电脑绣花制版软件与花样资料",
}

def human_size(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"

tree = []
for top in sorted(os.listdir(ROOT)):
    base = os.path.join(ROOT, top)
    if not os.path.isdir(base) or top.startswith(".") or top == "手工与瑜伽站点":
        continue
    total = 0
    count = 0
    imgs = 0
    videos = 0
    docs = 0
    exts = collections.Counter()
    subdirs = collections.Counter()
    for dp, dn, fn in os.walk(base):
        rel = os.path.relpath(dp, base)
        sub = "(根目录)" if rel == "." else rel.split(os.sep)[0]
        for f in fn:
            p = os.path.join(dp, f)
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            total += sz
            count += 1
            ext = os.path.splitext(f)[1].lower()
            exts[ext or "(无扩展名)"] += 1
            if ext in IMGEXT:
                imgs += 1
            elif ext in (".mp4", ".flv", ".wmv", ".m4s", ".mov", ".avi"):
                videos += 1
            elif ext in (".docx", ".doc", ".pdf", ".pptx", ".txt", ".xlsx"):
                docs += 1
            if not any(k in f for k in SENSITIVE):
                subdirs[sub] += 1
    tree.append({
        "folder": top,
        "title": top.replace("0德国人来访", "德国人来访交流"),
        "desc": DESC.get(top, ""),
        "size": human_size(total),
        "bytes": total,
        "files": count,
        "images": imgs,
        "videos": videos,
        "docs": docs,
        "topExts": [k.lstrip(".").upper() for k, _ in exts.most_common(4)],
        "subfolders": [{"name": k, "count": v} for k, v in subdirs.most_common(30)],
    })

summary = {
    "folders": len(tree),
    "files": sum(x["files"] for x in tree),
    "size": human_size(sum(x["bytes"] for x in tree)),
    "images": sum(x["images"] for x in tree),
    "videos": sum(x["videos"] for x in tree),
}
with open(os.path.join(OUT, "archive.json"), "w", encoding="utf-8") as f:
    json.dump({"summary": summary, "categories": tree}, f, ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
