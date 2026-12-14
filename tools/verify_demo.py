#!/usr/bin/env python3
"""Self-check for the Motion Graph code-to-video demo pack.

Checks, for every line of meta/metadata.jsonl:
  - required fields present and non-empty
  - video file exists, technical params match (1920x1080, 30fps, duration ±0.2s)
  - project entry exists and is a self-contained HTML (no external URLs / no network)
  - fonts ship with the project (@font-face -> fonts/*.woff2 present, no system-font names)
  - metadata paths are relative, '/' separated, and point inside the dataset root

Usage:  python3 tools/verify_demo.py
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ["sample_id", "video_path", "video_format", "resolution", "fps", "duration",
            "project_path", "project_format", "software", "render_type", "data_source"]


def main():
    errors, warnings = [], []
    meta_path = os.path.join(ROOT, "meta", "metadata.jsonl")
    if not os.path.isfile(meta_path):
        print("MISSING meta/metadata.jsonl"); return 1
    rows = [json.loads(l) for l in open(meta_path, encoding="utf-8") if l.strip()]

    ids = set()
    for r in rows:
        sid = r.get("sample_id", "?")
        for k in REQUIRED:
            if r.get(k) in (None, ""):
                errors.append(f"{sid}: 缺必填字段 {k}")
        if sid in ids:
            errors.append(f"{sid}: sample_id 重复")
        ids.add(sid)
        if sid != os.path.basename(r.get("project_path", "")):
            pass  # project_path 指向 sample 目录下的 project 子目录，不强制同名

        # paths
        for k in ("video_path", "project_path"):
            p = r.get(k, "")
            if os.path.isabs(p) or "\\" in p:
                errors.append(f"{sid}: {k} 必须是相对路径且用 / 分隔 -> {p}")
            if not os.path.exists(os.path.join(ROOT, p)):
                errors.append(f"{sid}: {k} 不存在 -> {p}")

        # video technical check
        vp = os.path.join(ROOT, r["video_path"])
        if os.path.isfile(vp):
            try:
                import cv2
                cap = cv2.VideoCapture(vp)
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                cap.release()
                if f"{w}x{h}" != r["resolution"]:
                    errors.append(f"{sid}: 实际分辨率 {w}x{h} != {r['resolution']}")
                if abs(fps - float(r["fps"])) > 0.01:
                    errors.append(f"{sid}: 实际 fps {fps} != {r['fps']}")
                if n == 0:
                    errors.append(f"{sid}: 视频帧数为 0")
                dur = n / fps if fps else 0
                if abs(dur - float(r["duration"])) > 0.2:
                    errors.append(f"{sid}: 实际时长 {dur:.2f}s != {r['duration']}s")
            except ImportError:
                warnings.append(f"{sid}: 未安装 opencv-python，跳过视频参数校验")

        # project check
        entry = r.get("project_entry")
        pp = os.path.join(ROOT, r["project_path"])
        if entry:
            ep = os.path.join(pp, entry)
            if not os.path.isfile(ep):
                errors.append(f"{sid}: project_entry 不存在 -> {ep}")
            else:
                html = open(ep, encoding="utf-8").read()
                if re.search(r"https?://", html):
                    errors.append(f"{sid}: 工程含外部 URL（应为完全离线自包含）")
                if "renderFrame" not in html:
                    warnings.append(f"{sid}: 工程未暴露 window.renderFrame(t) 渲染契约")
                # bundled-font checks (fonts must ship with the project, no system-font dependency)
                for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", html):
                    u = m.group(1)
                    if u.startswith("data:"):
                        continue
                    if not os.path.isfile(os.path.join(pp, u)):
                        errors.append(f"{sid}: CSS 引用资源不存在 -> {u}")
                if "@font-face" not in html:
                    errors.append(f"{sid}: 缺少 @font-face（字体须随工程提供）")
                if re.search(r"['\"][^'\"\n]*(Noto Sans CJK|Noto Serif CJK|Noto Sans Mono|DejaVu)[^'\"\n]*['\"]", html):
                    errors.append(f"{sid}: 工程仍引用系统字体名（应只用随包 @font-face 家族）")
                fdir = os.path.join(pp, "fonts")
                if not os.path.isdir(fdir) or not any(x.endswith(".woff2") for x in os.listdir(fdir)):
                    errors.append(f"{sid}: 缺少随工程提供的字体文件 fonts/*.woff2")
                else:
                    if not os.path.isfile(os.path.join(fdir, "OFL.txt")):
                        warnings.append(f"{sid}: fonts/ 缺 OFL.txt 许可文本")
                    try:
                        from fontTools.ttLib import TTFont
                        cm = set()
                        for x in os.listdir(fdir):
                            if x.endswith(".woff2"):
                                for tb in TTFont(os.path.join(fdir, x))["cmap"].tables:
                                    cm |= set(chr(c) for c in tb.cmap)
                        need = set(html) | set(chr(c) for c in range(32, 127))
                        miss = sorted(c for c in need if c not in cm and c not in "\n\r\t")
                        if miss:
                            errors.append(f"{sid}: 字体子集缺字符 -> {''.join(miss)[:40]}")
                    except ImportError:
                        warnings.append(f"{sid}: 未安装 fonttools，跳过字形覆盖校验")

    print(f"样本数: {len(rows)}")
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("RESULT:", "PASS" if not errors else "FAIL")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
