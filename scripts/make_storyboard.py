# -*- coding: utf-8 -*-
"""Generate docs/storyboard.md and docs/shotlist.csv from timeline.py."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import timeline as T

ROOT = T.ROOT
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

def cam_curve(s):
    # Explicit curve descriptions for documentation and reproducibility.
    curves = {
        "S01": "位置 Bezier 缓入缓出：0.0s 高空远位 → 0.4s 起幅保持 → 4.6s 落幅 → 5.0s 保持；高度同步下降",
        "S02": "推近 + 轻环绕：0.4s 起幅 → 3.6s 落幅，圆盘 Z 轴 0→38° 自转，光束 0→55° 扫过",
        "S03": "低机位前推：0.4s 起幅 → 3.6s 落幅，灯笼亮度 0.2→1.0 在 2.8–3.6s 拉高",
        "S04": "快速推近 + 轻环绕：0.4s 起幅 → 2.2s 推近 → 3.6s 落幅；脸谱在 0.9/1.9/2.8/3.3s 瞬切",
        "S05": "低机位横移：0.4s 起幅 → 4.6s 落幅；长嘴壶水流与蒸汽循环，麻将牌 3.2s 推倒",
        "S06": "一镜内连续：0.4s 起幅 → 4.6s 落幅，前推穿门；焦距 35→76mm；2.6–3.8s 穿过木门进入早餐铺并落到蒸笼/面碗（无切镜）",
        "S07": "低空环绕：0.4s 起幅 → 4.6s 落幅，沿锦江水面自左向右绕桥；游船匀速缓行",
        "S08": "缓慢推近：0.4s 起幅 → 4.6s 落幅；成年熊猫啃竹、幼崽翻滚、光束微移",
        "S09": "航拍滑行：0.4s 起幅 → 3.6s 落幅；云层漂移、瀑布流动、金边光渐强",
        "S10": "环绕：0.4s 起幅 → 3.6s 落幅；浪花粒子循环，水流沿鱼嘴两侧加速",
        "S11": "低角度上摇：0.4s 起幅 → 4.6s 落幅；人群行走、咖啡蒸汽、熊猫头部微动",
        "S12": "前推拉升一镜到底：0.4s 起幅 → 2.4s 前推 → 4.6s 拉升越过楼顶 → 5.0s 保持；焦距 35→24mm",
        "S13": "微距慢动作推近：0.4s 起幅 → 4.6s 落幅；毛肚 7 次下锅 8 次提起，气泡循环翻涌",
        "S14": "微距跟拍：0.4s 起幅 → 3.6s 落幅；肉串翻面、辣椒面洒落、火星上升",
        "S15": "俯拍环绕接平视前推：0.4s 起幅 → 2.4s 环绕下降 → 4.6s 平视落幅；2.6s 碰杯；极轻手持 0.01m 抖动",
        "S16": "缓慢后拉：0.4s 起幅 → 5.6s 落幅；云海漂移、晨光渐亮；1:12–1:15 叠入片尾字卡后淡出",
    }
    return curves[s["id"]]

def camera_spec(s):
    specs = {
        "S01": ("(-46,-96,44) → (-16,-66,27)", "(2,0,72) → (2,0,70)", "24mm"),
        "S02": ("(-0.8,-12.5,1.8) → (2.0,-10.5,0.9)", "(0,0,0.0) → (0,0,0.0)", "90mm"),
        "S03": ("(0.1,-6.5,1.15) → (0.4,3.8,1.25)", "(1.0,9.0,1.9) → (1.0,13.0,1.9)", "35mm"),
        "S04": ("(-1.1,-6.8,1.65) → (0.8,-4.3,1.72)", "(0,0,1.72) → (0,0,1.74)", "85mm"),
        "S05": ("(-4.8,-6.6,0.98) → (2.2,-6.4,1.02)", "(0.4,-0.2,1.15) → (0.9,-0.2,1.2)", "35mm"),
        "S06": ("(0.12,-9.4,1.62) → (0.0,8.15,1.56)", "(0,-0.2,1.82) → (0,11.05,1.35)", "35→76mm"),
        "S07": ("(-19,-24,3.2) → (9,-19,2.3)", "(0,0,6.0) → (0,0,6.3)", "24mm"),
        "S08": ("(-3.6,-10.5,1.62) → (-1.92,-8.55,1.42)", "(0,0.15,1.4) → (0.05,0.15,1.54)", "55→72mm"),
        "S09": ("(-14,-31,12.5) → (4,-25,14.0)", "(0,0,10.0) → (2,2,11.0)", "24mm"),
        "S10": ("(-24,-28,13.5) → (18,-23,9.0)", "(0,2,3.0) → (0,3,3.2)", "24mm"),
        "S11": ("(-7.6,-18.2,1.32) → (-6.1,-20.9,1.51)", "(-0.5,1,4.8) → (3.85,3.2,16.9)", "26→28mm"),
        "S12": ("(0,-19.5,1.7) → (0,-6.5,2.6) → (0,4.6,16.9)", "(0,18,7.5) → (0,28,11) → (0,78,26.5)", "35→24mm"),
        "S13": ("(-0.7,-4.8,2.45) → (-0.2,-3.35,2.1)", "(0,0,0.55) → (0.05,0,0.6)", "100mm"),
        "S14": ("(-1.6,-5.0,1.8) → (0.7,-4.4,1.6)", "(0,0,1.0) → (0.25,0,1.05)", "90mm"),
        "S15": ("(-0.8,-4.6,5.3) → (0.2,-4.2,3.1) → (1.4,-5.4,1.65)", "(0,0,0.9) → (0,0,1.0) → (0,0,1.15)", "50mm"),
        "S16": ("(-6,-58,22) → (-3,-98,36)", "(0,20,22) → (0,30,26)", "24mm"),
    }
    a, b, f = specs[s["id"]]
    return a, b, f

lines = []
lines.append("# 《成都 · 烟火与雪山》分镜脚本\n")
lines.append("> 75 秒 / 24 fps / 1800 帧 / 16 镜 / 1920×1080 / 16:9  \n> 核心主题：雪山下的公园城市，烟火里的幸福成都。  \n> 叙事：从晨雾到火锅，再到雪山的一次城市呼吸。全片无旁白，仅保留开场片名、片尾字卡、原创配乐与环境音。\n")
lines.append("## 0. 总览与节拍\n")
lines.append("| 节拍 | 时间 | 镜号 | 情绪/节奏 | 主导色彩 | 配乐 BPM |")
lines.append("|---|---|---|---|---|---|")
acts = [
    ("序章", "0:00–0:09", "S01–S02", "慢起、悬念、庄严", "青灰晨雾 + 鎏金", "72–78"),
    ("古韵与市井", "0:09–0:32", "S03–S07", "舒展 → 轻快，市井烟火", "朱砂红/木棕 → 暖黄/青灰 → 蓝调暖金", "84–100"),
    ("生态与山水", "0:32–0:45", "S08–S10", "清新、开阔、提速", "竹青/雾白/晨金 → 岷江碧", "84–92"),
    ("摩登都市", "0:45–0:55", "S11–S12", "提速、霓虹、推高", "青蓝夜色 + 品红/琥珀", "112–118"),
    ("烟火", "0:55–1:09", "S13–S15", "热烈、油润、欢聚", "红橙红油 + 炭火金 + 暖黄灯串", "122–124"),
    ("尾声", "1:09–1:15", "S16", "回落、升华、余韵", "金橙晨光 + 雪白 + 淡青", "78"),
]
for a in acts:
    lines.append("| " + " | ".join(a) + " |")
lines.append("\n**帧数核对**：")
lines.append("```")
for s in T.SHOTS:
    lines.append(f"{s['id']}  {T.tc(s['start'])} – {T.tc(s['end'])}  {s['n']:3d}f  {s['dur']:.3f}s")
lines.append(f"TOTAL {T.TOTAL_FRAMES} frames = {T.TOTAL_FRAMES/T.FPS:.3f}s")
lines.append("```\n")
lines.append("## 1. 视觉与制作总纲\n")
lines.append("- **风格**：微缩电影布景（diorama）+ 风格化写实 + 新中式国潮；结构约 80% 可信、20% 夸张；轮廓清晰、边缘倒角、体块感强。")
lines.append("- **镜头语言**：每镜一个主运动，起落幅各留约 0.4 秒稳定（10 帧），Bezier 缓入缓出；S06 穿门进入早餐铺（连续前推 + 变焦，一镜内连续过渡）与 S12 前推拉升为一镜内连续运动。")
lines.append("- **转场**：全部转场在剪辑阶段以 6 帧（0.25 秒）完成，使用每镜首尾各 6 帧、合计 12 帧 handle；至少 8 个有视觉动机的匹配/擦除转场。")
lines.append("- **色彩**：全片青橙互补为底色，霓虹只做点缀；AgX / Medium High Contrast；轻微 Fog Glow、暗角、3% 胶片颗粒、0.01 色散。")
lines.append("- **人物**：风格化低面数角色与剪影，不拍写实人脸大特写，不拍复杂手指；美食与茶具使用侧逆光突出油润与蒸汽。")
lines.append("- **无版权风险**：全部几何体、材质、粒子、配乐与音效程序化原创；字体使用 OFL 授权的 Noto Serif SC / Noto Sans SC；不使用真实品牌 Logo。\n")
lines.append("## 2. 16 镜分镜\n")
for s in T.SHOTS:
    cam_a, cam_b, focal_txt = camera_spec(s)
    lines.append(f"### {s['id']}｜{s['title']}（{s['act']}）\n")
    lines.append(f"- **时间**：`{T.tc(s['start'])} – {T.tc(s['end'])}`（{s['dur']:.1f}s，{s['n']} 帧；核心帧 {s['start']}–{s['end']-1}）")
    lines.append(f"- **景别/焦段**：{s['move']}；{focal_txt}")
    lines.append(f"- **机位运动**：{s['cam']}")
    lines.append(f"- **位置 A→B**：`{cam_a}`；**注视点 A→B**：`{cam_b}`")
    lines.append(f"- **运动曲线**：{cam_curve(s)}")
    lines.append(f"- **画面与城市元素**：{s['key']}")
    lines.append(f"- **转场（出）**：{s['trans_desc']}（{s['transition_out']}，6 帧）")
    lines.append(f"- **色彩与布光**：{s['palette']}；三点布光 + 画内实用光源；局部体积感以雾卡/光束实现")
    lines.append(f"- **音乐（{s['bpm']} BPM）**：{s['music']}")
    lines.append(f"- **音效**：{s['sfx']}")
    if s.get("hook"):
        lines.append(f"- **钩子/字卡**：{s['hook']}")
    lines.append("")
lines.append("## 3. 转场清单（全部 6 帧）\n")
lines.append("| 边界 | 类型 | 视觉动机与实现 |")
lines.append("|---|---|---|")
for i, s in enumerate(T.SHOTS[:-1]):
    nxt = T.SHOTS[i+1]
    lines.append(f"| {s['id']}→{nxt['id']} | `{s['transition_out']}` | {s['trans_desc']} |")
lines.append(f"| {T.SHOTS[-1]['id']}→黑场 | `fade_black` | {T.SHOTS[-1]['trans_desc']} |")
lines.append("\n## 4. 字幕与字卡规范\n")
lines.append("- **开场片名**：0:01–0:05（帧 24–119）叠加于 S01，主字「成都」使用 Noto Serif SC Black，字距舒展；副字「CHENGDU」使用 Noto Sans SC，宽字距；整体居中偏下，最高不超过画面 72% 高度，绝不遮挡 339 塔尖。")
lines.append("- **片尾字卡**：1:12–1:15（帧 1728–1799）叠加于 S16，主文案「成都 · 雪山下的公园城市 烟火里的幸福成都」，小字「CHENGDU / A Blender AI Concept Film」；不滚动，停留满 3 秒，最后 0.5 秒随画面淡出黑场。")
lines.append("- **禁止**：章节字幕、旁白、随机英文、长句说明、水印、未授权字体。\n")
lines.append("## 5. 音乐与声音设计\n")
lines.append("- **4 音成都主题动机**：`D4 – E4 – G4 – A4`（五声音阶上行四音），以不同乐器在每幕变奏：古筝泛音（序章）→ 金属/编钟质感（古蜀）→ 箫（古韵）→ 琵琶轮指（市井/街巷）→ 竹笛（生态）→ 古琴（山水）→ 合成器 Pluck（都市）→ 合奏 + 无词女声（尾声）。")
lines.append("- **BPM 分段**：72（0–5s）→ 78（5–9s）→ 84（9–17s）→ 98–100（17–32s）→ 96 回落（27–32s）→ 84（32–45s）→ 112–118（45–55s）→ 122–124（55–69s）→ 78（69–75s）。")
lines.append("- **关键声音设计**：0:55（S13 开场）音乐骤停 0.3 秒，仅留红油沸腾与一声「啵」；S12→S13 以速度渐变 + 沸腾声完成从城市到火锅的尺度切换；每幕转场对齐重拍或停顿。")
lines.append("- **混音目标**：48 kHz 立体声 WAV，综合响度 -14 LUFS，真峰值 ≤ -1 dBTP；音乐在关键音效处侧链避让，开头淡入、结尾淡出。\n")
lines.append("## 6. 资产分级与制作方式\n")
lines.append("- **主角资产（高精度程序化建模）**：太阳神鸟金箔、武侯祠红墙与屋檐、川剧脸谱、盖碗茶具与长嘴壶、成年/幼年大熊猫、安顺廊桥、IFS 爬墙熊猫、天府双塔、火锅与食材、一桌川菜。")
lines.append("- **中景资产**：鹤鸣茶社桌椅、宽窄巷子木门与青砖墙、蒸笼、青城山道观、都江堰鱼嘴与安澜索桥、太古里屋顶、春熙路霓虹与大屏、339 塔、西岭雪山。")
lines.append("- **背景资产（实例化）**：竹林/树木使用 Geometry Nodes 散布；城市楼群、灯笼、人群、车流、摊位以实例或程序化循环生成；远景以雾与背景板压缩层次。")
lines.append("- **材质**：PBR 程序化材质库（详见 docs/styleguide.md），金箔 metallic=1.0 / roughness 0.25–0.4；青瓦 0.7；湿润石板 0.25；玻璃 0.05；红油 0.1 + 次表面散射；蒸汽使用低密度透明雾卡与粒子。")
lines.append("- **单位**：公制；城市外景按真实尺度，美食与茶具按桌面微距尺度；微缩感依靠景深、浅景深构图、移轴式浅焦与灯光实现。\n")

(DOCS / "storyboard.md").write_text("\n".join(lines), encoding="utf-8")

# CSV
rows = []
for s in T.SHOTS:
    rows.append({
        "shot": s["id"], "act": s["act"], "title": s["title"],
        "start_tc": T.tc(s["start"]), "end_tc": T.tc(s["end"]),
        "start_frame": s["start"], "end_frame_excl": s["end"], "frames": s["n"],
        "duration_s": f"{s['dur']:.1f}", "fps": T.FPS,
        "focal_mm": camera_spec(s)[2], "camera_move": s["move"],
        "camera_curve": cam_curve(s), "transition_out": s["transition_out"],
        "transition_desc": s["trans_desc"], "palette_light": s["palette"],
        "bpm": s["bpm"], "music": s["music"], "sfx": s["sfx"], "key_elements": s["key"],
        "handle_head_frames": T.HANDLE, "handle_tail_frames": T.HANDLE,
        "render_frame_start": 1, "render_frame_end": s["n"] + T.HANDLE * 2,
        "core_scene_frame_start": T.HANDLE + 1, "core_scene_frame_end": s["n"] + T.HANDLE,
    })
fields = list(rows[0].keys())
with open(DOCS / "shotlist.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print("wrote storyboard.md and shotlist.csv; total frames =", sum(s["n"] for s in T.SHOTS))
