"""奇门遁甲排盘引擎"""
from datetime import datetime
from typing import Optional
from lunar_python import Solar

# 九宫位置 (洛书九宫)
# 4 9 2
# 3 5 7
# 8 1 6
JIU_GONG = {
    1: {"name": "坎一宫", "direction": "北", "dizhi": ["子"], "element": "水"},
    2: {"name": "坤二宫", "direction": "西南", "dizhi": ["未", "申"], "element": "土"},
    3: {"name": "震三宫", "direction": "东", "dizhi": ["卯"], "element": "木"},
    4: {"name": "巽四宫", "direction": "东南", "dizhi": ["辰", "巳"], "element": "木"},
    5: {"name": "中五宫", "direction": "中", "dizhi": [], "element": "土"},
    6: {"name": "乾六宫", "direction": "西北", "dizhi": ["戌", "亥"], "element": "金"},
    7: {"name": "兑七宫", "direction": "西", "dizhi": ["酉"], "element": "金"},
    8: {"name": "艮八宫", "direction": "东北", "dizhi": ["丑", "寅"], "element": "土"},
    9: {"name": "离九宫", "direction": "南", "dizhi": ["午"], "element": "火"},
}

# 九星
JIU_XING = ["天蓬", "天芮", "天冲", "天辅", "天禽", "天心", "天柱", "天任", "天英"]

# 八门
BA_MEN = ["休门", "死门", "伤门", "杜门", "开门", "惊门", "生门", "景门"]

# 八神
BA_SHEN = ["值符", "螣蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]

# 三奇六仪
SAN_QI_LIU_YI = ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"]

# 天干
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

# 地支
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 节气与局数对应表
# 阳遁：冬至后用阳遁
# 阴遁：夏至后用阴遁
JIE_QI_JU = {
    # 阳遁
    "冬至": {"type": "阳", "ju": [1, 7, 4]},  # 上中下元
    "小寒": {"type": "阳", "ju": [2, 8, 5]},
    "大寒": {"type": "阳", "ju": [3, 9, 6]},
    "立春": {"type": "阳", "ju": [8, 5, 2]},
    "雨水": {"type": "阳", "ju": [9, 6, 3]},
    "惊蛰": {"type": "阳", "ju": [1, 7, 4]},
    "春分": {"type": "阳", "ju": [3, 9, 6]},
    "清明": {"type": "阳", "ju": [4, 1, 7]},
    "谷雨": {"type": "阳", "ju": [5, 2, 8]},
    "立夏": {"type": "阳", "ju": [4, 1, 7]},
    "小满": {"type": "阳", "ju": [5, 2, 8]},
    "芒种": {"type": "阳", "ju": [6, 3, 9]},
    # 阴遁
    "夏至": {"type": "阴", "ju": [9, 3, 6]},
    "小暑": {"type": "阴", "ju": [8, 2, 5]},
    "大暑": {"type": "阴", "ju": [7, 1, 4]},
    "立秋": {"type": "阴", "ju": [2, 5, 8]},
    "处暑": {"type": "阴", "ju": [1, 4, 7]},
    "白露": {"type": "阴", "ju": [9, 3, 6]},
    "秋分": {"type": "阴", "ju": [7, 1, 4]},
    "寒露": {"type": "阴", "ju": [6, 9, 3]},
    "霜降": {"type": "阴", "ju": [5, 8, 2]},
    "立冬": {"type": "阴", "ju": [6, 9, 3]},
    "小雪": {"type": "阴", "ju": [5, 8, 2]},
    "大雪": {"type": "阴", "ju": [4, 7, 1]},
}

# 阳遁地盘排列 (从坎一宫开始顺排)
YANG_DIPAN = {
    1: ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"],
    2: ["乙", "戊", "己", "庚", "辛", "壬", "癸", "丁", "丙"],
    3: ["丙", "乙", "戊", "己", "庚", "辛", "壬", "癸", "丁"],
    4: ["丁", "丙", "乙", "戊", "己", "庚", "辛", "壬", "癸"],
    5: ["癸", "丁", "丙", "乙", "戊", "己", "庚", "辛", "壬"],
    6: ["壬", "癸", "丁", "丙", "乙", "戊", "己", "庚", "辛"],
    7: ["辛", "壬", "癸", "丁", "丙", "乙", "戊", "己", "庚"],
    8: ["庚", "辛", "壬", "癸", "丁", "丙", "乙", "戊", "己"],
    9: ["己", "庚", "辛", "壬", "癸", "丁", "丙", "乙", "戊"],
}

# 阴遁地盘排列 (从坎一宫开始逆排)
YIN_DIPAN = {
    1: ["戊", "乙", "丙", "丁", "癸", "壬", "辛", "庚", "己"],
    2: ["己", "戊", "乙", "丙", "丁", "癸", "壬", "辛", "庚"],
    3: ["庚", "己", "戊", "乙", "丙", "丁", "癸", "壬", "辛"],
    4: ["辛", "庚", "己", "戊", "乙", "丙", "丁", "癸", "壬"],
    5: ["壬", "辛", "庚", "己", "戊", "乙", "丙", "丁", "癸"],
    6: ["癸", "壬", "辛", "庚", "己", "戊", "乙", "丙", "丁"],
    7: ["丁", "癸", "壬", "辛", "庚", "己", "戊", "乙", "丙"],
    8: ["丙", "丁", "癸", "壬", "辛", "庚", "己", "戊", "乙"],
    9: ["乙", "丙", "丁", "癸", "壬", "辛", "庚", "己", "戊"],
}

# 宫位顺序 (洛书飞宫顺序)
GONG_ORDER = [8, 3, 4, 9, 2, 7, 6, 1, 5]  # 中五宫寄坤二宫


def get_dun_type_and_ju(year: int, month: int, day: int) -> tuple:
    """
    确定遁甲类型(阳遁/阴遁)和局数
    简化版：根据月份和日期粗略确定节气和局数
    """
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()

    # 获取当月节气
    jie_qi = lunar.getPrevJieQi()
    jie_qi_name = jie_qi.getName() if jie_qi else "冬至"

    # 确定遁甲类型和局数
    if jie_qi_name in JIE_QI_JU:
        info = JIE_QI_JU[jie_qi_name]
        dun_type = info["type"]
        # 根据日期确定上中下元
        # 每元5天，用日数模15来确定
        day_in_term = day % 15
        if day_in_term <= 5:
            ju = info["ju"][0]  # 上元
        elif day_in_term <= 10:
            ju = info["ju"][1]  # 中元
        else:
            ju = info["ju"][2]  # 下元
    else:
        # 默认阳遁一局
        dun_type = "阳"
        ju = 1

    return dun_type, ju


def get_dizhi_gong(dizhi: str) -> int:
    """地支所在的宫位"""
    for gong, info in JIU_GONG.items():
        if dizhi in info["dizhi"]:
            return gong
    return 5  # 中宫


def get_hour_ganzhi(year: int, month: int, day: int, hour: int) -> tuple:
    """获取时辰干支"""
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()
    hour_zhi_idx = (hour + 1) // 2 % 12
    return lunar.getDayGan(), DI_ZHI[hour_zhi_idx]


def place_dipan(dun_type: str, ju: int) -> dict:
    """
    安地盘
    返回 {宫位: 天干}
    """
    if dun_type == "阳":
        dipan = YANG_DIPAN.get(ju, YANG_DIPAN[1])
    else:
        dipan = YIN_DIPAN.get(ju, YIN_DIPAN[1])

    result = {}
    for i, gong in enumerate(GONG_ORDER):
        result[gong] = dipan[i]
    return result


def place_tianpan(dipan: dict, hour_gan: str) -> dict:
    """
    安天盘
    根据时辰天干确定天盘落宫
    以时干为起点，按照地盘排列顺序飞布
    """
    # 找到时干在地盘的位置
    hour_gong = 1
    for gong, gan in dipan.items():
        if gan == hour_gan:
            hour_gong = gong
            break

    # 天盘以时干落宫为起点，按照洛书飞宫顺序排列
    tianpan = {}
    order = GONG_ORDER
    start_idx = order.index(hour_gong) if hour_gong in order else 0

    for i, gong in enumerate(order):
        src_gong = order[(start_idx + i) % 9]
        tianpan[gong] = dipan.get(src_gong, "")

    return tianpan


def place_bamen(dun_type: str, ju: int, hour_zhi: str) -> dict:
    """
    安八门
    根据值使确定八门落宫
    """
    # 值使门根据时辰地支确定
    zhi_shi_idx = DI_ZHI.index(hour_zhi) if hour_zhi in DI_ZHI else 0

    if dun_type == "阳":
        # 阳遁顺排
        start = (ju - 1 + zhi_shi_idx) % 8
    else:
        # 阴遁逆排
        start = (ju - 1 - zhi_shi_idx + 8) % 8

    bamen = {}
    for i in range(8):
        men_idx = (start + i) % 8
        gong = GONG_ORDER[i]
        bamen[gong] = BA_MEN[men_idx]

    return bamen


def place_jiuxing(dun_type: str, ju: int, hour_gan: str) -> dict:
    """
    安九星
    根据值符确定九星落宫
    """
    # 值符星根据时干确定
    gan_idx = TIAN_GAN.index(hour_gan) if hour_gan in TIAN_GAN else 0

    if dun_type == "阳":
        start = (ju - 1 + gan_idx) % 9
    else:
        start = (ju - 1 - gan_idx + 9) % 9

    jiuxing = {}
    for i in range(9):
        xing_idx = (start + i) % 9
        gong = GONG_ORDER[i]
        jiuxing[gong] = JIU_XING[xing_idx]

    return jiuxing


def place_bashen(dun_type: str, ju: int, hour_gan: str) -> dict:
    """
    安八神
    根据阴阳遁和时干确定八神落宫
    """
    gan_idx = TIAN_GAN.index(hour_gan) if hour_gan in TIAN_GAN else 0

    if dun_type == "阳":
        start = (ju - 1 + gan_idx) % 8
    else:
        start = (ju - 1 - gan_idx + 8) % 8

    bashen = {}
    for i in range(8):
        shen_idx = (start + i) % 8
        gong = GONG_ORDER[i]
        bashen[gong] = BA_SHEN[shen_idx]

    return bashen


def get_kongwang(hour_ganzhi: str) -> list:
    """计算空亡"""
    # 简化版：根据日柱确定空亡
    # 实际需要根据日柱旬首计算
    return []


def get_mashen(hour_zhi: str) -> str:
    """确定马星"""
    ma_map = {
        "子": "寅", "丑": "亥", "寅": "申", "卯": "巳",
        "辰": "寅", "巳": "亥", "午": "申", "未": "巳",
        "申": "寅", "酉": "亥", "戌": "申", "亥": "巳",
    }
    return ma_map.get(hour_zhi, "")


def calculate_qimen(
    year: int, month: int, day: int, hour: int,
) -> dict:
    """
    奇门遁甲排盘

    Args:
        year, month, day, hour: 起盘时间
    """
    # 1. 确定遁甲类型和局数
    dun_type, ju = get_dun_type_and_ju(year, month, day)

    # 2. 获取时辰干支
    day_gan, hour_zhi = get_hour_ganzhi(year, month, day, hour)

    # 时干简化处理（实际需要用五鼠遁日起时法）
    hour_gan_idx = (TIAN_GAN.index(day_gan) * 2 + DI_ZHI.index(hour_zhi)) % 10
    hour_gan = TIAN_GAN[hour_gan_idx]

    # 3. 安地盘
    dipan = place_dipan(dun_type, ju)

    # 4. 安天盘
    tianpan = place_tianpan(dipan, hour_gan)

    # 5. 安八门
    bamen = place_bamen(dun_type, ju, hour_zhi)

    # 6. 安九星
    jiuxing = place_jiuxing(dun_type, ju, hour_gan)

    # 7. 安八神
    bashen = place_bashen(dun_type, ju, hour_gan)

    # 8. 计算空亡和马星
    kongwang = get_kongwang(day_gan + hour_zhi)
    mashen = get_mashen(hour_zhi)

    # 9. 组装九宫数据
    palaces = []
    for gong in range(1, 10):
        info = JIU_GONG.get(gong, {})
        palaces.append({
            "gong": gong,
            "name": info.get("name", f"宫{gong}"),
            "direction": info.get("direction", ""),
            "element": info.get("element", ""),
            "dipan": dipan.get(gong, ""),
            "tianpan": tianpan.get(gong, ""),
            "bamen": bamen.get(gong, ""),
            "jiuxing": jiuxing.get(gong, ""),
            "bashen": bashen.get(gong, ""),
            "is_kongwang": gong in kongwang,
            "is_mashen": mashen and mashen in info.get("dizhi", []),
        })

    return {
        "input": {
            "year": year, "month": month, "day": day, "hour": hour,
        },
        "dun_type": dun_type,
        "ju": ju,
        "ju_name": f"{dun_type}遁{ju}局",
        "day_gan": day_gan,
        "hour_gan": hour_gan,
        "hour_zhi": hour_zhi,
        "hour_ganzhi": hour_gan + hour_zhi,
        "palaces": palaces,
        "kongwang": kongwang,
        "mashen": mashen,
        "zhi_fu": bashen.get(1, ""),  # 值符
        "zhi_shi": bamen.get(1, ""),  # 值使
    }
