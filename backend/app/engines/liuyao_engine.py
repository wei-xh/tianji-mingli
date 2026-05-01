"""六爻排盘引擎"""
import random
from datetime import datetime
from typing import Optional
from lunar_python import Solar

# 八卦
BAGUA = {
    "乾": {"symbol": "☰", "nature": "天", "number": 1},
    "兑": {"symbol": "☱", "nature": "泽", "number": 2},
    "离": {"symbol": "☲", "nature": "火", "number": 3},
    "震": {"symbol": "☳", "nature": "雷", "number": 4},
    "巽": {"symbol": "☴", "nature": "风", "number": 5},
    "坎": {"symbol": "☵", "nature": "水", "number": 6},
    "艮": {"symbol": "☶", "nature": "山", "number": 7},
    "坤": {"symbol": "☷", "nature": "地", "number": 8},
}

# 六十四卦名
GUA_64 = {
    (1, 1): "乾为天", (1, 2): "天泽履", (1, 3): "天火同人", (1, 4): "天雷无妄",
    (1, 5): "天风姤", (1, 6): "天水讼", (1, 7): "天山遁", (1, 8): "天地否",
    (2, 1): "泽天夬", (2, 2): "兑为泽", (2, 3): "泽火革", (2, 4): "泽雷随",
    (2, 5): "泽风大过", (2, 6): "泽水困", (2, 7): "泽山咸", (2, 8): "泽地萃",
    (3, 1): "火天大有", (3, 2): "火泽睽", (3, 3): "离为火", (3, 4): "火雷噬嗑",
    (3, 5): "火风鼎", (3, 6): "火水未济", (3, 7): "火山旅", (3, 8): "火地晋",
    (4, 1): "雷天大壮", (4, 2): "雷泽归妹", (4, 3): "雷火丰", (4, 4): "震为雷",
    (4, 5): "雷风恒", (4, 6): "雷水解", (4, 7): "雷山小过", (4, 8): "雷地豫",
    (5, 1): "风天小畜", (5, 2): "风泽中孚", (5, 3): "风火家人", (5, 4): "风雷益",
    (5, 5): "巽为风", (5, 6): "风水涣", (5, 7): "风山渐", (5, 8): "风地观",
    (6, 1): "水天需", (6, 2): "水泽节", (6, 3): "水火既济", (6, 4): "水雷屯",
    (6, 5): "水风井", (6, 6): "坎为水", (6, 7): "水山蹇", (6, 8): "水地比",
    (7, 1): "山天大畜", (7, 2): "山泽损", (7, 3): "山火贲", (7, 4): "山雷颐",
    (7, 5): "山风蛊", (7, 6): "山水蒙", (7, 7): "艮为山", (7, 8): "山地剥",
    (8, 1): "地天泰", (8, 2): "地泽临", (8, 3): "地火明夷", (8, 4): "地雷复",
    (8, 5): "地风升", (8, 6): "地水师", (8, 7): "地山谦", (8, 8): "坤为地",
}

# 纳甲表 - 六爻与天干地支对应
NAJIA = {
    "乾": {"gans": ["甲", "甲", "甲", "壬", "壬", "壬"], "zhis": ["子", "寅", "辰", "午", "申", "戌"]},
    "兑": {"gans": ["丁", "丁", "丁", "丁", "丁", "丁"], "zhis": ["巳", "卯", "丑", "亥", "酉", "未"]},
    "离": {"gans": ["己", "己", "己", "己", "己", "己"], "zhis": ["卯", "丑", "亥", "酉", "未", "巳"]},
    "震": {"gans": ["庚", "庚", "庚", "庚", "庚", "庚"], "zhis": ["子", "寅", "辰", "午", "申", "戌"]},
    "巽": {"gans": ["辛", "辛", "辛", "辛", "辛", "辛"], "zhis": ["丑", "亥", "酉", "未", "巳", "卯"]},
    "坎": {"gans": ["戊", "戊", "戊", "戊", "戊", "戊"], "zhis": ["寅", "辰", "午", "申", "戌", "子"]},
    "艮": {"gans": ["丙", "丙", "丙", "丙", "丙", "丙"], "zhis": ["辰", "午", "申", "戌", "子", "寅"]},
    "坤": {"gans": ["乙", "乙", "乙", "癸", "癸", "癸"], "zhis": ["未", "巳", "卯", "丑", "亥", "酉"]},
}

# 六神
LIU_SHEN = ["青龙", "朱雀", "勾陈", "螣蛇", "白虎", "玄武"]

# 六神对应日干起始
LIU_SHEN_START = {
    "甲": 0, "乙": 0, "丙": 1, "丁": 1, "戊": 2,
    "己": 3, "庚": 4, "辛": 4, "壬": 5, "癸": 5,
}

# 五行生克
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

GAN_WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
ZHI_WX = {"子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火", "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"}


def get_gua_number(lines: list) -> tuple:
    """从六爻获取上下卦编号"""
    # lines: [初爻, 二爻, 三爻, 四爻, 五爻, 六爻]
    # 每爻: 6=老阴, 7=少阳, 8=少阴, 9=老阳
    lower = [1 if l in [7, 9] else 0 for l in lines[:3]]
    upper = [1 if l in [7, 9] else 0 for l in lines[3:]]

    # 二进制转八卦编号
    gua_map = {
        (1, 1, 1): 1,  # 乾
        (0, 0, 0): 8,  # 坤
        (1, 0, 0): 7,  # 艮
        (0, 1, 0): 6,  # 坎
        (0, 0, 1): 5,  # 巽
        (1, 1, 0): 4,  # 震
        (0, 1, 1): 3,  # 离
        (1, 0, 1): 2,  # 兑
    }

    lower_num = gua_map.get(tuple(lower), 1)
    upper_num = gua_map.get(tuple(upper), 1)

    return upper_num, lower_num


def get_bagua_name(num: int) -> str:
    """获取八卦名"""
    names = {1: "乾", 2: "兑", 3: "离", 4: "震", 5: "巽", 6: "坎", 7: "艮", 8: "坤"}
    return names.get(num, "乾")


def time_to_gua(year: int, month: int, day: int, hour: int) -> list:
    """
    时间起卦法（梅花易数）
    上卦 = (年+月+日) % 8
    下卦 = (年+月+日+时) % 8
    动爻 = (年+月+日+时) % 6
    """
    total = year + month + day
    upper = total % 8
    if upper == 0:
        upper = 8
    lower = (total + hour) % 8
    if lower == 0:
        lower = 8
    dong_yao = (total + hour) % 6
    if dong_yao == 0:
        dong_yao = 6

    # 生成六爻 (7=少阳, 8=少阴)
    lines = []
    for i in range(1, 7):
        if i <= 3:
            # 下卦
            gua_num = lower
        else:
            gua_num = upper

        # 根据卦数确定爻的阴阳
        gua_binary = {
            1: (1, 1, 1), 2: (1, 0, 1), 3: (0, 1, 0), 4: (1, 1, 0),
            5: (0, 0, 1), 6: (0, 1, 0), 7: (1, 0, 0), 8: (0, 0, 0),
        }
        binary = gua_binary.get(gua_num, (1, 1, 1))
        idx = (i - 1) % 3
        is_yang = binary[idx]

        if i == dong_yao:
            lines.append(9 if is_yang else 6)  # 老阳/老阴（动爻）
        else:
            lines.append(7 if is_yang else 8)

    return lines


def calculate_bian_gua(lines: list) -> list:
    """计算变卦：动爻变"""
    bian = []
    for l in lines:
        if l == 9:
            bian.append(8)  # 老阳变少阴
        elif l == 6:
            bian.append(7)  # 老阴变少阳
        else:
            bian.append(l)
    return bian


def get_dong_yao(lines: list) -> list:
    """获取动爻位置"""
    return [i + 1 for i, l in enumerate(lines) if l in [6, 9]]


def get_shi_yao(upper_num: int, lower_num: int, dong_yao: list) -> tuple:
    """
    安世应
    世爻和应爻的位置
    """
    # 简化算法：根据卦名确定世爻
    # 一世卦: 世在初爻, 二世卦: 世在二爻...
    # 八纯卦: 世在六爻
    gua_key = (upper_num, lower_num)

    # 八纯卦
    if upper_num == lower_num:
        return 6, 3

    # 游魂卦和归魂卦
    pure = upper_num
    diff = (lower_num - upper_num + 8) % 8

    if diff == 1:
        return 1, 4  # 一世卦
    elif diff == 2:
        return 2, 5  # 二世卦
    elif diff == 3:
        return 3, 6  # 三世卦
    elif diff == 4:
        return 4, 1  # 四世卦
    elif diff == 5:
        return 5, 2  # 五世卦
    elif diff == 6:
        return 4, 1  # 游魂卦
    elif diff == 7:
        return 3, 6  # 归魂卦
    else:
        return 6, 3


def get_qin(gan_wx: str, yao_wx: str) -> str:
    """确定六亲"""
    if gan_wx == yao_wx:
        return "兄弟"
    if SHENG.get(yao_wx) == gan_wx:
        return "父母"
    if SHENG.get(gan_wx) == yao_wx:
        return "子孙"
    if KE.get(gan_wx) == yao_wx:
        return "妻财"
    if KE.get(yao_wx) == gan_wx:
        return "官鬼"
    return ""


def calculate_liuyao(
    year: int, month: int, day: int, hour: int,
    method: str = "time",  # time=时间起卦, manual=手动
    manual_lines: list = None,
) -> dict:
    """
    六爻排盘

    Args:
        year, month, day, hour: 起卦时间
        method: 起卦方法
        manual_lines: 手动摇卦结果 (method=manual时使用)
    """
    # 1. 起卦
    if method == "manual" and manual_lines:
        lines = manual_lines
    else:
        lines = time_to_gua(year, month, day, hour)

    # 2. 获取上下卦
    upper_num, lower_num = get_gua_number(lines)
    upper_name = get_bagua_name(upper_num)
    lower_name = get_bagua_name(lower_num)

    # 3. 卦名
    gua_name = GUA_64.get((upper_num, lower_num), "未知卦")

    # 4. 变卦
    bian_lines = calculate_bian_gua(lines)
    bian_upper, bian_lower = get_gua_number(bian_lines)
    bian_name = GUA_64.get((bian_upper, bian_lower), "未知卦")

    # 5. 动爻
    dong_yao = get_dong_yao(lines)

    # 6. 世应
    shi, ying = get_shi_yao(upper_num, lower_num, dong_yao)

    # 7. 纳甲
    upper_najia = NAJIA.get(upper_name, NAJIA["乾"])
    lower_najia = NAJIA.get(lower_name, NAJIA["乾"])

    # 8. 组装六爻数据
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()
    day_gan_zhi = lunar.getDayInGanZhi()
    day_gan = lunar.getDayGan()

    yao_list = []
    for i in range(6):
        if i < 3:
            gua_name_i = lower_name
            najia = lower_najia
            yao_idx = i
        else:
            gua_name_i = upper_name
            najia = upper_najia
            yao_idx = i

        gan = najia["gans"][yao_idx]
        zhi = najia["zhis"][yao_idx]
        gan_wx = GAN_WX.get(gan, "")
        zhi_wx = ZHI_WX.get(zhi, "")
        qin = get_qin(GAN_WX.get(day_gan, ""), zhi_wx)

        is_yang = lines[i] in [7, 9]
        is_dong = i + 1 in dong_yao

        yao_list.append({
            "position": i + 1,
            "name": ["初爻", "二爻", "三爻", "四爻", "五爻", "六爻"][i],
            "yinyang": "阳" if is_yang else "阴",
            "symbol": "—" if is_yang else "- -",
            "is_dong": is_dong,
            "gan": gan,
            "zhi": zhi,
            "gan_wx": gan_wx,
            "zhi_wx": zhi_wx,
            "qin": qin,
            "is_shi": i + 1 == shi,
            "is_ying": i + 1 == ying,
            "liu_shen": "",
        })

    # 9. 安六神
    shen_start = LIU_SHEN_START.get(day_gan, 0)
    for i, yao in enumerate(yao_list):
        yao["liu_shen"] = LIU_SHEN[(shen_start + i) % 6]

    return {
        "input": {
            "year": year, "month": month, "day": day, "hour": hour,
            "method": method,
        },
        "gua": {
            "name": gua_name,
            "upper": {"name": upper_name, "symbol": BAGUA[upper_name]["symbol"], "nature": BAGUA[upper_name]["nature"]},
            "lower": {"name": lower_name, "symbol": BAGUA[lower_name]["symbol"], "nature": BAGUA[lower_name]["nature"]},
        },
        "bian_gua": {
            "name": bian_name,
            "upper": {"name": get_bagua_name(bian_upper), "symbol": BAGUA[get_bagua_name(bian_upper)]["symbol"]},
            "lower": {"name": get_bagua_name(bian_lower), "symbol": BAGUA[get_bagua_name(bian_lower)]["symbol"]},
        },
        "lines": lines,
        "bian_lines": bian_lines,
        "dong_yao": dong_yao,
        "shi_yao": shi,
        "ying_yao": ying,
        "yao_list": yao_list,
        "day_gan_zhi": day_gan_zhi,
        "day_gan": day_gan,
    }
