# Form Follows Motion — Swiss Typographic Study

- sample_id：`sample_000601`
- 成片：`../video.mp4`（1920×1080 / 30 fps / 15 s / H.264）
- 工程入口：`index.html`（单文件，Canvas 2D，无外部依赖、无网络请求）

## 内容说明

瑞士网格字体动效：三行大字错位揭示、红色圆盘扩张整屏反色、页脚跑马灯；15 秒单幕，1920×1080。

## 渲染契约

- `window.renderFrame(t)`：绘制 t 秒处的画面；纯函数式、确定性，无计时器、无运行时随机数（随机量用固定种子 PRNG）。
- `window.__ready === true`：字体与布局就绪标志。
- `window.META`：`{duration, fps, width, height}`。

## 复现命令

```bash
# 回到数据集根目录后执行
python3 tools/render.py video data/sample_000601/project/index.html 15 30 out.mp4 /tmp/work
python3 tools/render.py preview data/sample_000601/project/index.html 1,5,10 /tmp/preview
```

字体随工程提供：`fonts/*.woff2`（Noto 字体子集，SIL OFL 1.1，许可证见 `fonts/OFL.txt`），
由 `index.html` 内 `@font-face` 装载，**无需安装系统字体**。

## 授权

自主生产；无第三方素材；字体为 SIL OFL 1.1 开源字体，可商用与再分发；权属清晰，可用于 AI 模型训练。
