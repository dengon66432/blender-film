# 素材来源与授权清单（Asset Credits & Licenses）

本片《成都 · 烟火与雪山》的全部 3D 资产、材质、粒子、配乐、音效、字幕排版与剪辑转场均由本工程脚本原创生成；**未使用任何未授权的视频、图片、音乐、模型、贴图或受版权保护的卡通形象/品牌 Logo**。以下逐项记录来源与授权。

## 1. 字体（Fonts）

| 文件 | 字体 | 来源 | 授权 | 用途 |
|---|---|---|---|---|
| `assets/fonts/NotoSerifSC-Bold.ttf` | Noto Serif SC（静态实例，wght=700） | Google / Adobe Noto CJK；由本机 Windows 字体 `NotoSerifSC-VF.ttf` 经 fontTools 4.69.1 实例化生成 | SIL Open Font License 1.1 | 招牌、匾额、片尾主文案 |
| `assets/fonts/NotoSerifSC-Black.ttf` | Noto Serif SC（静态实例，wght=900） | 同上 | SIL Open Font License 1.1 | 开场片名「成都」、片尾字卡、主要匾额/霓虹字 |
| `assets/fonts/NotoSansSC-Regular.ttf` | Noto Sans SC（静态实例，wght=400） | 同上（`NotoSansSC-VF.ttf`） | SIL Open Font License 1.1 | 「CHENGDU」、英文小字、Contact Sheet 标签 |
| `assets/fonts/OFL-NotoSansCJK.txt`、`OFL-NotoSerifCJK.txt` | SIL OFL 1.1 全文 | https://github.com/notofonts/noto-cjk （Sans/LICENSE、Serif/LICENSE） | 随字体分发 | 授权存档 |

> 说明：字体仅以栅格化字幕/3D 文字形式出现在成片与海报中；OFL 1.1 允许商用、嵌入与衍生，要求不得单独出售字体文件本身，本工程未修改字体名称或版权信息。

## 2. 配乐与音效（Music & Sound Design）

| 资产 | 来源 | 授权 | 说明 |
|---|---|---|---|
| 全部配乐分轨（古筝、琵琶、竹笛、箫、二胡、川剧锣鼓/钹/木鱼、古琴、弦乐、合成器 Pad/Bass/Arp、电子鼓、FM 电钢琴、无词女声哼唱） | 本工程 `scripts/make_audio.py` 用 NumPy 从零合成（加法/减法/FM/Karplus 类拨弦与噪声整形） | 工程原创，可自由商用；无第三方采样 | 4 音动机 `D4–E4–G4–A4` 为原创；未引用任何现有歌曲、影视配乐或网络热歌 |
| 全部环境音效（盖碗碰撞、长嘴壶倒水、麻将洗牌、蒸笼蒸汽、油泼辣子、火锅沸腾与「啵」声、炭火噼啪、熊猫咀嚼、竹叶风声、江水、鸟鸣、自行车铃、川剧锣鼓、人群、碰杯、笑声、车流） | 同上，全部由噪声滤波、正弦/扫频、脉冲与物理启发包络合成 | 工程原创 | 无 CC0 素材库下载；无需署名第三方 |
| `audio/stems/music.wav`、`audio/stems/sfx.wav`、`audio/premix.wav` | 本工程脚本生成 | 工程原创 | 48 kHz 立体声，供复核与重混 |
| `output/audio_mix.wav` | 由 `audio/premix.wav` 经 ffmpeg `loudnorm` 两遍归一化生成 | 工程原创 | -14.0 LUFS / -1.0 dBTP / 75.000s |

## 3. 3D 模型、材质与贴图（3D Assets & Materials）

| 类别 | 生成方式 | 来源/授权 | 涉及资产 |
|---|---|---|---|
| 主角资产 | Blender 4.5.3 Python API 程序化建模（bmesh、曲线、旋转体、文字对象） | 工程原创；无外部模型/贴图 | 太阳神鸟金箔（四鸟绕日、十二道旋转光芒）、武侯祠红墙/门楼/屋檐、川剧脸谱（蓝/黑/金/绿/红五款）、盖碗茶具、长嘴壶、成年/幼年大熊猫、安顺廊桥、IFS 爬墙熊猫、天府双塔、红油火锅与食材、一桌川菜（麻婆豆腐、担担面、红油抄手、糖油果子、冰粉、回锅肉、清炒时蔬） |
| 中景资产 | 同上 | 工程原创 | 339 塔、鹤鸣茶社、宽窄巷子木门/青砖墙/柿子树、早餐铺蒸笼、青城山道观、都江堰鱼嘴/安澜索桥、太古里青瓦屋顶、春熙路霓虹招牌/裸眼 3D 大屏、西岭雪山/龙门山脉 |
| 背景资产 | 程序化循环 + Geometry Nodes 散布（`S08_BambooScatter` 使用 Distribute Points on Faces → Instance on Points） | 工程原创 | 城市楼群、竹林、银杏/阔叶树、灯笼、人群（低面数风格化角色）、车辆、摊位、灯串 |
| 材质与贴图 | 100% 程序化 Blender 节点材质（Principled BSDF、Noise、Brick Texture、Gradient、Emission、Transparent 混合） | 工程原创；无外部图片贴图 | 金箔、朱砂红、青瓦、青砖、湿润石板、玻璃、水面、红油、雪线、蒸汽/雾卡等 |
| 地标表现 | 原创风格化再设计，仅抓“一眼认出”的轮廓特征，不做测绘级复刻 | 工程原创 | 339 塔、安顺廊桥、IFS 爬墙熊猫、天府双塔、武侯祠、鹤鸣茶社、安澜索桥、青城山道观等；不包含任何真实品牌 Logo 或受版权保护的卡通角色模型 |
| 人物 | 低面数风格化胶囊/圆柱/球体拼接角色，剪影/逆光处理 | 工程原创 | 茶客、麻将老人、掺茶师傅、食客、摊主、广场人群、川剧演员躯干与脸谱（非写实人脸） |

## 4. 软件与工具（Software）

| 工具 | 版本 | 来源/授权 | 用途 |
|---|---|---|---|
| Blender | 4.5.3 LTS（build 67807e1800cc，2025-09-09） | blender.org，GPL v3+ | 场景搭建、EEVEE Next 渲染、Cycles 主视觉（可选） |
| FFmpeg | 9.0.2-essentials_build-www.gyan.dev | imageio-ffmpeg 0.8.2 随附二进制，复制至 `tools/ffmpeg.exe`；GPL/LGPL 构建 | 音效混音归一化、H.264/AAC 编码、视频质检 |
| Python | 3.13.14 | PSF License | 全部生成/剪辑/质检脚本 |
| NumPy | 2.5.5 | BSD-3-Clause | 音频合成、转场合成、质检 |
| Pillow | 13.0.0 | MIT-CMU | 字体栅格化、Contact Sheet、海报排版、帧处理 |
| fontTools | 4.69.1 | MIT | 从 Noto 可变字体生成静态字重 |
| imageio-ffmpeg | 0.8.2 | BSD-2-Clause | 提供 ffmpeg 可执行文件 |

## 5. 明确未使用的素材

- 未使用任何网络下载的视频片段、电影/游戏画面、AI 生成图像或第三方 3D 模型；
- 未使用任何流行歌曲、影视配乐、版权音乐库或未授权音效采样；
- 未使用受版权保护的卡通角色（如官方熊猫 IP 模型）、真实品牌 Logo、商标图形；
- 未使用需署名但未署名的 CC0 素材；本工程实际上**不依赖任何外部素材文件**（仅依赖 OFL 字体与开源软件）。
- 参考项目 `OpenMontage` 仅作为工作区已有资料存在，本片未复制其代码或素材。

## 6. 合规声明

- 所有招牌文字（「武侯祠」「鹤鸣茶社」「宽窄巷子」「担担面」「春熙里」「蜀风」「川味集市」「锦城潮玩」「潮流」「成都味道」「春熙路」「太古里」）均为场景说明性中文或原创虚构店名，不指向真实品牌。
- 片中出现的「IFS 爬墙熊猫」为对成都城市公共艺术地标的原创风格化三维演绎，不复制任何受保护的卡通角色造型、纹理或官方标识。
- 如需公开商用发布，建议保留本文件与 `assets/fonts/OFL-*.txt`，并按发布平台要求自行复核地标形象与背景音乐（本片配乐为工程原创，无第三方版权）。
