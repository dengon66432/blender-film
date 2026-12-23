# -*- coding: utf-8 -*-
"""Single source of truth for the 75s / 24fps / 16-shot Chengdu concept film.
Pure Python; imported by docs generator, Blender scene builders, audio and edit scripts.
"""
from pathlib import Path

FPS = 24
WIDTH = 1920
HEIGHT = 1080
TOTAL_FRAMES = 1800
DURATION = 75.0
HANDLE = 6  # extra frames rendered on each side (12 per shot total)

ROOT = Path(__file__).resolve().parents[1]

# start/end are [start, end) in core timeline frames at 24 fps.
SHOTS = [
    dict(id="S01", title="雾醒天府", act="序章", start=0, end=120, focal=24,
         move="航拍前推缓降", cam="无人机 24mm：自高空雾层向前下方推进，339 塔从晨雾中显现",
         transition_out="glow_radial", trans_desc="金光溢散匹配晨光（径向金辉）",
         palette="青灰晨雾 + 金色初光 + 深青玻璃", bpm="72", music="古筝泛音四音动机、晨鸟、风声、暖 pad 进入",
         sfx="晨鸟、轻风、远处城市底噪", key="339 塔、成都天际线、晨雾、飞鸟、片名「成都 / CHENGDU」",
         hook="片名于 0:01–0:05 淡入，居中偏下，不遮塔尖"),
    dict(id="S02", title="太阳神鸟", act="古蜀", start=120, end=216, focal=90,
         move="微距推近 + 轻环绕", cam="90mm 微距：贴近金箔圆盘，缓慢推近并绕转，圆盘自转，光束扫过纹样",
         transition_out="gold_red_wipe", trans_desc="金色暗场转入朱砂红墙（金红擦除）",
         palette="暗金 + 乌金底 + 暖白高光", bpm="78", music="金属共鸣、轻鼓点、古筝动机变奏",
         sfx="金属余响、金粉细响", key="金沙太阳神鸟金箔、四鸟绕日、十二道旋转光芒、金粉粒子"),
    dict(id="S03", title="武侯红墙", act="古韵", start=216, end=312, focal=35,
         move="低角度前推", cam="35mm 低机位：沿红墙夹道向前推进，竹影在墙面流动，尽头红灯笼亮起",
         transition_out="red_wipe", trans_desc="红墙匹配脸谱红（朱红方向擦除）",
         palette="朱砂红 + 木棕 + 鎏金 + 竹青", bpm="84", music="低沉大鼓、古筝、箫声铺底",
         sfx="鸟鸣、竹叶沙沙、远处钟声", key="武侯祠红墙夹道、青瓦飞檐、竹影、红灯笼、匾额「武侯祠」"),
    dict(id="S04", title="川剧变脸", act="非遗", start=312, end=408, focal=85,
         move="快速推近 + 轻环绕", cam="85mm：由中近景快速推至脸谱特写并轻绕，脸谱四次瞬切，最后定格红脸",
         transition_out="circular_swirl", trans_desc="脸谱旋转成圆形遮罩（旋转圆形遮罩）",
         palette="朱红 + 墨黑 + 鎏金 + 宝蓝", bpm="86", music="川剧锣鼓、戏腔采样、鼓点加密",
         sfx="川剧锣鼓、舞台烟雾、靠旗猎猎", key="川剧脸谱（蓝/黑/金/绿/红）、靠旗、头冠、舞台烟雾"),
    dict(id="S05", title="鹤鸣茶社", act="市井", start=408, end=528, focal=35,
         move="低机位横移", cam="35mm 低机位：沿茶桌由左向右平稳横移，前景盖碗、长嘴壶掺茶与背景麻将桌依次入画",
         transition_out="steam_noise", trans_desc="盖碗蒸汽匹配蒸笼蒸汽（暖白噪声蒸汽擦除）",
         palette="暖黄灯泡 + 青灰砖墙 + 竹青 + 蒸汽白", bpm="98", music="轻爵士/lo-fi 键盘、琵琶、竹笛、轻电子鼓",
         sfx="盖碗碰撞、长嘴壶倒水、麻将洗牌、人声", key="人民公园鹤鸣茶社、竹椅木桌、盖碗茶、长嘴壶掺茶、老人打麻将"),
    dict(id="S06", title="宽窄巷子 · 担担面", act="街巷", start=528, end=648, focal="35→76",
         move="前推穿越（35→76mm）", cam="35mm 起幅穿过木门，连续前推并变焦至 80mm 微距，落到筷子挑起的担担面",
         transition_out="whip_pan", trans_desc="筷子挑面甩镜（横向速度模糊甩镜）",
         palette="青砖灰 + 木棕 + 柿橙 + 红油赤", bpm="100", music="琵琶轮指、竹笛、lo-fi 鼓组、轻快键盘",
         sfx="自行车铃、蒸笼蒸汽、油泼、叫卖", key="宽窄巷子青砖木门、柿子树、红灯笼、早餐铺蒸笼、担担面红油、筷子挑面"),
    dict(id="S07", title="安顺廊桥", act="夜景", start=648, end=768, focal=24,
         move="无人机低空环绕", cam="24mm 低空：贴近锦江水面自左向右绕桥，廊桥灯火与倒影完整入画，游船缓行",
         transition_out="ripple", trans_desc="水面倒影匹配竹叶露珠（水波涟漪擦除）",
         palette="蓝调深青 + 暖金灯火 + 品红点缀", bpm="96", music="琵琶渐弱、温暖合成器、电子鼓轻推",
         sfx="水声、游船、夜虫、远处人声", key="安顺廊桥、九眼桥蓝调、锦江倒影、游船、城市灯火"),
    dict(id="S08", title="熊猫竹林", act="生态", start=768, end=888, focal="55→72",
         move="缓慢推近", cam="50→75mm：穿过竹叶前景缓慢推近，成年熊猫啃竹、幼崽翻滚，丁达尔光束穿过晨雾",
         transition_out="leaf_wipe", trans_desc="竹叶擦除（叶片形绿色斜向擦除）",
         palette="竹青 + 雾白 + 晨金 + 黑白", bpm="84", music="竹笛主题、古筝点奏、柔和 pad",
         sfx="竹叶风声、熊猫咀嚼、幼崽轻哼", key="大熊猫基地、成年熊猫啃竹、幼崽翻滚、竹林晨雾、丁达尔光束"),
    dict(id="S09", title="青城天下幽", act="山水", start=888, end=984, focal=24,
         move="航拍滑行", cam="24mm 航拍：沿山脊向左前滑行，云雾从峰峦间流过，道观飞檐与瀑布在晨光中显现",
         transition_out="mist_wipe", trans_desc="云雾擦除（青白云雾斜向擦除）",
         palette="竹青 + 雾白 + 晨金 + 黛蓝", bpm="84", music="古琴、箫、弦乐铺底",
         sfx="古琴、流水、鸟鸣、山风", key="青城山云雾峰峦、道观飞檐、瀑布、金边云海"),
    dict(id="S10", title="都江堰", act="山水", start=984, end=1080, focal=24,
         move="无人机环绕", cam="24mm 环绕：围绕鱼嘴自左前绕至右前，碧水被一分为二，安澜索桥横跨江面，浪花飞溅",
         transition_out="flash", trans_desc="水花白闪转入都市霓虹（白闪 + 青品红边）",
         palette="岷江碧 + 浪花白 + 山青 + 索桥红", bpm="92", music="电子脉冲渐入、鼓点提速、竹笛短句",
         sfx="江水、浪花、索桥木板、风声", key="都江堰鱼嘴分水、安澜索桥、岷江碧水、浪花飞溅"),
    dict(id="S11", title="太古里 · 爬墙熊猫", act="摩登", start=1080, end=1200, focal="26→28",
         move="低角度上摇", cam="26→32mm 低角度：从广场人群与青瓦屋顶缓慢上摇，露出玻璃幕墙与 IFS 爬墙熊猫",
         transition_out="rect_expand", trans_desc="熊猫爪子匹配大屏（圆角矩形屏幕扩张擦除）",
         palette="青蓝夜色 + 暖黄橱窗 + 品红/琥珀霓虹", bpm="112", music="都市电子鼓点、合成器贝斯、琵琶切片",
         sfx="都市人声、咖啡杯碟、车流、电子脉冲", key="太古里川西青瓦与玻璃幕墙同框、IFS 爬墙熊猫、街头人群、咖啡外摆"),
    dict(id="S12", title="春熙路 · 天府双塔", act="摩登", start=1200, end=1320, focal="35→24",
         move="前推拉升（35→24mm）", cam="35mm 起幅沿街前推，随后加速拉升越过楼顶并变焦至 24mm，远处天府双塔亮灯、车流光轨铺开",
         transition_out="oil_flow", trans_desc="光轨变火锅红油（赤红流态擦除）",
         palette="青蓝夜色 + 品红 + 琥珀 + 车流光轨", bpm="118", music="电子乐推高、合成器琶音、川剧锣鼓切片，至 S13 前骤停",
         sfx="车流、人群、霓虹电流、快门", key="春熙路霓虹、裸眼 3D 大屏、人潮、天府双塔、车流光轨"),
    dict(id="S13", title="红油火锅", act="烟火", start=1320, end=1440, focal=100,
         move="微距慢动作推近", cam="100mm 微距：贴近红油锅面缓慢推近，气泡翻涌、毛肚七上八下、蒸汽升腾",
         transition_out="steam_warm", trans_desc="火锅蒸汽匹配夜市烟火（暖白蒸汽擦除）",
         palette="红橙红油 + 暖黄灯 + 炭火金 + 青葱点缀", bpm="122", music="0:55 骤停 0.3 秒只留沸腾声，随后国风电子节奏回归",
         sfx="红油沸腾、气泡「啵」声、筷子、蒸汽", key="红油火锅、花椒辣椒、毛肚七上八下、蒸汽"),
    dict(id="S14", title="夜市烧烤", act="烟火", start=1440, end=1536, focal=90,
         move="微距跟拍", cam="90mm 微距：沿烤炉缓慢横移跟拍，炭火明灭、肉串翻动、辣椒面洒落、火星升腾",
         transition_out="bokeh", trans_desc="火星匹配川菜桌灯串光斑（暖色光斑粒子叠化）",
         palette="炭火金 + 辣椒红 + 夜蓝 + 暖黄灯串", bpm="124", music="国风电子鼓点、琵琶扫弦、轻快键盘",
         sfx="炭火噼啪、油滴、撒料、吆喝", key="夜市烧烤摊、炭火、肉串、撒辣椒面、火星飞溅、摊主翻烤"),
    dict(id="S15", title="一桌川菜", act="烟火", start=1536, end=1656, focal=50,
         move="俯拍环绕接平视前推", cam="50mm：由俯拍轻环绕下降至平视前推，食客举杯碰杯，蒸汽与灯串光斑环绕",
         transition_out="warm_dissolve", trans_desc="笑声匹配剪辑，暖金光芒渐隐至雪山晨光",
         palette="暖黄灯串 + 红橙川菜 + 青绿点缀 + 夜市霓虹", bpm="122", music="轻快打击乐、古筝、琵琶、合成器暖底",
         sfx="碰杯、碗筷、笑声、街市人声", key="一桌川菜（麻婆豆腐、担担面、龙抄手、糖油果子、冰粉）、食客碰杯、街市"),
    dict(id="S16", title="雪山下的公园城市", act="尾声", start=1656, end=1800, focal=24,
         move="无人机缓慢后拉", cam="24mm 航拍：自云海上方缓慢后拉抬升，前景成都天际线，远处西岭雪山与龙门山脉被晨光染金",
         transition_out="fade_black", trans_desc="片尾字卡叠化后淡出黑场",
         palette="金橙晨光 + 雪白 + 淡青 + 城市暖灯", bpm="78", music="管弦 + 古筝主题升华、无词女声哼唱、余韵收束",
         sfx="高山风、晨鸟、云海低频", key="西岭雪山、龙门山脉、云海、成都天际线、片尾字卡"),
]

for i, s in enumerate(SHOTS):
    s["n"] = s["end"] - s["start"]
    s["start_s"] = s["start"] / FPS
    s["end_s"] = s["end"] / FPS
    s["dur"] = s["n"] / FPS
    s["index"] = i + 1

assert sum(s["n"] for s in SHOTS) == TOTAL_FRAMES, "timeline must sum to 1800"
assert SHOTS[0]["start"] == 0 and SHOTS[-1]["end"] == TOTAL_FRAMES

def shot_by_id(sid):
    for s in SHOTS:
        if s["id"] == sid:
            return s
    raise KeyError(sid)

def prev_shot(sid):
    i = [s["id"] for s in SHOTS].index(sid)
    return SHOTS[i - 1] if i > 0 else None

def next_shot(sid):
    i = [s["id"] for s in SHOTS].index(sid)
    return SHOTS[i + 1] if i < len(SHOTS) - 1 else None

def tc(frame, fps=FPS):
    """timecode mm:ss:ff"""
    f = int(round(frame))
    s, ff = divmod(f, fps)
    m, ss = divmod(s, 60)
    return f"{m:02d}:{ss:02d}:{ff:02d}"

def tc_short(frame, fps=FPS):
    s = frame / fps
    return f"{int(s // 60)}:{int(s % 60):02d}.{int(round((s - int(s)) * 10))}"
