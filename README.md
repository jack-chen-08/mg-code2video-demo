# Motion Graph 视觉动效数据 · Code-to-Video Demo Pack

本数据集为「Motion Graph 视觉动效数据」任务中 **程序化动效 / Code to Video** 方向的 demo 样片：
每组 Pair 由一份**自包含的 HTML5 Canvas 源代码工程**与一段**由该工程逐帧确定性渲染得到的成片**组成。
成片与代码严格一一对应——改代码即可复现，无录屏、无素材拼接、无模板套用。

## 目录结构

```
mg-code2video-demo/
├── data/
│   ├── sample_000601/
│   │   ├── video.mp4          1920x1080 / 30fps / H.264
│   │   └── project/           源代码工程（原始工程文件）
│   │       ├── index.html     单文件工程，Canvas 2D 绘制逻辑全部内嵌
│   │       ├── fonts/         随工程提供的字体子集（*.woff2 + OFL.txt + README.txt）
│   │       └── README.md      该组工程说明与复现命令
│   ├── sample_000602/ …
│   ├── sample_000603/ …
│   ├── sample_000604/ …
│   └── sample_000605/ …
├── meta/
│   └── metadata.jsonl         UTF-8 JSONL，每行一组 Pair
├── tools/
│   ├── render.py              逐帧渲染脚本（Playwright 截帧 → FFmpeg 编码）
│   └── verify_demo.py         自检脚本（元数据 / 技术参数 / 工程可运行性）
├── preview/
│   └── five_samples.jpg       五组样片各一帧的拼图（快速预览）
├── MANIFEST.sha256            全部文件哈希清单
└── README.md
```

## 样本清单

| sample_id | 主题 | 时长 | 分辨率 | fps | 形式 |
|---|---|---|---|---|---|
| sample_000601 | Form Follows Motion — 瑞士网格字体动效 | 15 s | 1920x1080 | 30 | 单幕字体海报 |
| sample_000602 | Chroma Field 002 — 渐变背景场 | 25 s | 1920x1080 | 30 | 渐变光斑 + 环 + 粒子 |
| sample_000603 | Signal 03 — 数据界面线稿 | 35 s | 1920x1080 | 30 | 三幕数据可视化 |
| sample_000604 | Geometry — 三种形态变换 | 50 s | 1920x1080 | 30 | 圆→方→三角 变形海报 |
| sample_000605 | Spectrum — 编辑设计开场 | 70 s | 1920x1080 | 30 | 四幕编辑排版序列 |

时长分布覆盖 10–30 s（2 组）、30–60 s（2 组）、60–90 s（1 组）三个区间，且五组在版式语言、配色、
动效机制（遮罩揭示 / 极坐标形态插值 / 极径变形 / 波形与节点 / 色带转场）上互不重复。

## metadata.jsonl 字段

必填字段全部填写：`sample_id`、`video_path`、`video_format`、`resolution`、`fps`、`duration`、
`project_path`、`project_format`（html）、`software`、`render_type`（code_generated）、`data_source`（self_produced）。

条件必填字段按实际适用情况填写：
- `project_entry`、`render_config`：工程入口与逐帧渲染配置
- `software_version`：Playwright / Chromium / FFmpeg 版本
- `dependencies`：字体随工程提供（`project/fonts/*.woff2`，Noto 子集，SIL OFL 1.1），无第三方库与外部素材
- `pair_description`：一组 Pair 内「工程 ↔ 成片」的对应关系说明
- `assets_path`：指向该组随工程提供的字体目录（`data/<sample_id>/project/fonts`）
- `interaction_config`：不适用，省略

另新增 `license` 字段说明授权口径（未修改任何既有字段的含义与类型）。

## 复现方法

依赖：Python 3 + Playwright（`pip install playwright && playwright install chromium`）+ FFmpeg。
字体：**已随工程提供**（每组 `project/fonts/*.woff2`，Noto 字体子集，SIL OFL 1.1），由 `index.html`
内 `@font-face` 相对路径装载，无需安装任何系统字体、无网络请求。
自检脚本另需 `pip install opencv-python-headless fonttools brotli`（可选，缺则跳过对应校验并给 WARN）。

```bash
# 渲染任意一组（以 sample_000601 为例，约 15 秒成片）
python3 tools/render.py video data/sample_000601/project/index.html 15 30 /tmp/out.mp4 /tmp/work

# 预检单帧（不编码，快速看画面）
python3 tools/render.py preview data/sample_000601/project/index.html 1.0,5.0,9.0,14.0 /tmp/preview

# 全量自检
python3 tools/verify_demo.py
```

渲染契约：每个 `index.html` 暴露 `window.renderFrame(t)`（输入秒，输出该时刻的确定帧）并在就绪后
置 `window.__ready = true`。画面不含任何计时器（`setTimeout` / `requestAnimationFrame`）或运行时
随机数，随机元素使用固定种子 PRNG，因此逐帧可复现、跨机器一致。

## 复现实测

在**干净环境**（新建 venv，`pip install playwright==1.66.0`，`playwright install chromium`，
浏览器路径隔离、不设 `CHROME` 环境变量、未安装任何系统 Noto 字体）中实测：

- `tools/verify_demo.py` → `样本数: 5 / RESULT: PASS`（含字形覆盖校验，0 缺字）；
- 5 组各 3 个时间点 `tools/render.py preview` 重渲 → 与随包成片同帧比对 mean_abs 0.96–1.53/255、p99 ≤ 23；
- `sample_000601` 整段 15 s / 450 帧重渲 → 42 s 完成，与随包成片逐帧比对 mean_abs 0.05–0.51、p99 ≤ 6。

（干净环境的 Chromium 为 build 1259 / headless shell 160，随包成片为 build 1148；版本差异只表现为
文字边缘抗锯齿，>40/255 的像素占 0.25%–0.66%，不影响画面与时长/帧率/分辨率。）

## 授权与合规

- 数据为**自主生产**（self_produced），画面元素全部由本工程代码原生绘制，不含任何第三方图片、
  视频、音频、模型或插件素材，无外部网络请求。
- 字体为 Noto 系列开源字体（**SIL Open Font License 1.1**）的字符子集，随工程提供于
  `project/fonts/`（含 `OFL.txt` 全文），允许商用与再分发；不依赖系统字体。
- 数据权属清晰，可交付并授权用于 AI 模型训练。
- 说明：本包为 demo 样片（5 组），非 200 组全量交付；全量制作按同一流程与渲染契约扩展。

## 自检结果

`python3 tools/verify_demo.py` 应输出 `RESULT: PASS`——逐条校验必填字段完整性、路径相对性、
视频实际技术参数（分辨率 / fps / 帧数 / 时长）与元数据一致、工程入口存在且为完全离线自包含 HTML、
`@font-face` 引用的字体文件全部随工程存在且不引用系统字体名。
