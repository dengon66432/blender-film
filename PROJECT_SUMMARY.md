# 《成都 · 烟火与雪山》项目总结与工作纪要

> 75 秒 3D 概念短片 · 16 镜 / 1800 帧 / 1920×1080 / 24 fps · Blender 4.5.3 LTS（EEVEE Next）+ Python + FFmpeg 全流程程序化制作
>
> - 制作完成：2026-12-22（工程目录 `D:/workspace/wbsea/chengdu_film`）
> - 整理入库：2026-12-23（GitHub 仓库 `dengon66432/blender-film`）
> - 本文档为本次对话与全部产出的结构化总结：主要结论、关键步骤、代码/文件清单、问题修复、降级说明、复现方式与待办事项。

---

## 1. 主要结论

| 结论 | 说明 |
|---|---|
| 任务书要求项全部完成 | 16 镜全部实际渲染（非仅脚本/方案），1800 帧已合成并编码，配乐/混音、4K 海报、Contact Sheet、分镜/规范/授权/QC 文档、README 与一键脚本齐全 |
| 成片规格达标 | `output/chengdu_75s_1080p24.mp4`：**1:15.000**、**1800 帧**、1920×1080、24 fps、H.264 High@4.1 yuv420p bt709、AAC-LC 48 kHz 立体声、faststart；文件 254.24 MB |
| 响度达标 | 成片 MP4 内 ebur128 复测：**-14.0 LUFS / -1.5 dBTP / LRA 2.6 LU**（目标 -14 LUFS / ≤ -1 dBTP） |
| 渲染完整 | 16/16 镜共 **1992 帧**（1800 核心帧 + 每镜 12 帧 handle）；3 进程并行，driver 墙钟 **2524 秒（42.1 分钟）** |
| 有动机转场 | 15 个镜头边界全部为 6 帧（0.25 s）转场，不占核心时长；任务书点名的 8 个巧思转场（金光→晨光、红墙→脸谱红、脸谱→圆形遮罩、盖碗蒸汽→蒸笼蒸汽、水面倒影→露珠涟漪、熊猫爪→大屏、光轨→红油、火星→灯串光斑）全部实现 |
| 4K 海报达标 | Cycles（OptiX GPU）128 采样 + OIDN 实际渲染成功（58.9 秒），3840×2160；未回退 EEVEE |
| 素材 100% 合规 | 字体 Noto Serif/Sans SC（SIL OFL 1.1）；模型/材质/配乐/音效全部程序化原创；无外部模型、贴图、采样或版权音乐 |
| 降级透明 | 仅三项非静默降级：EEVEE 采样 64→24、运动模糊 8→2 步、体积雾改为雾卡/云团/发光锥体；分辨率、帧率、时长、镜头数、handle、转场、字卡、编码规格全部保持，均记录原因/影响/恢复命令 |
| 一键可复现 | `bash scripts/make_all.sh` 串联 build → previs → audio → render → edit/encode → contact sheet → poster → QC；全流程支持断点续跑 |

---

## 2. 交付物与实测规格

### 2.1 交付物清单

| 交付物 | 路径 | 实测 / 状态 |
|---|---|---|
| 主成片 | `output/chengdu_75s_1080p24.mp4` | 254.24 MB（266,587,022 B）；00:01:15.00；1800 帧；容器 28,435 kb/s，视频 28,113 kb/s |
| 4K 主视觉 | `output/chengdu_poster_4k.png` | 3840×2160，RGB，5.4 MB；Cycles 4K 源图 + 标题排版 |
| 成片 Contact Sheet | `output/contact_sheet.jpg` | 1920×1312，每 5 秒一格（0:00–1:10）+ 1:14 片尾，共 16 格 |
| 混音母带 | `output/audio_mix.wav` | 48 kHz / 24-bit PCM / 立体声 / 75.000 s（3,600,000 采样），21.6 MB |
| 预演总览（附加） | `output/previs_contact_sheet.jpg` | 1920×1312，16 镜 960×540 预演静帧 4×4 |
| 分镜文档 | `docs/storyboard.md` | 16 镜完整分镜（机位、运动曲线、转场、声音、帧数核对） |
| 镜头表 | `docs/shotlist.csv` | UTF-8-SIG，17 行（表头 + 16 镜），含场景帧/核心帧/handle 映射 |
| 风格规范 | `docs/styleguide.md` | 色彩脚本、材质参数、灯光、镜头、字体、声音、禁止项自查 |
| 素材授权 | `docs/asset_credits.md` | 字体 OFL、原创合成、程序化资产、软件版本、未使用素材声明 |
| 质检报告 | `docs/qc_report.md` | 环境、16 镜完成表、成片规格、响度、转场验收、亮度扫描、降级、复现命令 |
| 工程说明 | `README.md` | 版本、目录、16 镜节拍、handle 机制、断点续跑、降级、授权、实测摘要、交付核对 |
| 本文档 | `docs/project_summary.md` | 项目总结与工作纪要（仓库根目录另有 `PROJECT_SUMMARY.md` 副本） |
| 一键脚本 | `scripts/make_all.sh` | 8 阶段全流程 |

### 2.2 成片实测（ffmpeg / ebur128）

```
Duration: 00:01:15.00, start: 0.000000, bitrate: 28435 kb/s
Stream #0:0: Video: h264 (High), yuv420p(tv, bt709, progressive), 1920x1080, 28113 kb/s, 24 fps
Stream #0:1: Audio: aac (LC), 48000 Hz, stereo, fltp, 317 kb/s
解码帧数: 1800   文件大小: 254.24 MB
ebur128: Integrated -14.0 LUFS / True Peak -1.5 dBFS / LRA 2.6 LU
```

- 编码参数：`libx264 -preset slow -crf 16 -profile:v high -level:v 4.1 -g 48 -keyint_min 24 -bf 2`；`-vf vignette=angle=PI/5.2:mode=forward,noise=alls=5:allf=t+u,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv`；`-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`；`-c:a aac -b:a 320k -ar 48000 -ac 2`；`-t 75.000 -frames:v 1800 -movflags +faststart`。
- 画面自动扫描（每 2 帧抽样）：近黑帧仅帧 0（开场自黑场淡入首帧）与帧 1798（片尾淡出末帧）；最低相邻帧差 0.003 出现在 S16 缓慢后拉段，无冻结/空帧。
- 抽帧目检：片名（0:01–0:05，不遮 339 塔尖）、S05 茶馆、S11→S12 转场、S12→S13 入火锅、片尾字卡（1:12–1:15，不滚动）均正常。

---

## 3. 16 镜分镜、转场与声音总表

| 镜号 | 名称 | 时间 | 帧数 | 焦段 | 主运动 | 出转场（6 帧） | 渲染耗时* |
|---|---|---|---|---|---|---|---|
| S01 | 雾醒天府 | 0:00–0:05 | 120 | 24mm | 航拍前推缓降 | `glow_radial` 金光溢散匹配晨光 | 333 s |
| S02 | 太阳神鸟 | 0:05–0:09 | 96 | 90mm | 微距推近 + 轻环绕 | `gold_red_wipe` 金红擦除 | 301 s |
| S03 | 武侯红墙 | 0:09–0:13 | 96 | 35mm | 低角度前推 | `red_wipe` 红墙匹配脸谱红 | 393 s |
| S04 | 川剧变脸 | 0:13–0:17 | 96 | 85mm | 快速推近 + 轻环绕 | `circular_swirl` 脸谱旋转成圆形遮罩 | 352 s |
| S05 | 鹤鸣茶社 | 0:17–0:22 | 120 | 35mm | 低机位横移 | `steam_noise` 盖碗蒸汽匹配蒸笼蒸汽 | 571 s |
| S06 | 宽窄巷子 · 担担面 | 0:22–0:27 | 120 | 35→76mm | 前推穿越（一镜内连续前推变焦） | `whip_pan` 筷子挑面甩镜 | 517 s |
| S07 | 安顺廊桥 | 0:27–0:32 | 120 | 24mm | 无人机低空环绕 | `ripple` 水面倒影匹配竹叶露珠 | 762 s（跳过 3 帧） |
| S08 | 熊猫竹林 | 0:32–0:37 | 120 | 55→72mm | 缓慢推近 | `leaf_wipe` 竹叶擦除 | 443 s |
| S09 | 青城天下幽 | 0:37–0:41 | 96 | 24mm | 航拍滑行 | `mist_wipe` 云雾擦除 | 272 s |
| S10 | 都江堰 | 0:41–0:45 | 96 | 24mm | 无人机环绕 | `flash` 水花白闪转都市霓虹 | 381 s |
| S11 | 太古里 · 爬墙熊猫 | 0:45–0:50 | 120 | 26→28mm | 低角度上摇 | `rect_expand` 熊猫爪子匹配大屏 | 564 s |
| S12 | 春熙路 · 天府双塔 | 0:50–0:55 | 120 | 35→24mm | 前推拉升 | `oil_flow` 光轨变火锅红油 | 621 s（跳过 3 帧） |
| S13 | 红油火锅 | 0:55–1:00 | 120 | 100mm | 微距慢动作推近 | `steam_warm` 火锅蒸汽匹配夜市烟火 | 326 s |
| S14 | 夜市烧烤 | 1:00–1:04 | 96 | 90mm | 微距跟拍 | `bokeh` 火星匹配灯串光斑 | 376 s |
| S15 | 一桌川菜 | 1:04–1:09 | 120 | 50mm | 俯拍环绕接平视前推 | `warm_dissolve` 暖金光芒叠化 | 561 s（跳过 3 帧） |
| S16 | 雪山下的公园城市 | 1:09–1:15 | 144 | 24mm | 无人机缓慢后拉 | `fade_black` 片尾字卡淡出黑场 | 416 s |

\* 渲染耗时为各镜进程日志耗时；S07/S12/S15 各有 3 帧在正式批量前以相同 24 采样/2 步参数单独渲染验证并保留（`skipped=3`）。合计进程耗时 119.8 分钟，3 进程并行墙钟 42.1 分钟（2524 s）。

**节拍结构**：序章 0:00–0:09（S01–S02）→ 古韵与市井 0:09–0:32（S03–S07）→ 生态与山水 0:32–0:45（S08–S10）→ 摩登都市 0:45–0:55（S11–S12）→ 烟火 0:55–1:09（S13–S15）→ 尾声 1:09–1:15（S16）。帧数核对：`120+96+96+96+120+120+120+120+96+96+120+120+120+96+120+144 = 1800`。

**片名字卡**：开场 0:01–0:05（全局帧 24–119），主字「成都」206 px Noto Serif SC Black、副字「CHENGDU」36 px 宽字距、金色细线、柔和投影 + 底部渐暗，居中偏下不遮 339 塔尖；片尾 1:12–1:15（全局帧 1728–1799，本地帧 72–143），主文案「成都 · 雪山下的公园城市 烟火里的幸福成都」52 px Noto Serif SC Bold，小字「CHENGDU / A Blender AI Concept Film」26 px，132–143 帧淡出黑场，不滚动。

**声音**：原创国风电子融合配乐 + 全合成环境/动作音效；4 音主题动机 D4–E4–G4–A4（MIDI 62-64-67-69）在各幕以不同乐器变奏；0:54.72–0:55.08 强制音乐静默 0.36 s（music stem RMS≈0），只留红油沸腾声与 55.0 s「啵」声，55.10 s 节奏回归；全片无旁白、无歌词，尾声含合成无词女声哼唱。

---

## 4. 关键步骤（制作流程回顾）

| 阶段 | 主要工作 | 产出 |
|---|---|---|
| 0. 环境勘察 | 确认无系统级 blender/ffmpeg；定位 `D:\app\blender\blender.exe`（4.5.3 LTS）与 imageio-ffmpeg 自带 ffmpeg 9.0.2 并复制为 `tools/ffmpeg.exe`；实测 EEVEE Next 引擎标识、AgX Look、合成器节点、OptiX 可用 | 版本表（README 第 2 节） |
| 1. 时间线与规范 | 编写唯一数据源 `timeline.py`（16 镜起止帧、焦段、运动、转场、色彩、BPM、音乐/音效提示，断言总帧 1800）；`make_storyboard.py` 生成 `docs/storyboard.md` 与 `docs/shotlist.csv`；撰写 `docs/styleguide.md` | 分镜/镜头表/规范 |
| 2. 核心库与资产库 | `cd_lib.py`：材质缓存、`soft_alpha_mat`（雾卡/蒸汽/光晕）、`water_mat`、灯光、相机路径（自动加 handle 关键帧）、`setup_render`、几何节点散布；`cd_assets.py`：旋转体、中式屋顶、灯笼、竹、树、城市楼群、339 塔、天府双塔、熊猫（成年/幼崽）、盖碗、长嘴壶、蒸笼、担面、川菜盘、风格化人物、车、咖啡外摆、青砖材质；`scenes_common.py`：山体、云团、雪线材质、山坡树、太阳神鸟纹样 | 三个核心模块 |
| 3. 16 镜搭建与迭代 | `scenes_a.py`（S01–S08）、`scenes_b.py`（S09–S16）逐镜程序化建模、布光、材质、动画、相机；每镜经「渲染关键帧 → 目检 → 修改脚本 → 重建 .blend → 重新预演」多轮迭代（见第 5 节修复记录） | `scenes/S01..S16.blend`（全部用最终代码重建） |
| 4. 预演 | `render_previs.py`：960×540、16 采样、运动模糊 2 步，逐镜出预演静帧（0.6–1.8 s/帧）；`make_contact_sheet.py --mode previs` 生成 16 镜预演总览 | `renders/previs/*.png`、`output/previs_contact_sheet.jpg` |
| 5. 正式渲染 | 基准测试 16/24/32 采样 × 0/2/8 步后定 24 采样/2 步；`render_shot.py` 单镜逐帧渲染 + 断点续渲；`render_all.py` 3 进程调度、重镜优先（S07,S12,S11,S05,S15,…），写 `renders/logs/*.log`；driver 墙钟 2524 s | `renders/S01..S16/f_XXXX.png`（1992 帧） |
| 6. 配乐/音效/混音 | `make_audio.py`：NumPy 从零合成 30 余种音色（古筝/琵琶/二胡/竹笛/箫/川剧锣鼓采样替代合成 + 合成器铺底、电子鼓、lo-fi 电钢、贝斯、弦乐、女声哼唱、碰杯/沸腾/油爆/炭火/人群/风/水/蒸汽/鸟鸣等）；主题动机变奏；54.72–55.08 s 音乐强制静默；侧链避让；ffmpeg loudnorm 两遍（目标 I=-14、TP=-1.5）+ ebur128 复测 | `audio/premix.wav`、`audio/stems/{music,sfx}.wav`、`output/audio_mix.wav`、`audio/loudness_report.txt` |
| 7. 后期合成与编码 | `edit_film.py`：核心帧映射（本地 k → 场景帧 k+7 → `f_{k+7:04d}.png`）；15 种 6 帧转场覆盖边界前 3 帧/后 2 帧（占用 handle，不占核心 1800 帧）；片名/片尾字卡/淡入淡出；1800 帧合成 200.2 s；ffmpeg 编码约 110 s | `renders/final_frames/frame_0000..1799.png`、`output/chengdu_75s_1080p24.mp4` |
| 8. 4K 海报 | `render_poster.py`：打开 S16，3840×2160，帧 119（112+7），Cycles OptiX GPU、128 采样、OIDN、最大反弹 8、关焦散、自适应 0.03，58.9 s，失败回退 EEVEE 4K 64 采样；`make_poster.py` 排版（底部 + 左下渐变、金色细线、标题/副标/小字、投影） | `renders/poster/poster_raw_4k.png`、`output/chengdu_poster_4k.png` |
| 9. 质检与文档 | `qc_final.py`（帧完整性、成片探测、解码帧数、ebur128、每 2 帧亮度/帧差扫描 → `renders/qc_metrics.json`）；`make_qc_report.py` 生成 `docs/qc_report.md`；`make_contact_sheet.py --mode final`；`docs/asset_credits.md`；`README.md`；`scripts/make_all.sh` | QC 报告、Contact Sheet、授权清单、README、一键脚本 |

---

## 5. 问题与修复记录（节选）

| 问题 | 原因 | 修复 |
|---|---|---|
| 无系统 blender/ffmpeg | PATH 中不存在 | 使用 `D:\app\blender\blender.exe`；复制 imageio-ffmpeg 的 ffmpeg 9.0.2 到 `tools/ffmpeg.exe`，脚本统一调用 |
| Noto CJK 可变字体在 Blender 中默认 ExtraLight/Thin | 可变字体默认实例字重过细 | fontTools `instantiateVariableFont` 生成静态字重：NotoSerifSC-Bold/Black、NotoSansSC-Regular |
| `sun_bird_motif` 传 2D 点报 `sequences of dimension 0 should contain 3 items` | `tube()` 需要 3D 点 | 在 `scenes_common.py` 中自动补 `z=0.06` |
| `cyl()/sphere()` 不支持 `scale=` | 几何函数签名限制 | 创建后设置 `.scale` |
| 雾卡/云团矩形硬边 | 透明卡片边缘未衰减 | `soft_alpha_mat()` 增加 Generated 渐变 + Noise + X/Y 双向正弦边缘淡出（power 0.9）；云团 ico subdiv 2→3 |
| S12 LED 大屏过大遮挡、字/盖碗不可读 | 屏幕位置与尺寸不当 | 下移屏幕至 z=5.9、尺寸 6.0×5.6、字 1.15、盖碗 scale 1.45；加跨街门楼「春熙路」实现揭示；降双塔基座、调相机拉升 |
| S13 红油过亮发粉 | 底色、SSS、自发光、灯光过强 | 底色 `#560902`、降 SSS/coat/emission、减气泡、降灯光、桌面放大到 500、降蒸汽透明度 |
| S14 肉串像方盒且偏粉 | 肉块为立方体、颜色偏浅 | 改球体（scale 1.05/0.82/0.62），肉色 `#521A0E`/`#6E2412`，烟卡降透明，bokeh 增至 58 |
| S15 碰杯手臂过粗发亮且贴镜头 | 半径/颜色/起点不当 | 半径 0.095→0.068、深色袖、起点外移、碰杯后收回；酱色加深；exposure 0.3→0.25 |
| S16 雪线 per-face 材质呈块状方格 | 逐面材质分块 | 新增 `snow_mountain_mat()`（Generated Z + Noise 色带），提高峰体细分（levels 16 / segments 44），加前景云团 |
| S09 前景松枝横穿、瀑布过亮过宽、山太尖 | 构图与参数 | 删松枝、降瀑布发光/宽度、增云团细分、`jag≥0.3`、山坡加树、相机后移 |
| S10 水面泛白、山体光滑 | foam 混合过高、jag 过小 | foam 0.16、岷江 deep `#0B7A84`、scale 0.14、山丘 `jag=0.3` + 山坡树 |
| S07 窗格过曝、远景楼过高、游船入画位置 | 发光与高度 | 降窗光/灯笼强度、降远景楼高、游船起点外移、调相机高度 |
| S03 灯笼发白、门洞空 | 发光过强、门后无内容 | 降 emission/点光，加门柱、月洞门、庭院发光 `beyond_glow` 与竹丛，匾额「武侯祠」移到门楣上方 |
| S11 熊猫被裁切、机位过低、树像绿球、人群拥挤 | 相机与资产造型 | 相机后撤上摇、重写 `leafy_tree`、减人群避让、加星空/远景楼/城市辉光/街灯、加大「太古里」字 |
| S04 眼睛卡通、领口穿插、红脸黑唇 | 脸谱细节 | 加眼睑、调 collar scale、唇色 `#6e1010`、加金色光环/暗红幕布/余烬 |
| `edit_film.py --frames a-b` 漏末帧 | 半开区间 | 改为 `build_frames(a, b+1)` |
| `render_poster.py` Cycles 设备选择 | OPTIX/CUDA 混用 | 存在 OPTIX 只用 OPTIX，否则切 CUDA 只用 CUDA |
| AAC 编码后真峰值超 -1 dBTP | loudnorm 目标 TP=-1 未留余量 | 目标改为 TP=-1.5，实测成片 -1.5 dBFS / -14.0 LUFS |
| 成片流标记 trc/colorspace 显示 unknown | 滤镜链 `format=yuv420p` 重置帧属性 | `-vf` 末尾加 `setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv` 并配 `-x264-params colorprim/transfer/colormatrix=bt709` |
| `qc_final.py` 正则报 `IndexError` | 转义写错（`/s`）且 stream 模式无捕获组 | 改为 `\s` 并为 stream 模式加括号 |
| QC 报告每镜耗时取到旧测试日志 | 日志中多条 DONE 取第一条 | 改为取最后一条 DONE；补充 driver 墙钟与 poster 日志解析 |
| 海报标题压在亮楼窗上可读性弱 | 底部渐变偏浅 | 底部渐变加强（222 × t^1.35）+ 左下渐变（105） |

---

## 6. 技术方案要点

| 主题 | 方案 |
|---|---|
| 渲染引擎 | Blender 4.5.3 LTS，`BLENDER_EEVEE_NEXT`；1920×1080、24 fps、PNG RGBA 8-bit 序列；TAA 24（目标 64）；运动模糊快门 0.5、2 步（目标 8 步）；`use_raytracing=True`；阴影池 2048；景深；AgX + `AgX - Medium High Contrast`；合成器 Glare(FOG_GLOW) + Lensdist(Dispersion 0.01)；暗角与颗粒由 ffmpeg 后处理 |
| 帧映射 | 每镜场景 `frame_start=1`、`frame_end=N+12`；核心本地帧 k∈[0,N-1] → 场景帧 k+7 → 文件 `f_{k+7:04d}.png`；头 handle 场景帧 1–6，尾 handle 场景帧 N+7–N+12 |
| 相机运动 | `camera_path()` 在 n 帧基础上自动加 -6 与 n+5 的 handle 关键帧；Bezier/AUTO_CLAMPED 缓入缓出；每镜一个主运动，起落幅留约 0.4 s 稳定；S06 连续前推变焦（35→76mm）、S12 前推拉升（35→24mm）为一镜内连续运动 |
| 材质 | Principled BSDF 程序化：金箔 metallic 1.0 / roughness 0.25–0.4；青瓦 0.7；湿石板 0.25；玻璃 0.05；红油 roughness 0.1 + SSS + coat；水面 Noise + Bump + 颜色 ramp；青砖 ShaderNodeTexBrick；雪线 Generated Z + Noise ramp；雾/蒸汽/光晕用软透明卡片；竹叶/光束用透明发光锥体 |
| 人物与禁忌 | 风格化胶囊/剪影人物，无写实人脸大特写、无复杂手指特写；无旁白、无歌词、无政治低俗内容、无水印、无随机英文乱码；全片多色调（晨雾青金 → 朱红 → 川剧红蓝金 → 茶绿暖木 → 蓝调夜景 → 竹青 → 山青 → 霓虹品红青 → 火锅赤红 → 炭火金 → 暖金 → 雪山晨光） |
| 字体 | Noto Serif SC Bold/Black、Noto Sans SC Regular（OFL 1.1）；3D 牌匾/招牌用 Blender Text 对象，片名/片尾/海报/Contact Sheet 用 Pillow 排版 |
| 配乐音效 | NumPy 数学合成（约 1030 行 `make_audio.py`）；48 kHz 立体声 24-bit；主题动机 D4–E4–G4–A4 变奏；0.8 s 淡入、1.8 s 淡出；关键碰杯/笑声处音乐侧链避让约 2 dB；loudnorm 两遍归一化 |
| 后期合成 | `edit_film.py` 用 NumPy/Pillow 逐帧处理 1800 帧：15 个转场（glow_radial、gold_red_wipe、red_wipe、circular_swirl、steam_noise、whip_pan、ripple、leaf_wipe、mist_wipe、flash、rect_expand、oil_flow、steam_warm、bokeh、warm_dissolve），转场权重 p=(t-(b-3)+0.5)/6，覆盖边界前 3 帧与后 2 帧；S01 local<8 淡入；S16 local 132–143 淡出黑场 |
| 断点续渲 | `render_shot.py` 逐帧检查 `renders/<sid>/f_XXXX.png` 存在且 >30 KB 即跳过；`render_all.py` 多进程调度并写 `driver.log`、`<sid>.log`、`<sid>_stdout.log`；`edit_film.py` 跳过已存在且 >20 KB 的成片帧，`--force` 重做 |
| 4K 海报 | `render_poster.py`（Cycles OptiX、128 采样、OIDN、max_bounces 8、关焦散、自适应）→ `renders/poster/poster_raw_4k.png` → `make_poster.py` 排版输出 |

---

## 7. 代码与文件清单

### 7.1 `scripts/`（19 个 Python + 1 个 Shell，共 6764 行）

| 文件 | 行数 | 职责 |
|---|---|---|
| `timeline.py` | 134 | 16 镜唯一时间线数据源（FPS/WIDTH/HEIGHT/TOTAL_FRAMES=1800/DURATION=75.0/HANDLE=6；SHOTS 起止、焦段、运动、转场、色彩、BPM、音乐/音效、key；`shot_by_id/prev_shot/next_shot/tc/tc_short`；断言总帧 1800） |
| `make_storyboard.py` | 148 | 生成 `docs/storyboard.md` 与 `docs/shotlist.csv`（含机位、运动曲线、帧映射） |
| `cd_lib.py` | 901 | Blender 核心库：`reset_scene`、颜色、`mat/emission_mat/soft_alpha_mat/water_mat`、几何 `cube/plane/sphere/ico/cyl/cone/torus/tube/mesh_obj`、`text3d`、灯光、渐变世界、雾卡/云团、`add_camera`、`camera_path`、`iter_fcurves`、关键帧工具、`setup_render`、`save_blend`、`make_scatter_plane`（几何节点散布）、`set_visibility_keys` |
| `cd_assets.py` | 784 | 高阶程序化资产：`lathe/bowl_mesh/chinese_roof/pyramid_roof/lantern/leaf_cluster/bamboo_stalk/bamboo_instance/persimmon_tree/pine_branch/simple_tree/window_grid/city_building/tv_tower_339/twin_towers/panda_adult/panda_cub/gaiwan/long_spout_kettle/chopsticks/steamer/noodle_bowl/dish_plate/stylized_person/car/cafe_table/brick_mat` |
| `scenes_common.py` | 180 | 山体 `mountain_peak`、`cloud_bank`、`soft_cloud_mat`、`sun_bird_motif`、`finalize_scene`、`trees_on_peak`、`snow_mountain_mat` |
| `scenes_a.py` | 1197 | `build_S01`–`build_S08`：晨雾城市+339 塔、太阳神鸟金箔、武侯祠红墙、川剧变脸、鹤鸣茶社、宽窄巷子+担担面、安顺廊桥夜景、熊猫竹林 |
| `scenes_b.py` | 1329 | `build_S09`–`build_S16`：青城山、都江堰鱼嘴/安澜索桥、太古里+爬墙熊猫、春熙路+天府双塔、红油火锅、夜市烧烤、一桌川菜、西岭雪山+片尾 |
| `build_all.py` | 64 | 批量构建/保存 `.blend`，支持 `--shots S01,S02|all`、`--preview --frames --samples --no-save --save-dir` |
| `render_previs.py` | 24 | 960×540 / 16 采样预演静帧到 `renders/previs/`，写 `previs_times.json` |
| `render_shot.py` | 43 | Blender 内单镜渲染：1080p、PNG RGBA、TAA、运动模糊步数、逐帧日志、断点跳过 |
| `render_all.py` | 38 | 系统 Python 多进程调度（默认 `--jobs 3 --samples 24 --mb 2`，重镜优先顺序），写日志与 `ALL_DONE` |
| `make_audio.py` | 1030 | 原创配乐 + 音效 + 混音 + loudnorm 两遍 + ebur128 报告 |
| `edit_film.py` | 471 | 1800 帧合成（15 种 6 帧转场、片名、片尾字卡、淡入淡出）+ ffmpeg 编码（H.264 CRF16 slow / AAC 320k / faststart / bt709） |
| `make_contact_sheet.py` | 67 | `--mode previs` 或 `final` 生成 Contact Sheet |
| `render_poster.py` | 45 | 4K 海报源图：Cycles 128 采样/OIDN（失败回退 EEVEE 4K 64 采样） |
| `make_poster.py` | 52 | 4K 海报排版（渐变、金线、标题、副标、小字、投影） |
| `qc_final.py` | 78 | 自动质检：渲染完整性、成片探测、解码帧数、ebur128、亮度/帧差扫描 → `renders/qc_metrics.json` |
| `make_qc_report.py` | 154 | 读取 `qc_metrics.json`、各镜日志、driver 日志、poster 日志生成 `docs/qc_report.md` |
| `make_all.sh` | 25 | 8 阶段一键复现（build → previs → audio → render → edit/encode → contact sheet → poster → QC），支持 `BLENDER/JOBS/SAMPLES/MB/POSTER_ENGINE/POSTER_SAMPLES` |

### 7.2 其他目录

| 目录 | 内容 | 是否入 Git 仓库 |
|---|---|---|
| `docs/` | storyboard.md、shotlist.csv、styleguide.md、asset_credits.md、qc_report.md、project_summary.md | 是 |
| `assets/fonts/` | NotoSerifSC-Bold/Black.ttf、NotoSansSC-Regular.ttf（约 40 MB）与 `OFL-NotoSansCJK.txt`、`OFL-NotoSerifCJK.txt` | 仅 OFL 文本入库；TTF 可由 Noto CJK 可变字体 + fontTools 重新实例化，或从 Google Fonts 获取 |
| `scenes/` | S01.blend … S16.blend（172 MB，全部由最终代码重建） | 否（可由 `build_all.py` 重建） |
| `renders/` | S01..S16（1992 帧 PNG，8.8 GB）、previs/、final_frames/（1800 帧）、poster/、logs/、qc_metrics.json | 否（可由渲染命令重建） |
| `audio/` | premix.wav、stems/music.wav、stems/sfx.wav、loudness_report.txt（42 MB） | 否（可由 `make_audio.py` 重建） |
| `output/` | chengdu_75s_1080p24.mp4、chengdu_poster_4k.png、contact_sheet.jpg、audio_mix.wav、previs_contact_sheet.jpg（282 MB） | 否（大文件，可由流程重建） |
| `tools/` | ffmpeg.exe（101 MB，imageio-ffmpeg 9.0.2 随附） | 否（说明见 README） |
| `README.md`、`PROJECT_SUMMARY.md`、`.gitignore` | 工程说明、本文档、忽略规则 | 是 |

---

## 8. 降级记录与已知限制

| 项目 | 任务书目标 | 实际 | 原因 / 影响 / 恢复 |
|---|---|---|---|
| 分辨率/帧率/时长/镜头数/核心帧 | 1920×1080 / 24 fps / 75 s / 16 镜 / 1800 帧 | 全部达标 | 无降级 |
| EEVEE 采样 | 64 TAA | 24 TAA（预演 16） | 64 采样 + 8 步在 S12 实测 6.5 s/帧，1992 帧需 >3.5 小时；按任务书优先降采样。恢复：`python scripts/render_all.py --shots all --jobs 1 --samples 64 --mb 8` |
| 运动模糊 | 快门 0.5，8 步 | 快门 0.5，2 步 | 降低采样乘数；恢复：`--mb 8` |
| 体积雾 | 局部体积雾 | 软透明雾卡 + 云团 + 发光锥体 | 保证 EEVEE 1080p 可渲染性；光束/蒸汽为 2.5D 卡片，极端侧视有轻微卡片感 |
| 暗角/颗粒 | 轻微暗角、3% 颗粒 | ffmpeg `vignette` + `noise=alls=5` | 与合成器 Fog Glow 配合，避免重复辉光 |
| S06 穿门叠化 | 穿门叠化到蒸笼/担担面 | 一镜内连续前推 + 变焦（35→76mm） | 保持“一镜内连续运动”的要求，未做两素材叠化 |
| 成片码率 | CRF16 或 2-pass 20 Mbps | CRF16 slow，实际约 28 Mbps / 254 MB | 颗粒与运动使码率偏高，属画质优先 |
| 配乐音色 | 古筝/琵琶/二胡/竹笛/箫/川剧锣鼓 + 合成器 | 全部 NumPy 数学合成 | 音色偏电子/合成国风，非真实乐器录音；无真人声采样 |
| 美术风格 | 风格化写实 + 微缩布景 + 国潮 | 程序化低/中模 + 程序化材质 | 城市楼群/山体/云团为低面数造型；人物为无面部细节剪影 |
| 地标 | 一眼认出 | 原创风格化演绎 | 339 塔、安顺廊桥、天府双塔、武侯祠、都江堰、青城山道观等非测绘级复刻 |

---

## 9. 复现与断点续跑

```bash
cd /d/workspace/wbsea/chengdu_film

# 一键全流程（8 阶段）
bash scripts/make_all.sh

# 或分步执行
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/build_all.py -- --shots all
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/render_previs.py
python scripts/make_contact_sheet.py --mode previs
python scripts/make_audio.py
python scripts/render_all.py --shots all --jobs 3 --samples 24 --mb 2
python scripts/edit_film.py --encode
python scripts/make_contact_sheet.py --mode final
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/render_poster.py -- --engine cycles --samples 128 --frame 112
python scripts/make_poster.py
python scripts/qc_final.py
python scripts/make_qc_report.py
```

- **断点续渲**：`render_shot.py` 逐帧检查 `renders/<sid>/f_XXXX.png` 存在且 >30 KB 即跳过；中断后重跑同一命令即可。强制重渲某镜：删除该镜目录后 `python scripts/render_all.py --shots S13 --jobs 1 --samples 24 --mb 2`。
- **合成断点**：`edit_film.py` 默认跳过已存在且 >20 KB 的 `renders/final_frames/frame_XXXX.png`；改转场/字卡后 `python scripts/edit_film.py --frames 117-122 --force` 只重做该区间，再 `--encode`。
- **字体准备**：若 `assets/fonts/*.ttf` 缺失，用 fontTools 从 Noto CJK 可变字体实例化 Bold/Black/Regular 静态字重（见 `docs/asset_credits.md`）。
- **换机注意**：`scripts/render_all.py` 中 Blender 路径默认为 `D:\app\blender\blender.exe`，可按环境变量 `BLENDER` 或直接修改常量；`make_all.sh` 支持 `BLENDER=... JOBS=... SAMPLES=... MB=... POSTER_ENGINE=... POSTER_SAMPLES=...`。

---

## 10. 待办事项

### 10.1 任务书要求项

- [x] 16 镜分镜、时间线、建模、材质、灯光、动画、渲染（1992 帧含 handle）
- [x] 后期 15 个 6 帧转场 + 开场片名 + 片尾字卡 + 淡入淡出
- [x] 原创配乐 + 全合成音效 + 混音（-14.0 LUFS / -1.5 dBTP / 48 kHz 立体声）
- [x] 成片 `output/chengdu_75s_1080p24.mp4`（1:15.000 / 1800 帧 / 1080p24 / H.264 High 4.1 / AAC 320k / faststart / bt709）
- [x] 4K 海报 `output/chengdu_poster_4k.png`（Cycles 128 采样 + OIDN）
- [x] `output/contact_sheet.jpg`、`output/audio_mix.wav`
- [x] `docs/storyboard.md`、`docs/shotlist.csv`、`docs/styleguide.md`、`docs/asset_credits.md`、`docs/qc_report.md`、`README.md`
- [x] 一键复现脚本、断点续跑、降级记录与恢复命令
- [x] 本文档与 GitHub 仓库 `blender-film`

**结论：任务书要求项无未完成项。**

### 10.2 可选后续（非阻塞，按需进行）

- [ ] **恢复 64 采样 / 8 步运动模糊**：`python scripts/render_all.py --shots all --jobs 1 --samples 64 --mb 8`（约 3.5 小时以上），随后 `python scripts/edit_film.py --force --encode`。
- [ ] **EEVEE 体积雾**：用局部体积立方体替代部分雾卡/锥体，需重测单帧耗时与显存。
- [ ] **S06 两素材叠化版**：另出一版穿门叠化到蒸笼/担面碗的剪辑，与原一镜前推变焦版对比。
- [ ] **大文件托管**：将成片 MP4、4K 海报、Contact Sheet 上传 GitHub Release 或 Git LFS（当前仓库仅含文本/代码/文档）。
- [ ] **仓库合规补全**：按需添加 `LICENSE`（代码）与发布页说明；字体 TTF 若需随仓库分发，可改用 Git LFS 或让使用者自行下载 Noto CJK。
- [ ] **真人采样替换**（若发行用途需要）：真人女声哼唱、真实川剧锣鼓采样等，需记录授权到 `docs/asset_credits.md`。
- [ ] **发布前人工终审**：完整看片一遍，确认节奏、字幕停留时长（片名约 4 s、片尾字卡约 3 s）与声音主观听感。

---

## 11. 本次对话过程备忘

1. 用户以“总导演 + 执行团队”角色下达 75 秒成都主题 3D 概念短片任务书，要求真实创建工程、脚本与渲染文件，禁止只给文字方案、禁止静默降级、禁止未授权素材。
2. 执行过程中多次因网络中断收到“请继续执行任务 / 请继续完成未完成的任务”，均在恢复后继续推进，无需求变更。
3. 先完成环境探测、时间线与文档、核心库与 16 镜搭建，经多轮“渲染关键帧 → 目检 → 修改 → 重建 → 重预演”迭代；随后完成预演、正式渲染（42.1 分钟墙钟）、配乐混音、合成编码、4K 海报、Contact Sheet、质检与报告。
4. 最后按用户要求整理本文档，并在 GitHub 账号 `dengon66432` 下新建仓库 `blender-film`，推送工程源码、文档与总结，确认推送结果与仓库链接。

---

## 12. 美术资产升级与重制（v2，2026-12-23）

> 用户反馈“当前模型的审美水平还有提升空间，请优化建模素材的质量与表现力”。本轮对共享资产库与 16 镜做了系统性美术升级，随后重建全部 `.blend`、重新渲染 1992 帧、重新合成编码成片、重渲 4K 海报并重跑质检。**本节数据为最终版本；前文（v1）的成片大小、耗时等数字仅作历史记录，与本节或 `docs/qc_report.md` 不一致时以 v2 为准。**

### 12.1 问题诊断（对照首版成片/预演逐镜评审）

| 镜号 | 首版主要建模短板 | v2 处理 |
|---|---|---|
| S01 / S07 / S11 / S12 / S16 | 楼群是“方盒 + 大亮窗格”，天际线单薄；S12 街道空旷、S16 城市像黑方块 | 重写 `city_building` / `window_grid`：4 种立面、2×2 分格窗、整窗随机 4 档亮灭、自动加密窗格；裙楼 + 店招带 + 雨棚 + 角柱 + 腰线 + 退台 + 屋顶设备 + 尖顶；339 塔、双塔同步加密构件 |
| S03 / S05 / S06 / S07 / S09 / S10 | 屋顶是一块光滑曲面，无瓦垄、檐口、风铃 | `chinese_roof` / `pyramid_roof` 重写：筒瓦脊、檐口压条、四角起翘尖角与风铃、正脊宝珠、四坡瓦垄、多层宝顶 |
| S08 / S11 | 熊猫像球堆雪人：无脸颊、眼斑不斜、无虹膜、手臂像黑球；竹子光杆 | `panda_adult` / `panda_cub` / `_panda_face` 重做；竹秆加节环、侧枝与双叶簇；S11 爬墙熊猫复用新头部 |
| S05 / S11 / S12 / S15 | 人物像保龄球瓶：圆筒身、球头、无颈无肩 | `stylized_person` 重做：放样躯干、颈耳发帽领、围裙、分节四肢与手 |
| S09 / S16 / S10 | 山体是光滑圆锥、云海是扁圆饼、雪线只有白帽 | `mountain_peak` 四频山脊/沟谷 + 破碎山脊线；`cloud_bank` 改积云簇；`snow_mountain_mat` 双尺度噪声 + 两级 Bump、雪线上移露岩；S09 增 7 座次峰与瀑布崖壁；S10 增块石护岸、步道、路灯、岸树 |
| S06 | 砖块巨大、地面空旷、店铺道具少 | 砖纹加密（scale 2.5）、石板缝、门墩墙帽、辣椒串/玉米、竹凳、碗摞、筷筒、盆栽、巷内招牌 |
| S13 / S14 / S15 | 火锅配菜单调；烤串是圆球肉丸；碰杯手臂粗 | S13 增藕片/土豆/豆腐/青菜/肉丸/金针菇；S14 重做不规则肉块 + 焦痕 + 青椒 + 炭床（三次调光）；S15 手臂收细改深色衣袖 |
| S04 | 脸谱五官偏卡通、头冠只有 5 个球、肩部是两颗大红球 | 头冠加 16 颗珍珠带、7 个绒球、金丝卷草、流苏珠串；新增 8 片云肩（青/红 + 金边）；水袖改为垂袖 + 喇叭袖口；脸谱眼白/瞳孔/眉/腮纹/唇比例收细 |

### 12.2 代码改动清单

| 文件 | 改动 |
|---|---|
| `scripts/cd_assets.py` | 新增 `loft`、`bamboo_chair`；重写 `leaf_cluster`、`bamboo_stalk`、`bamboo_instance`、`persimmon_tree`、`simple_tree`、`window_grid`、`city_building`、`tv_tower_339`、`twin_towers`、`chinese_roof`、`pyramid_roof`、`lantern`、`_panda_face`、`panda_adult`、`panda_cub`、`stylized_person` |
| `scripts/scenes_common.py` | 重写 `mountain_peak`、`cloud_bank`、`trees_on_peak`、`snow_mountain_mat`；补 `cone/cyl` 导入 |
| `scripts/scenes_a.py` | S01 窗光分级 + 滨江树/路灯/游船；S04 云肩/水袖/头冠/脸谱细化；S05 新竹椅/蒸笼/茶杯/菜单牌/盆栽/围裙；S06 砖墙/石板缝/门墩/辣椒串/竹凳/碗摞/招牌；S08 沿用新熊猫与竹 |
| `scripts/scenes_b.py` | S09 次峰/瀑布崖壁/山体参数；S10 水面/护岸块石/步道/路灯/岸树/浪花/山体；S11 新熊猫头/橱窗/灯笼/店招调光；S12 沿用新楼群；S13 新配菜 + 桌面放大；S14 肉串/炭火/烤网重做；S15 碰杯手臂；S16 雪线/多峰/城市加密 |
| `scripts/make_qc_report.py` | “跳过 N 帧”备注改为按日志条件输出 |
| `docs/styleguide.md` | 新增第 9 节“建模资产升级（美术 v2）”完整对照表 |
| `README.md` | 新增第 9 节“美术资产升级（v2）”，更新实测数字 |

### 12.3 迭代验证记录（预览阶段）

- 关键资产逐一以 960×540 / 16 采样预览迭代：S08 熊猫（首版手臂过大遮脸 → 收细手臂、竹子移到嘴边，二次通过）；S01 楼群（首版每格窗独立亮灭导致“棋盘噪点” → 改为整窗随机并降窗光，二次通过）；S14 烤串共 3 轮（球状肉丸 → 方块 → 过曝发白 → 不规则肉块 + 降炭火 + 提亮肉色）；S04 云肩 3 轮（埋进肩部 → 抬高成云肩）；S05 长嘴壶与手位校正；S13 桌面放大消除地平线横带；S15 手臂收细。
- 正式渲染前抽检 S01 / S11 / S14 的 1080p / 24 采样单帧，单帧 2.8–4.5 s，确认无噪点与过曝后启动全量渲染。

### 12.4 v2 重制实测结果

| 项目 | v1 | v2（最终） |
|---|---|---|
| 成片大小 | 254.24 MB | **253.88 MB** |
| 视频 / 容器码率 | 28,113 / 28,435 kb/s | **28,073 / 28,395 kb/s** |
| 时长 / 帧数 / 音频 | 1:15.000 / 1800 / AAC 317 kb/s | 同（不变） |
| 成片响度（MP4 内 ebur128） | -14.0 LUFS / -1.5 dBTP / LRA 2.6 | 同（音频未改） |
| 渲染进程耗时累计 | 119.8 分钟 | **125.3 分钟** |
| 渲染墙钟（3 进程并行） | 2524 s（42.1 分钟） | **2641 s（44.0 分钟）** |
| 单镜耗时范围 | 272–762 s | **279–860 s**（S07 最重 860 s） |
| 合成 1800 帧 | 200.2 s | **188.9 s** |
| 4K 海报（Cycles 128 采样 + OIDN） | 58.9 s | **53.5 s** |
| 场景对象数（重建后） | — | S01 2442、S07 1930、S10 1781、S12 1667、S11 1349、S16 1066、S09 1042、S05 1115、S06 907、S15 706、S08 619、S14 523、S13 346、S04 338、S02 229 |
| 渲染完整性 / 成片帧数 | 16/16、1992 帧、1800 帧 | **16/16、1992 帧、1800 帧（全部 `skipped=0` 新渲染）** |
| 画面扫描 | 近黑帧仅帧 0、1798；最低帧差 0.003 | 近黑帧仅帧 0、1798；最低帧差 0.0031（S16 后拉段） |
| 4K 海报 / Contact Sheet / 预演总览 | 已生成 | **已全部按 v2 重生成** |

v2 各镜渲染耗时（秒）：S01 454、S02 279、S03 385、S04 330、S05 585、S06 514、S07 860、S08 472、S09 300、S10 446、S11 592、S12 698、S13 305、S14 348、S15 513、S16 438。

### 12.5 仓库同步

- 已将 v2 的脚本、文档、README、`PROJECT_SUMMARY.md` 推送至 `https://github.com/dengon66432/blender-film`（新增提交，详见最终汇报）。
- 大文件（成片 MP4、4K 海报、渲染序列、`.blend`、WAV、ffmpeg、TTF）仍不入库，按 README 命令可一键重建。

### 12.6 待办事项（v2 后）

- 任务书要求项与本次美术升级项均已完成，无阻塞待办。
- 可选后续：继续提升 S04 脸谱为更高精度雕塑/法线贴图；S09/S16 山体引入真实高度场位移与岩石分层材质；S15 碰杯手臂改为完整人物前倾动作；将成片/海报上传 GitHub Release；恢复 64 采样 / 8 步运动模糊重渲。

---

## 13. 精修 v3（2026-12-24）：S04 脸谱雕塑 · S15 碰杯动作 · 山体高度场与岩石分层

> 用户要求聚焦三处：S04 脸谱雕塑的造型细节与材质表现；S15 碰杯动作的时间节奏与协调性；山体高度场的地形起伏与岩石分层的结构与过渡，并保证风格统一、衔接自然。本节为 v3 最终数据。

### 13.1 改动清单

| 文件 | 改动 |
|---|---|
| `scripts/scenes_common.py` | 新增高度场噪声工具（`_hash2/_vnoise/_fbm/_ridged/_mtn_raw/_mtn_norm/mtn_eval`）；重写 `mountain_peak`（规则网格高度场）与 `trees_on_peak`（按同一高度函数采样）；重写 `snow_mountain_mat` 并新增 `_strata_core` / `strata_rock_mat`（波状沉积岩层 + 露头斑块遮罩 + 坡度感知雪盖 + 两级 Bump） |
| `scripts/scenes_a.py` | S04：重写脸谱块（44×30 雕刻底模、`mask_sculpt`/`mask_pt`、`make_mask_plate`、`opera_lacquer_mat`、金边与 9 金钉、眼窝/眼白/虹膜/瞳孔/高光/眼睑/金眼线、刀眉 + 眉线、鼻孔/人中、上下唇 + 金唇线、花钿金托宝石、下巴云勾）；云肩 10 瓣 + 垂珠；眉形与漆面光泽微调；S01 山体材质换为 `strata_rock_mat`（晨雾蓝灰两套） |
| `scripts/scenes_b.py` | S15：重写碰杯块（前臂由画面下角入画、卷袖口 + 手 + 指、玻璃杯 + 把手 + 啤酒 + 泡沫组、12 关键帧节奏、右臂领先 1 帧、DinerL/R 同步前倾回弹、泡沫挤压回弹、火花 12+6 + 闪光点光，接触帧锁定 62）；S09：三套岩层色板（露头遮罩）、瀑布崖壁改高度场岩体 `S09_WFCliff` + 基岩、瀑布缩短并顶窄底宽、雾团下移、树高 1.7–3.3；S10：两套绿色岩层色板 + 树采样参数；S16：三套雪线材质（雪线 0.51–0.57、层频 4.4–5.2、扭曲 3.4–3.8） |
| `scripts/make_qc_report.py` | 渲染墙钟备注支持“分批重渲 N 镜”表述 |
| `docs/styleguide.md` | 新增第 10 节“精修记录（v3）” |
| `README.md` | 新增 9.1 节并更新 v3 实测数字 |

### 13.2 迭代验证记录

- **山体**：首版高度场 + 层频 12 的岩层呈“灯芯绒条纹”；降层频至 3–5、加扭曲，仍显规则 → 引入低频噪声“露头斑块”遮罩（`strata_mix` 0.55–0.62）与基色岩面，S09/S10 变为“植被山坡 + 局部岩层露头”；S16 用 0.88 露头 + 雪线 0.51–0.57，形成“下部岩层—上部雪帽”的清晰结构；S09 瀑布原为光滑 ico 崖体，改为高度场岩体（seed 955）后瀑布自然嵌入山坳。
- **S04**：首轮眉毛偏粗偏高、云肩像大盘；调整眉形（半径 0.020、下移 0.006）、漆面 Coat 0.72→0.62、云肩改 10 片小花瓣 + 垂珠；预览帧 50/62/85 及正式帧 43/78 目检通过。
- **S15**：首轮碰杯点位于桌心，双臂横穿整桌 → 先移至桌前缘（y −1.02），仍与主菜重叠 → 最终定于桌前缘近景 (0, −1.62, 1.40)，前臂改为从画面下方两角入画；预览帧 40/58/62/72/96/112 目检：广角时双人举杯自然、碰杯瞬间火花与泡沫挤压可读、低机位收回不遮挡菜品。
- 正式参数抽检后重建 6 镜 `.blend` 并重渲 744 帧。

### 13.3 v3 重制实测结果

| 项目 | v2 | v3（最终） |
|---|---|---|
| 成片大小 | 253.88 MB | **253.33 MB** |
| 视频 / 容器码率 | 28,073 / 28,395 kb/s | **28,011 / 28,333 kb/s** |
| 时长 / 帧数 / 音频 / 响度 | 1:15.000 / 1800 / AAC 317 kb/s / -14.0 LUFS / -1.5 dBTP | 同（不变） |
| 重渲范围 | 全量 16 镜 1992 帧 | **6 镜 744 帧**（S01 132、S04 108、S09 108、S10 108、S15 132、S16 156） |
| 重渲墙钟（3 进程） | 2641 s（44.0 分钟） | **895 s（14.9 分钟）**；单镜 S01 534、S04 807、S09 895、S10 456、S15 468、S16 892 s |
| 合成 1800 帧 | 188.9 s | **205.6 s**；编码约 130 s |
| 4K 海报（Cycles 128 采样 + OIDN） | 53.5 s | **54.0 s** |
| 渲染完整性 / 成片帧数 | 16/16、1992 帧、1800 帧 | **16/16、1992 帧、1800 帧（全量校验通过）** |
| 画面扫描 | 近黑帧 0/1798；最低帧差 0.0031 | 近黑帧 0/1798；最低帧差 **0.0032**（S16 后拉段） |
| 对象数（变化） | S04 338、S09 1042、S10 1781、S15 706 | S04 **479**、S09 **1091**、S10 **1799**、S15 **733**（S01 2442、S16 1066 不变） |

### 13.4 待办（v3 后）

- 三项精修均已完成并重制入片，无阻塞待办。
- 可选后续：S04 脸谱可进一步引入法线/位移贴图与更细的雕刻分区；S15 可将前臂升级为带肘关节的两段式绑定；山体可引入更高分辨率网格与真实侵蚀模拟；将成片与海报上传 GitHub Release。
