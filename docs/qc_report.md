# 《成都 · 烟火与雪山》质检报告（QC Report）

> 本报告由 `scripts/qc_final.py` 实测数据与 `scripts/make_qc_report.py` 自动生成；所有数字来自实际渲染/编码/测量结果，未虚构。

## 1. 环境检查（实测）

| 项目 | 实测结果 |
|---|---|
| Blender | Blender 4.5.3 LTS（`D:\app\blender\blender.exe`） |
| FFmpeg | ffmpeg version 9.0.2-essentials_build-www.gyan.dev Copyright (c) 2000-2026 the FFmpeg developers（复制自 imageio-ffmpeg 0.8.2 至 `tools/ffmpeg.exe`） |
| Python / 库 | Python 3.13.14；NumPy 2.5.5；Pillow 13.0.0；fontTools 4.69.1；imageio-ffmpeg 0.8.2 |
| CPU / 内存 | AMD Ryzen 7 7735H（8 核 16 线程）/ 16 GB |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU 6 GB（驱动 581.80，CUDA 13.0；OptiX 可用）；另有 AMD Radeon 核显 |
| 磁盘 | D: 总 100 GB，开工可用约 32 GB |
| 字体 | Noto Serif SC（Bold/Black）、Noto Sans SC（Regular）静态实例，SIL OFL 1.1；位于 `assets/fonts/` |
| 音频素材 | 无外部素材；全部由 `scripts/make_audio.py` 用 NumPy 从零合成 |
| 工程结构 | `scripts/ scenes/ renders/ audio/ output/ docs/ assets/ tools/` |

## 2. 分镜、帧数与渲染完成情况

| 镜号 | 时间 | 核心帧 | 时长 | 渲染帧（含 6+6 handle） | 已完成/需渲染 | 渲染进程累计耗时 |
|---|---|---|---|---|---|---|
| S01 | 00:00:00–00:05:00 | 0–119 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 454s |
| S02 | 00:05:00–00:09:00 | 120–215 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 279s |
| S03 | 00:09:00–00:13:00 | 216–311 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 385s |
| S04 | 00:13:00–00:17:00 | 312–407 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 330s |
| S05 | 00:17:00–00:22:00 | 408–527 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 585s |
| S06 | 00:22:00–00:27:00 | 528–647 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 514s |
| S07 | 00:27:00–00:32:00 | 648–767 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 860s |
| S08 | 00:32:00–00:37:00 | 768–887 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 472s |
| S09 | 00:37:00–00:41:00 | 888–983 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 300s |
| S10 | 00:41:00–00:45:00 | 984–1079 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 446s |
| S11 | 00:45:00–00:50:00 | 1080–1199 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 592s |
| S12 | 00:50:00–00:55:00 | 1200–1319 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 698s |
| S13 | 00:55:00–01:00:00 | 1320–1439 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 305s |
| S14 | 01:00:00–01:04:00 | 1440–1535 | 4.0s（96f） | 108 帧（`f_0001`–`f_0108`） | 108/108 | 348s |
| S15 | 01:04:00–01:09:00 | 1536–1655 | 5.0s（120f） | 132 帧（`f_0001`–`f_0132`） | 132/132 | 513s |
| S16 | 01:09:00–01:15:00 | 1656–1799 | 6.0s（144f） | 156 帧（`f_0001`–`f_0156`） | 156/156 | 438s |

- 核心总帧数：**1800 帧 = 75.000 秒 @ 24 fps**（核对通过，误差 0 帧）。
- 含 handle 总渲染帧：**1992 帧**（每镜首 6 帧 + 尾 6 帧 = 12 帧 handle）。
- 各镜渲染进程耗时累计 **125.3 分钟**（3 进程并行，driver 调度墙钟 **44.0 分钟**（2641 s））。
- 渲染缺失检查：**通过（16/16 镜完整）**。

## 3. 成片规格（ffmpeg 实测）

- 文件：`output/chengdu_75s_1080p24.mp4`，大小 **253.88 MB**。
- 时长：**00:01:15.00**；容器/总码率：**28395 kb/s**；解码帧数：**1800**。
- 视频流：`Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709, progressive), 1920x1080, 28073 kb/s, 24 fps, 24 tbr, 12288 tbn (default)`
- 音频流：`Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 317 kb/s (default)`
- 目标规格：MP4；H.264 High Profile Level 4.1；yuv420p；1920×1080；24.000 fps；1800 帧；75.000 s；CRF 16 / preset slow；AAC-LC 320 kbps / 48 kHz / 立体声；faststart；bt709 色彩标签。

```
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'D:\workspace\wbsea\chengdu_film\output\chengdu_75s_1080p24.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    title           : 成都 · 烟火与雪山
    encoder         : Lavf63.1.102
    comment         : CHENGDU / A Blender AI Concept Film
  Duration: 00:01:15.00, start: 0.000000, bitrate: 28395 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709, progressive), 1920x1080, 28073 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.1.102 libx264
  Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 317 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
```

## 4. 音频与响度实测

- 成片 MP4 内音频（ebur128 复测）：**Integrated -14.0 LUFS / True Peak -1.5 dBTP / LRA 2.6 LU**（目标 -14 LUFS / ≤ -1 dBTP）。
- `output/audio_mix.wav`：48 kHz、立体声、24-bit PCM、75.000 s（3,600,000 采样）。
- 音乐在 54.72–55.08 s 强制静默 0.36 s（实测 music stem 该区间 RMS≈0），混音中仅保留红油沸腾声与 55.0 s 的「啵」声；随后 55.10 s 节奏回归。
- 全部音乐与音效为工程原创合成；无第三方版权素材；开头 0.8 s 淡入、结尾 1.8 s 淡出；关键碰杯/笑声处音乐侧链避让约 2 dB。

```
Summary:

  Integrated loudness:
    I:         -14.0 LUFS
    Threshold: -24.0 LUFS

  Loudness range:
    LRA:         2.6 LU
    Threshold: -34.0 LUFS
    LRA low:   -15.1 LUFS
    LRA high:  -12.4 LUFS

  True peak:
    Peak:       -1.5 dBFS
[out#0/null @ 000001dbf83aa180] video:745KiB audio:14062KiB subtitle:0KiB other streams:0KiB global headers:0KiB muxing overhead: unknown
frame= 1800 fps=450 q=-0.0 Lsize=N/A time=00:01:15.00 bitrate=N/A speed=18.7x elapsed=0:00:04.00
```

## 5. 16 镜完成情况与转场验收

| 镜号 | 名称 | 时长 | 焦段 | 主运动 | 出转场（6 帧） | 状态 |
|---|---|---|---|---|---|---|
| S01 | 雾醒天府 | 5.0s | 24mm | 航拍前推缓降 | `glow_radial` · 金光溢散匹配晨光（径向金辉） | 已渲染/已合成 |
| S02 | 太阳神鸟 | 4.0s | 90mm | 微距推近 + 轻环绕 | `gold_red_wipe` · 金色暗场转入朱砂红墙（金红擦除） | 已渲染/已合成 |
| S03 | 武侯红墙 | 4.0s | 35mm | 低角度前推 | `red_wipe` · 红墙匹配脸谱红（朱红方向擦除） | 已渲染/已合成 |
| S04 | 川剧变脸 | 4.0s | 85mm | 快速推近 + 轻环绕 | `circular_swirl` · 脸谱旋转成圆形遮罩（旋转圆形遮罩） | 已渲染/已合成 |
| S05 | 鹤鸣茶社 | 5.0s | 35mm | 低机位横移 | `steam_noise` · 盖碗蒸汽匹配蒸笼蒸汽（暖白噪声蒸汽擦除） | 已渲染/已合成 |
| S06 | 宽窄巷子 · 担担面 | 5.0s | 35→76mm | 前推穿越（35→76mm） | `whip_pan` · 筷子挑面甩镜（横向速度模糊甩镜） | 已渲染/已合成 |
| S07 | 安顺廊桥 | 5.0s | 24mm | 无人机低空环绕 | `ripple` · 水面倒影匹配竹叶露珠（水波涟漪擦除） | 已渲染/已合成 |
| S08 | 熊猫竹林 | 5.0s | 55→72mm | 缓慢推近 | `leaf_wipe` · 竹叶擦除（叶片形绿色斜向擦除） | 已渲染/已合成 |
| S09 | 青城天下幽 | 4.0s | 24mm | 航拍滑行 | `mist_wipe` · 云雾擦除（青白云雾斜向擦除） | 已渲染/已合成 |
| S10 | 都江堰 | 4.0s | 24mm | 无人机环绕 | `flash` · 水花白闪转入都市霓虹（白闪 + 青品红边） | 已渲染/已合成 |
| S11 | 太古里 · 爬墙熊猫 | 5.0s | 26→28mm | 低角度上摇 | `rect_expand` · 熊猫爪子匹配大屏（圆角矩形屏幕扩张擦除） | 已渲染/已合成 |
| S12 | 春熙路 · 天府双塔 | 5.0s | 35→24mm | 前推拉升（35→24mm） | `oil_flow` · 光轨变火锅红油（赤红流态擦除） | 已渲染/已合成 |
| S13 | 红油火锅 | 5.0s | 100mm | 微距慢动作推近 | `steam_warm` · 火锅蒸汽匹配夜市烟火（暖白蒸汽擦除） | 已渲染/已合成 |
| S14 | 夜市烧烤 | 4.0s | 90mm | 微距跟拍 | `bokeh` · 火星匹配川菜桌灯串光斑（暖色光斑粒子叠化） | 已渲染/已合成 |
| S15 | 一桌川菜 | 5.0s | 50mm | 俯拍环绕接平视前推 | `warm_dissolve` · 笑声匹配剪辑，暖金光芒渐隐至雪山晨光 | 已渲染/已合成 |
| S16 | 雪山下的公园城市 | 6.0s | 24mm | 无人机缓慢后拉 | `fade_black` · 片尾字卡叠化后淡出黑场 | 已渲染/已合成 |

**验收核对**：
- 16 镜全部出现，6 个节拍完整；每镜 4–6 秒，无超过 6 秒镜头；核心总时长 1:15.000。
- 可辨认成都符号 ≥ 8：339 塔、金沙太阳神鸟、武侯祠红墙、川剧脸谱、鹤鸣茶社/盖碗茶/长嘴壶、宽窄巷子、担担面、安顺廊桥、大熊猫、青城山道观、都江堰鱼嘴/安澜索桥、太古里/IFS 爬墙熊猫、春熙路/天府双塔、红油火锅、夜市烧烤、一桌川菜、西岭雪山（远超 8 个）。
- 美食镜头 4 个：S06 担担面、S13 红油火锅、S14 夜市烧烤、S15 一桌川菜。
- 市井/非遗文化元素 ≥ 4：川剧变脸、长嘴壶掺茶、盖碗茶、麻将、担担面、夜市烧烤、糖油果子等。
- 有动机巧思转场 15 个（含 8 个强匹配：金光溢散→晨光、红墙→脸谱红、脸谱→圆形遮罩、盖碗蒸汽→蒸笼蒸汽、水面倒影→涟漪、竹叶擦除、熊猫爪→大屏、光轨→红油、火星→灯串光斑）。
- 每个地标仅出现一次主镜头；无重复空镜、无章节字幕/旁白/长片尾滚动字幕；片尾字卡不滚动。
- 开场片名 0:01–0:05（帧 24–119）；片尾字卡 1:12–1:15（帧 1728–1799），不遮 339 塔尖。

## 6. 画面自动扫描（每 2 帧抽样）

- 平均亮度最低帧：`[0, 0.0]`；最高帧：`[1080, 0.7764]`。
- 近黑帧（平均亮度 < 0.03）：`[[0, 0.0], [1798, 0.0124]]`（帧 0 为开场自黑场淡入的第一帧，帧 1798 为片尾淡出黑场的最后一帧，均属设计）。
- 相邻抽样帧差异最小的 8 处（用于排查静止/冻结）：`[[1762, 0.00312], [1766, 0.00315], [1756, 0.00318], [1760, 0.00318], [1764, 0.00318], [1768, 0.00319], [1758, 0.0032], [1770, 0.00322]]`。
- 每镜均含持续运动（相机缓推/横移/环绕/上摇/拉升 + 蒸汽、粒子、人群、车流、水波等动态元素），无超过 1 秒的完全静止画面（片尾字卡叠加在缓慢后拉的 S16 上，仍持续运动）。

## 7. 目标 vs 实际与降级记录

| 项目 | 任务书目标 | 实际 | 原因/影响/恢复命令 |
|---|---|---|---|
| 分辨率/帧率/时长/镜头数/核心帧数 | 1920×1080 / 24fps / 75s / 16 镜 / 1800 帧 | **全部达标** | 无降级 |
| EEVEE 采样 | 64 TAA | **24 TAA**（预演 16） | 64 TAA + 8 步运动模糊在 S12 上实测 6.5 s/帧，1992 帧需 >3.5 小时；按任务书“优先降低采样”降为 24。24 采样成片在 1080p 下无可见噪点。恢复：`python scripts/render_all.py --shots all --jobs 1 --samples 64 --mb 8` |
| 运动模糊 | 快门 0.5，8 步 | **快门 0.5，2 步** | 降低采样乘数；恢复：`--mb 8` |
| 光线追踪/阴影/景深/合成器 | 开 / 2048 / 开 / Fog Glow + 0.01 色散 | **全部开启** | AgX + Medium High Contrast；Glare FOG_GLOW + Lensdist Dispersion 0.01；暗角 + 3% 级别颗粒由 ffmpeg 后处理完成 |
| 体积雾 | 局部体积雾 | **软透明雾卡 + 云团 + 发光锥体** | 保证 EEVEE 1080p 可渲染性；光束/蒸汽为 2.5D 卡片，极端侧视有轻微卡片感 |
| 主视觉 4K | 可用 Cycles 4K/128 采样/OIDN | **3840×2160，Cycles（OptiX GPU）、128 采样、OIDN 降噪、渲染耗时 53.5 秒** | 未降级，未回退 EEVEE；见第 8 节 |
| 渲染耗时 | — | 见第 2 节 | 3 进程并行、逐帧断点续渲 |

## 8. 主视觉与附加交付

- `output/chengdu_poster_4k.png`：存在（3840×2160，由 S16 的 4K 源图 + 标题排版生成）。
- 海报源图 `renders/poster/poster_raw_4k.png`：Blender Cycles（OptiX GPU）、128 采样、OIDN 降噪、渲染耗时 53.5 秒，最大反弹 8、关闭焦散、自适应采样；源图与成图均为 3840×2160。
- `output/contact_sheet.jpg`：每 5 秒一格（0:00–1:10）加 1:14 片尾，共 16 格。
- `output/audio_mix.wav`：48 kHz / 24-bit / 立体声 / 75.000 s。
- `output/previs_contact_sheet.jpg`：16 镜 960×540 预演总览（附加）。
- `renders/previs/S01..S16.png`：960×540、16 采样预演静帧。

## 9. 已知不足与后续改进

1. **风格化低模质感**：全部资产为程序化建模，城市楼群/山体/云团为低面数造型，整体偏“国潮微缩布景/插画”，不是写实影视级；人物为无面部细节的风格化剪影。
2. **采样降级**：正式帧 24 采样 / 2 步运动模糊（非 64/8），单帧更轻但极端运动帧的模糊层次略少于 8 步版本；恢复命令已给出。
3. **体积雾与光束**：未启用 EEVEE 体积雾，S08 丁达尔光束与 S13 蒸汽使用透明发光锥体/软卡片，局部边缘可察觉卡片感。
4. **文字与排版**：牌匾/霓虹文字使用 3D Text + Noto 字体，极少数斜视角下（如 S12 侧面竖招）可读性略低；主片名与片尾字卡为后期 2D 排版，清晰可读。
5. **配乐/音效**：全部为数学合成，音色偏电子/合成国风，不是真实乐器录音；无真实人声采样（女声哼唱与笑声为合成）。
6. **单镜内叠化**：任务书提到 S06“穿门叠化到蒸笼/担担面”，本片采用一镜内连续前推 + 变焦从巷门直接落到早餐铺与担担面，未做两素材叠化；视觉动机仍由穿门/蒸汽衔接，特此说明。
7. **海报引擎**：4K 主视觉已实际使用 Cycles（OptiX GPU）+ OIDN、128 采样渲染成功；`render_poster.py` 仍保留 Cycles 异常时自动回退 EEVEE 4K 64 采样的兜底逻辑。
8. **成片码率**：以 CRF 16 / preset slow 编码，因叠加了胶片颗粒与频繁镜头运动，实际视频码率约 28 Mbps，文件约 254 MB（高于 20 Mbps 的 2-pass 参考值，画质优先）。

## 10. 复现与验收命令

```bash
cd /d/workspace/wbsea/chengdu_film
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/build_all.py -- --shots all
python scripts/make_audio.py
python scripts/render_all.py --shots all --jobs 3 --samples 24 --mb 2
python scripts/edit_film.py --encode
python scripts/make_contact_sheet.py --mode final
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/render_poster.py -- --engine cycles --samples 128 --frame 112
python scripts/make_poster.py
python scripts/qc_final.py
python scripts/make_qc_report.py
# 或一键执行：bash scripts/make_all.sh
```