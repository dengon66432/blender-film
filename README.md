# 《成都 · 烟火与雪山》— 75 秒 3D 概念短片工程

> 雪山下的公园城市，烟火里的幸福成都。  
> 16 镜 / 75.000 秒 / 1800 帧 / 24.000 fps / 1920×1080 / 16:9 / H.264 + AAC  
> 微缩电影布景（diorama）+ 风格化写实 + 新中式国潮；全片无旁白，仅保留开场片名、片尾字卡、原创配乐与合成环境音。

> **GitHub 仓库**：<https://github.com/dengon66432/blender-film>（公开，收录源码、文档与项目总结；成片/海报/渲染序列等大文件未入库，可按本 README 命令重建）。结构化工作纪要见 [docs/project_summary.md](docs/project_summary.md)。

## 1. 快速开始（TL;DR）

```bash
# 进入工程目录（Windows Git Bash）
cd /d/workspace/wbsea/chengdu_film

# 一键重建 16 个 Blender 工程（约 1 分钟）
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/build_all.py -- --shots all

# 断点续渲全部正式帧（逐帧跳过已存在 PNG；支持随时 Ctrl+C 后重跑）
python scripts/render_all.py --shots all --jobs 3 --samples 24 --mb 2

# 合成 1800 帧（转场/片名/片尾/淡出）+ 编码成片
python scripts/edit_film.py --encode

# 重新生成原创配乐/音效/混音（约 30–60 秒）
python scripts/make_audio.py

# 生成 contact sheet、4K 主视觉、质检与 QC 报告
python scripts/make_contact_sheet.py --mode final
"/d/app/blender/blender.exe" -b --factory-startup -P scripts/render_poster.py -- --engine cycles --samples 128 --frame 112
python scripts/make_poster.py
python scripts/qc_final.py
python scripts/make_qc_report.py
```

> 也可直接运行一键脚本 `bash scripts/make_all.sh`（按 8 个阶段顺序执行 build → previs → audio → render → edit/encode → contact sheet → poster → QC；支持环境变量 `BLENDER`、`JOBS`、`SAMPLES`、`MB`、`POSTER_ENGINE`、`POSTER_SAMPLES` 覆盖默认值）。

> 说明：`scripts/edit_film.py --encode` 需要 `renders/S01..S16` 中 16 镜全部渲染完成（每镜 `N+12` 帧，含首尾各 6 帧 handle）。若只重做某几镜，可用 `python scripts/render_all.py --shots S12,S13 --jobs 2`，再重跑 `edit_film.py`（已存在的成片帧会自动跳过，转场帧可加 `--force` 重做）。

## 2. 环境与版本（实测）

| 组件 | 版本 / 配置 | 位置 |
|---|---|---|
| Blender | **4.5.3 LTS**（build 67807e1800cc，2025-09-09） | `D:\app\blender\blender.exe` |
| FFmpeg | **9.0.2-essentials_build-www.gyan.dev**（imageio-ffmpeg 0.8.2 随附） | `tools/ffmpeg.exe` |
| Python | 3.13.14（NumPy 2.5.5、Pillow 13.0.0、fontTools 4.69.1、imageio-ffmpeg 0.8.2） | WorkBuddy 内置 Python |
| CPU / RAM | AMD Ryzen 7 7735H（8C/16T）/ 16 GB | — |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU 6 GB（驱动 581.80，CUDA 13.0；OptiX 可用） | Cycles / EEVEE |
| 磁盘 | D: 约 100 GB，开工时可用约 32 GB | 工程位于 `D:\workspace\wbsea\chengdu_film` |

> 本机没有系统级 `ffmpeg`/`ffprobe` 命令，因此工程把 imageio-ffmpeg 随附的 `ffmpeg.exe` 复制到 `tools/ffmpeg.exe`，所有脚本均使用该绝对/相对路径调用，无需配置 PATH。

## 3. 目录结构

```
chengdu_film/
├─ scripts/
│  ├─ timeline.py             # 16 镜唯一时间线（起止帧、时长、焦段、转场、色彩、声音提示）
│  ├─ make_storyboard.py      # 生成 docs/storyboard.md 与 docs/shotlist.csv
│  ├─ cd_lib.py               # Blender 核心库：材质、几何、相机、渲染、合成、几何节点
│  ├─ cd_assets.py            # 高阶程序化资产：太阳神鸟、廊桥、双塔、熊猫、盖碗、川菜等
│  ├─ scenes_common.py        # 山体、云海、雪线材质、山坡树林、太阳神鸟纹样
│  ├─ scenes_a.py             # S01–S08 场景搭建
│  ├─ scenes_b.py             # S09–S16 场景搭建
│  ├─ build_all.py            # 批量搭建/保存 .blend（可 --preview --frames 出静帧）
│  ├─ render_shot.py          # 单镜逐帧渲染 + 断点续渲（Blender 内运行）
│  ├─ render_all.py           # 多进程并行调度 + 日志（系统 Python）
│  ├─ render_previs.py        # 960×540 / 16 采样 16 镜预演静帧
│  ├─ make_audio.py           # 原创配乐 + 音效 + 混音 + loudnorm 母带
│  ├─ edit_film.py            # 6 帧巧思转场、片名、片尾字卡、淡出、H.264/AAC 编码
│  ├─ make_contact_sheet.py   # 预演/成片 Contact Sheet
│  ├─ render_poster.py        # 4K 主视觉（Cycles 128 采样 / OIDN，失败回退 EEVEE）
│  ├─ make_poster.py          # 4K 海报排版
│  ├─ qc_final.py             # 自动质检（帧数、时长、码流、响度、黑帧/静止扫描）
│  ├─ make_qc_report.py       # 汇总 qc_metrics.json 与渲染日志生成 docs/qc_report.md
│  └─ make_all.sh             # 一键复现脚本（8 阶段全流程）
├─ scenes/                    # 16 个分镜工程 S01.blend … S16.blend
├─ renders/
│  ├─ S01/ … S16/             # PNG RGBA 8-bit 序列（每镜 N+12 帧，含 6 帧首 handle + 6 帧尾 handle）
│  ├─ previs/                 # 960×540 预演静帧
│  ├─ final_frames/           # 合成后的 1800 帧（frame_0000.png … frame_1799.png）
│  ├─ poster/                 # 4K 海报无字源图
│  └─ logs/                   # 每镜渲染日志、驱动日志
├─ audio/
│  ├─ premix.wav              # 未归一化混音
│  ├─ stems/music.wav、sfx.wav
│  └─ loudness_report.txt     # ffmpeg loudnorm / ebur128 实测记录
├─ assets/fonts/              # Noto Serif SC / Noto Sans SC 静态实例 + OFL 授权文本
├─ tools/ffmpeg.exe           # 内置 ffmpeg 9.0.2
├─ docs/
│  ├─ storyboard.md           # 16 镜完整分镜（含运动曲线、转场、声音、帧数核对）
│  ├─ shotlist.csv            # 机器可读镜头表（含场景帧/核心帧/handle 帧映射）
│  ├─ styleguide.md           # 色彩、材质、灯光、镜头、字体、声音规范
│  ├─ asset_credits.md        # 素材来源与授权清单
│  ├─ qc_report.md            # 环境、实际规格、降级说明与验收结果
│  └─ project_summary.md      # 项目总结与工作纪要（结构化文档）
├─ output/
│  ├─ chengdu_75s_1080p24.mp4 # 主成片
│  ├─ chengdu_poster_4k.png   # 3840×2160 主视觉
│  ├─ contact_sheet.jpg       # 每 5 秒一格 + 1:14 片尾的成片总览
│  ├─ audio_mix.wav           # 48 kHz 立体声 24-bit 混音
│  └─ previs_contact_sheet.jpg# 16 镜预演总览（附加）
└─ README.md
```

## 4. 16 镜与节拍

| 节拍 | 时间 | 镜号 | 内容 |
|---|---|---|---|
| 序章 | 0:00–0:09 | S01–S02 | 晨雾中的 339 塔与城市天际线、片名；金沙太阳神鸟金箔 |
| 古韵与市井 | 0:09–0:32 | S03–S07 | 武侯祠红墙夹道；川剧变脸；鹤鸣茶社盖碗茶/长嘴壶/麻将；宽窄巷子穿门一镜前推变焦（35→76mm）到担担面；安顺廊桥蓝调夜景 |
| 生态与山水 | 0:32–0:45 | S08–S10 | 大熊猫基地（成年熊猫啃竹、幼崽翻滚、丁达尔光束）；青城山道观/瀑布/云海；都江堰鱼嘴/安澜索桥 |
| 摩登都市 | 0:45–0:55 | S11–S12 | 太古里青瓦与玻璃幕墙、IFS 爬墙熊猫；春熙路霓虹/裸眼 3D 大屏/天府双塔/车流光轨 |
| 烟火 | 0:55–1:09 | S13–S15 | 红油火锅（毛肚七上八下）；夜市烧烤（炭火、肉串、撒辣椒面、火星）；一桌川菜与碰杯 |
| 尾声 | 1:09–1:15 | S16 | 西岭雪山与龙门山脉、云海、成都天际线、片尾字卡并淡出黑场 |

**帧数核对**：`120+96+96+96+120+120+120+120+96+96+120+120+120+96+120+144 = 1800 帧 = 75.000 秒`（24 fps）。

## 5. 转场与 Handle 机制

- 每镜多渲染 **首 6 帧 + 尾 6 帧 = 12 帧 handle**。渲染帧与核心帧映射：
  - 核心本地帧 `k ∈ [0, N-1]` → 场景帧 `k+7` → 文件 `f_{k+7:04d}.png`；
  - 头部 handle `k=-6..-1` → 场景帧 `1..6`；尾部 handle `k=N..N+5` → 场景帧 `N+7..N+12`。
- 15 个镜头边界全部使用 **6 帧（0.25 秒）** 转场，在 `scripts/edit_film.py` 中合成，不占用核心 1800 帧时长：
  - `glow_radial`（S01→S02 金光溢散匹配晨光）、`gold_red_wipe`（S02→S03）、`red_wipe`（S03→S04 红墙匹配脸谱红）、`circular_swirl`（S04→S05 脸谱旋转成圆形遮罩）、`steam_noise`（S05→S06 盖碗蒸汽匹配蒸笼蒸汽）、`whip_pan`（S06→S07 筷子挑面甩镜）、`ripple`（S07→S08 水面倒影匹配竹叶露珠）、`leaf_wipe`（S08→S09 竹叶擦除）、`mist_wipe`（S09→S10 云雾擦除）、`flash`（S10→S11 水花白闪）、`rect_expand`（S11→S12 熊猫爪子匹配大屏）、`oil_flow`（S12→S13 光轨变火锅红油）、`steam_warm`（S13→S14）、`bokeh`（S14→S15 火星变灯串光斑）、`warm_dissolve`（S15→S16 暖金光芒叠化）。

## 6. 渲染断点续跑方法

1. **单镜续渲**：`render_shot.py` 会逐帧检查 `renders/<镜号>/f_XXXX.png`，文件存在且大于 30 KB 即跳过。中断后重复执行即可从断点继续：
   ```bash
   python scripts/render_all.py --shots all --jobs 3 --samples 24 --mb 2
   ```
2. **强制重渲某镜**：删除该镜目录或其中指定帧，再运行 `--shots Sxx`。例如：
   ```bash
   rm -rf renders/S13 && python scripts/render_all.py --shots S13 --jobs 1 --samples 24 --mb 2
   ```
3. **查看进度**：`tail -f renders/logs/S12.log`（逐帧耗时）或 `tail -f renders/logs/driver.log`（启动/退出）。
4. **合成断点**：`edit_film.py` 默认跳过已存在的 `renders/final_frames/frame_XXXX.png`；如改了转场/字卡逻辑，先删除对应帧或用 `--force` 重做。只重做某段：`python scripts/edit_film.py --frames 117-122 --force`。
5. **GPU 占用**：默认 `--jobs 3`。若显存不足/崩溃，改为 `--jobs 1` 或 `--jobs 2`；日志中 `rc != 0` 时先重跑同一命令（会跳过已完成帧）。

## 7. 实际渲染设置与降级说明（重要）

| 项目 | 目标规格（任务书） | 实际交付 | 说明 |
|---|---|---|---|
| 分辨率 / 帧率 / 时长 / 镜头数 | 1920×1080 / 24 fps / 75 s / 16 镜 / 1800 帧 | **全部保持** | 未静默降低 |
| 渲染引擎 | EEVEE Next（Blender 4.2+） | **EEVEE Next（Blender 4.5.3 LTS）** | — |
| TAA 采样 | 64 | **24**（正式帧）；预演 16 | 64 采样 + 8 步运动模糊在重镜 S12 上实测 6.5 s/帧，1992 帧需 3.5 小时以上；按任务书“硬件性能不足时优先降低采样”降为 24 采样。经 16/64 采样对比，24 采样在 1080p 下画面干净，无可见噪点。 |
| 运动模糊 | 快门 0.5，8 步 | **快门 0.5，2 步** | 降低采样乘数，保留运动模糊方向感 |
| 光线追踪 / 阴影 / 景深 / 合成器 | 开启 / 阴影 2048 / 开启 / Fog Glow + 0.01 色散 | **全部开启** | 阴影池 2048；AgX + Medium High Contrast；合成器 FOG_GLOW + Lensdist 0.01 |
| 暗角 / 胶片颗粒 | 轻微暗角、3% 颗粒 | **ffmpeg 后处理**：`vignette` + `noise=alls=5` | 与 Blender 合成器配合，避免重复辉光 |
| 体积雾 | 局部立方体体积雾 | **软透明雾卡 + 云团 + 发光锥体** | 未启用 EEVEE 体积雾，保证 1080p 可渲染性；视觉为局部雾层/光束 |
| 主视觉海报 | 可用 Cycles 4K / 128 采样 / OIDN | **Cycles（OptiX GPU）3840×2160 / 128 采样 / OIDN，实测 54.0 秒** | 未降级；脚本保留失败时回退 EEVEE 4K 64 采样的兜底 |
| 音乐音效 | 原创/CC0 可商用 | **100% NumPy 程序化原创合成** | 无第三方采样、无版权音乐 |
| 响度 | -14 LUFS / -1 dBTP / 48 kHz 立体声 | **成片 MP4 复测 -14.0 LUFS / -1.5 dBTP / LRA 2.6 LU**（48 kHz 立体声，AAC-LC 317 kb/s） | ffmpeg loudnorm 两遍线性归一化（目标 TP=-1.5，为 AAC 过冲留余量）+ ebur128 复测 |

> **未降级项**：分辨率 1920×1080、帧率 24.000 fps、时长 75.000 秒（1800 帧）、16 镜、12 帧 handle、6 帧转场、开场/片尾字卡、H.264 High 4.1 / yuv420p / AAC-LC 320k / faststart / bt709 全部保留。  
> **降级项**：EEVEE 采样 64→24、运动模糊步数 8→2、体积雾改为雾卡/云团方案（详见 `docs/qc_report.md`）。所有降级均记录原因、影响与恢复命令；恢复 64 采样命令：`python scripts/render_all.py --shots all --jobs 1 --samples 64 --mb 8`（耗时约 3.5 小时以上）。

## 8. 素材授权摘要

- 字体：Noto Serif SC / Noto Sans SC，SIL OFL 1.1；OFL 全文位于 `assets/fonts/OFL-*.txt`。
- 3D 模型/材质/贴图：全部由 `scripts/cd_*.py`、`scenes_*.py` 程序化生成，工程原创，无外部模型/贴图。
- 配乐/音效：全部由 `scripts/make_audio.py` 合成，工程原创，无第三方采样/版权音乐。
- 地标与招牌：原创风格化演绎与虚构店名；无真实品牌 Logo、无受版权保护卡通形象。
- 完整清单与声明见 `docs/asset_credits.md`。

## 9. 美术资产升级（v2，2026-12-23）

首版成片后针对“方盒楼群 / 球堆熊猫 / 光滑圆锥山 / 保龄球人物”等低模观感，对共享资产库与 16 镜做了系统性美术升级，重建全部 `.blend` 并重新渲染、合成、编码成片与海报：

- **城市**：`city_building` / `window_grid` 重写——4 种立面（分格窗 / 横条窗 / 全高玻璃条 / 带形窗）、每窗 2×2 分格且按整窗随机亮灭（暖/冷/暗暖/熄灭 4 档）、自动加密窗格；新增裙楼 + 发光店招带 + 雨棚 + 角柱 + 腰线 + 退台 + 屋顶机房/水箱 + 尖顶航空灯。`tv_tower_339` 增加环形大堂、拱形塔腿、环肋、玻璃鼓座与 16 片翼板；`twin_towers` 增加 8 角翼板与 8 层菱形桁架。
- **建筑与屋顶**：`chinese_roof` / `pyramid_roof` 增加筒瓦脊、檐口压条、四角起翘与风铃、正脊宝珠、四坡瓦垄与多层宝顶；`lantern` 增加 8 条金色经线、双层宝盖与流苏结。
- **自然**：`mountain_peak` 四频山脊/沟谷调制 + 破碎山脊线；`cloud_bank` 改为积云簇；`snow_mountain_mat` 双尺度噪声 + 两级 Bump 并提高雪线；`trees_on_peak` 改为 2–3 层塔形冷杉；`leaf_cluster` 改为 V 形折叶；竹、柿树、阔叶树全部加密枝叶。
- **角色**：`panda_adult` / `panda_cub` / `_panda_face` 重做（放样躯干、黑肩披、掌垫趾豆、斜向眼斑 + 虹膜/瞳孔/高光、吻部鼻嘴、带节竹子；S11 爬墙熊猫复用新头部）；`stylized_person` 重做（放样躯干、颈/耳/发/帽/衣领/围裙、分节四肢与手）。
- **道具与场景**：新增 `bamboo_chair`；S05 增蒸笼/茶具/菜单牌/盆栽/茶博士围裙；S06 增石板缝/门墩墙帽/辣椒串玉米/竹凳/碗摞/筷筒/巷内招牌；S09 增瀑布崖壁与岩块；S10 增鱼嘴步道、路灯、块石护岸、岸树与更细的浪花线；S13 增藕片/土豆片/豆腐/青菜/肉丸/金针菇；S14 重做不规则肉块烤串 + 焦痕 + 炭床；S15 碰杯手臂收细并改深色衣袖；S04 重做云肩、水袖、珍珠冠带、金饰与流苏并细化脸谱五官。
- 完整对照表见 `docs/styleguide.md` 第 9 节；升级过程记录见 `docs/project_summary.md` 第 12 节。

### 9.1 精修 v3（2026-12-24）：脸谱雕塑 · 碰杯动作 · 山体高度场与岩石分层

- **S04 脸谱**：底模改为 44×30 参数化网格并按解析雕刻函数位移（眉弓、颧骨、眼窝、鼻梁鼻头、鼻翼、唇丘、下巴、下颌收窄）；五官贴合曲面——眼窝/眼白/虹膜/瞳孔/高光、上下眼睑与金眼线、上扬刀眉、云纹腮、花钿宝石、鼻孔人中、上下唇与金唇线；脸缘金边 + 9 金钉；`opera_lacquer_mat` 大漆罩光材质（Facing 压暗 + Coat 0.62 + 橘皮 Bump）；云肩 10 瓣 + 垂珠、垂袖喇叭口。
- **S15 碰杯**：接触帧锁定 **62**（=66.58 s，对齐配乐三声碰杯 SFX）；节奏为静止 → 蓄力后撤 → 加速前送 → 贴近 → 接触压杯 → 回弹分开 → 停留致意 → 收回；右臂领先 1 帧、左右略不对称、泡沫组独立缩放、前景人物同步前倾回弹；接触瞬间 12+6 粒火花与暖色闪光；前臂由画面下方两角入画，碰杯点位于桌前缘近景不遮主菜。
- **山体**：`mountain_peak` 改为规则网格高度场（星形山脚 + 域扭曲 + 双频 ridged multifractal + 侵蚀台坎 + 峰高归一化），`trees_on_peak` 用同一高度函数采样；新增岩石分层材质（波状沉积层色带 + 露头斑块遮罩 + 层理/细噪声两级 Bump），`snow_mountain_mat` 叠加噪声 + 坡度感知的雪线与雪面漂移；S09 瀑布崖壁改为紧凑高度场岩体。
- 详细参数与实现见 `docs/styleguide.md` 第 10 节；过程与实测见 `docs/project_summary.md` 第 13 节。

## 10. 已知限制与降级说明

1. **美术风格限制**：全部场景为程序化低/中模 + 程序化材质，视觉是“风格化微缩布景/国潮插画感”，不是写实影视级建模；人物为无面部细节的胶囊/剪影角色；山体、云团、城市楼群为低面数造型。
2. **采样降级**：正式帧 EEVEE TAA 24（非 64）、运动模糊 2 步（非 8 步），原因与恢复命令见第 7 节与 `docs/qc_report.md`；单帧在 3 进程并行时约 2–6 秒，16 镜 1992 帧总耗时见 QC 报告。
3. **体积雾方案**：未启用 EEVEE 体积体积雾；丁达尔光束与蒸汽用透明发光锥体/软卡片模拟，侧视可能有轻微“卡片感”。
4. **转场/标题在后期完成**：片名、片尾字卡、15 个转场由 `edit_film.py` 在后期叠加/合成，不在各镜 .blend 内；各镜 .blend 保留干净 plate 与 handle，便于重剪。
5. **Bokeh 转场耗时**：S14→S15 的 6 帧 bokeh 合成单帧约 5 秒，仅 6 帧，不影响整体；如重跑较慢可单独 `--frames 1533-1538 --force`。
6. **海报引擎**：4K 主视觉已实际用 Cycles（OptiX GPU）+ OIDN、128 采样渲染成功（54.0 秒）；`render_poster.py` 仍保留 Cycles 异常时自动回退 EEVEE 4K 64 采样的兜底逻辑。
7. **音频**：配乐/音效为数学合成，音色偏合成器/电子国风，不是真实乐器录音；无旁白与真实人声采样，女声哼唱与笑声均为合成。响度以成片 MP4 复测为准。
8. **非测绘级地标**：339 塔、安顺廊桥、天府双塔、武侯祠、都江堰、青城山道观等为“一眼认出”的原创风格化设计，不追求真实比例与结构细节。
9. **复现依赖**：`scripts/render_all.py` 中 Blender 路径硬编码为 `D:\app\blender\blender.exe`；如换机请修改该常量或设置环境变量。脚本使用 Windows 路径风格，但 `cd_lib`/`timeline` 均用 `pathlib`，可迁移。

## 11. 实测结果摘要（详见 `docs/qc_report.md`）

| 项目 | 实测结果 |
|---|---|
| 成片 | `output/chengdu_75s_1080p24.mp4`，253.33 MB，视频 28011 kb/s / 容器 28333 kb/s，时长 00:01:15.00，解码 1800 帧 |
| 视频流 | H.264 High@4.1，yuv420p(tv, bt709)，1920×1080，24 fps，CRF 16 / preset slow，faststart |
| 音频流 | AAC-LC，48 kHz 立体声，317 kb/s；MP4 内 ebur128 复测 **-14.0 LUFS / -1.5 dBTP / LRA 2.6 LU** |
| 分镜渲染 | 16/16 镜完成，1992 帧（1800 核心 + 192 handle）；v2 全量 3 进程并行墙钟 **44.0 分钟**（2641 s）；v3 精修后重渲 S01/S04/S09/S10/S15/S16 六镜 744 帧，墙钟 **14.9 分钟**（895 s） |
| 成片合成 | 1800 帧合成（15 个 6 帧转场 + 片名 + 片尾字卡 + 淡入淡出）耗时 205.6 s；ffmpeg 编码约 130 s |
| 4K 海报 | Cycles（OptiX GPU）128 采样 + OIDN，3840×2160，耗时 54.0 秒；`make_poster.py` 排版输出 |
| 自动扫描 | 近黑帧仅帧 0（开场淡入首帧）与帧 1798（片尾淡出末帧）；无冻结/空帧，最低帧差 0.0032 出现在 S16 缓慢后拉段 |

## 12. 交付物核对

- [x] `output/chengdu_75s_1080p24.mp4`（见 QC 报告的实际规格与时长）
- [x] `output/chengdu_poster_4k.png`（3840×2160）
- [x] `output/contact_sheet.jpg`（每 5 秒一格 + 1:14 片尾）
- [x] `output/audio_mix.wav`（48 kHz / 24-bit / 立体声 / -14 LUFS / -1 dBTP）
- [x] `docs/storyboard.md`、`docs/shotlist.csv`、`docs/styleguide.md`、`docs/asset_credits.md`、`docs/qc_report.md`
- [x] `README.md`
- [x] `docs/project_summary.md` / `PROJECT_SUMMARY.md`（项目总结与工作纪要）
- [x] `chengdu_film/` 工程结构：`scripts/ scenes/ renders/ audio/ output/ docs/ assets/ tools/`
