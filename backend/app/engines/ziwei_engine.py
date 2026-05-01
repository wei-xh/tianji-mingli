"""紫微斗数排盘引擎 - 完整重写"""
from lunar_python import Solar, Lunar

# 十二宫名称
PALACES = ["命宫", "兄弟", "夫妻", "子女", "财帛", "疾厄", "迁移", "交友", "事业", "田宅", "福德", "父母"]

# 十二地支
DIZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 十天干
TIANGAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

# 纳音五行表 (干支序号 -> 五行)
# 干支序号 = 天干索引 * 12 + 地支索引, 只有当 (地支索引 - 天干索引) % 2 == 0 时有效
NAYIN_WUXING = {
    0: "金", 1: "金",   # 甲子乙丑 海中金
    2: "火", 3: "火",   # 丙寅丁卯 炉中火
    4: "木", 5: "木",   # 戊辰己巳 大林木
    6: "土", 7: "土",   # 庚午辛未 路旁土
    8: "金", 9: "金",   # 壬申癸酉 剑锋金
    10: "火", 11: "火", # 甲戌乙亥 山头火
    12: "水", 13: "水", # 丙子丁丑 涧下水
    14: "土", 15: "土", # 戊寅己卯 城头土
    16: "金", 17: "金", # 庚辰辛巳 白蜡金
    18: "木", 19: "木", # 壬午癸未 杨柳木
    20: "水", 21: "水", # 甲申乙酉 泉中水
    22: "土", 23: "土", # 丙戌丁亥 屋上土
    24: "火", 25: "火", # 戊子己丑 霹雳火
    26: "木", 27: "木", # 庚寅辛卯 松柏木
    28: "水", 29: "水", # 壬辰癸巳 长流水
    30: "金", 31: "金", # 甲午乙未 砂中金
    32: "火", 33: "火", # 丙申丁酉 山下火
    34: "木", 35: "木", # 戊戌己亥 平地木
    36: "土", 37: "土", # 庚子辛丑 壁上土
    38: "金", 39: "金", # 壬寅癸卯 金箔金
    40: "火", 41: "火", # 甲辰乙巳 覆灯火
    42: "水", 43: "水", # 丙午丁未 天河水
    44: "土", 45: "土", # 戊申己酉 大驿土
    46: "金", 47: "金", # 庚戌辛亥 钗钏金
    48: "木", 49: "木", # 壬子癸丑 桑柘木
    50: "水", 51: "水", # 甲寅乙卯 大溪水
    52: "土", 53: "土", # 丙辰丁巳 砂中土
    54: "火", 55: "火", # 戊午己未 天上火
    56: "木", 57: "木", # 庚申辛酉 石榴木
    58: "水", 59: "水", # 壬戌癸亥 大海水
}

# 五行 -> 局数
WUXING_JU = {"水": 2, "木": 3, "金": 4, "土": 5, "火": 6}

# 星曜亮度
BRIGHTNESS = {
    "紫微": {"子": "旺", "丑": "庙", "寅": "庙", "卯": "旺", "辰": "旺", "巳": "旺", "午": "旺", "未": "庙", "申": "庙", "酉": "旺", "戌": "旺", "亥": "旺"},
    "天机": {"子": "庙", "丑": "陷", "寅": "庙", "卯": "旺", "辰": "庙", "巳": "平", "午": "庙", "未": "陷", "申": "庙", "酉": "旺", "戌": "庙", "亥": "平"},
    "太阳": {"子": "陷", "丑": "平", "寅": "旺", "卯": "庙", "辰": "旺", "巳": "庙", "午": "庙", "未": "旺", "申": "平", "酉": "陷", "戌": "平", "亥": "陷"},
    "武曲": {"子": "旺", "丑": "庙", "寅": "平", "卯": "陷", "辰": "庙", "巳": "平", "午": "旺", "未": "庙", "申": "平", "酉": "庙", "戌": "庙", "亥": "平"},
    "天同": {"子": "庙", "丑": "陷", "寅": "平", "卯": "庙", "辰": "平", "巳": "陷", "午": "陷", "未": "平", "申": "庙", "酉": "平", "戌": "陷", "亥": "庙"},
    "廉贞": {"子": "平", "丑": "庙", "寅": "庙", "卯": "旺", "辰": "庙", "巳": "平", "午": "平", "未": "庙", "申": "庙", "酉": "旺", "戌": "庙", "亥": "平"},
    "天府": {"子": "庙", "丑": "庙", "寅": "庙", "卯": "旺", "辰": "庙", "巳": "旺", "午": "庙", "未": "庙", "申": "庙", "酉": "旺", "戌": "庙", "亥": "旺"},
    "太阴": {"子": "庙", "丑": "旺", "寅": "平", "卯": "陷", "辰": "平", "巳": "陷", "午": "陷", "未": "平", "申": "陷", "酉": "平", "戌": "旺", "亥": "庙"},
    "贪狼": {"子": "旺", "丑": "庙", "寅": "平", "卯": "庙", "辰": "旺", "巳": "平", "午": "旺", "未": "庙", "申": "平", "酉": "庙", "戌": "旺", "亥": "平"},
    "巨门": {"子": "旺", "丑": "庙", "寅": "平", "卯": "陷", "辰": "庙", "巳": "旺", "午": "旺", "未": "庙", "申": "平", "酉": "陷", "戌": "庙", "亥": "旺"},
    "天相": {"子": "庙", "丑": "庙", "寅": "庙", "卯": "旺", "辰": "庙", "巳": "旺", "午": "庙", "未": "庙", "申": "庙", "酉": "旺", "戌": "庙", "亥": "旺"},
    "天梁": {"子": "庙", "丑": "旺", "寅": "庙", "卯": "旺", "辰": "庙", "巳": "平", "午": "庙", "未": "旺", "申": "庙", "酉": "旺", "戌": "庙", "亥": "平"},
    "七杀": {"子": "平", "丑": "庙", "寅": "平", "卯": "平", "辰": "庙", "巳": "平", "午": "平", "未": "庙", "申": "平", "酉": "平", "戌": "庙", "亥": "平"},
    "破军": {"子": "庙", "丑": "平", "寅": "旺", "卯": "平", "辰": "庙", "巳": "平", "午": "庙", "未": "平", "申": "旺", "酉": "平", "戌": "庙", "亥": "旺"},
}

# 四化表: 天干 -> (化禄, 化权, 化科, 化忌) 的星名
SIHUA_TABLE = {
    "甲": ("廉贞", "破军", "武曲", "太阳"),
    "乙": ("天机", "天梁", "紫微", "太阴"),
    "丙": ("天同", "天机", "文昌", "廉贞"),
    "丁": ("太阴", "天同", "天机", "巨门"),
    "戊": ("贪狼", "太阴", "右弼", "天机"),
    "己": ("武曲", "贪狼", "天梁", "文曲"),
    "庚": ("太阳", "武曲", "太阴", "天同"),
    "辛": ("巨门", "太阳", "文曲", "文昌"),
    "壬": ("天梁", "紫微", "左辅", "武曲"),
    "癸": ("破军", "巨门", "太阴", "贪狼"),
}

# 辅星名称
AUX_NAMES = ["文昌", "文曲", "左辅", "右弼", "天魁", "天钺", "禄存", "擎羊", "陀罗"]


# ============================================================
#  宫位计算
# ============================================================

def get_ming_gong_pos(lunar_month: int, hour_zhi_idx: int) -> int:
    """
    安命宫: 寅宫起正月, 顺数至生月, 再逆数至生时
    公式: (寅 + 月 - 1 - 时辰索引) % 12
    """
    return (2 + lunar_month - 1 - hour_zhi_idx) % 12


def get_shen_gong_pos(lunar_month: int, hour_zhi_idx: int) -> int:
    """
    安身宫: 寅宫起正月, 顺数至生月, 再顺数至生时
    公式: (寅 + 月 - 1 + 时辰索引) % 12
    """
    return (2 + lunar_month - 1 + hour_zhi_idx) % 12


# ============================================================
#  五行局
# ============================================================

def get_ming_gong_stem(year_stem_idx: int, ming_pos: int) -> int:
    """
    安命宫天干: 用五虎遁法
    寅宫天干 = (年干 * 2) % 10
    命宫天干 = (寅宫天干 + 命宫地支 - 寅) % 10
    合并: (年干 * 2 + 命宫地支) % 10
    """
    return (year_stem_idx * 2 + ming_pos) % 10


def get_wu_xing_ju(ming_stem_idx: int, ming_pos: int) -> tuple:
    """
    五行局: 通过命宫干支的纳音五行确定
    返回 (五行名, 局数)
    """
    # 干支序号: 60甲子中的序号
    gz_idx = (ming_stem_idx * 12 + ming_pos) % 60
    wuxing = NAYIN_WUXING.get(gz_idx, "水")
    ju = WUXING_JU.get(wuxing, 2)
    return (wuxing, ju)


# ============================================================
#  紫微星定位
# ============================================================

def get_ziwei_position(ju_number: int, lunar_day: int) -> int:
    """
    安紫微星: 公式 position = (D + N - 2) // N
    其中 D = 农历日, N = 五行局数
    然后从寅宫(2)起算
    """
    pos = (2 + (lunar_day + ju_number - 2) // ju_number) % 12
    return pos


# ============================================================
#  紫微星系 (6颗主星)
# ============================================================

def place_ziwei_system(ziwei_pos: int) -> dict:
    """
    安紫微星系: 紫微、天机、太阳、武曲、天同、廉贞
    相对于紫微位置的偏移: [0, -1, -2, -3, -4, -6]
    """
    offsets = [0, -1, -2, -3, -4, -6]
    names = ["紫微", "天机", "太阳", "武曲", "天同", "廉贞"]
    return {name: (ziwei_pos + off) % 12 for name, off in zip(names, offsets)}


# ============================================================
#  天府星系 (8颗主星)
# ============================================================

def place_tianfu_system(ziwei_pos: int) -> dict:
    """
    安天府星系: 天府与紫微以寅申线对称
    天府位置 = (4 - ziwei_pos) % 12
    其余星从天府顺行排列
    """
    tianfu_pos = (4 - ziwei_pos) % 12
    offsets = [0, 1, 2, 3, 4, 5, 6, 8]
    names = ["天府", "太阴", "贪狼", "巨门", "天相", "天梁", "七杀", "破军"]
    return {name: (tianfu_pos + off) % 12 for name, off in zip(names, offsets)}


# ============================================================
#  辅星 (用年干, 非日干)
# ============================================================

def place_aux_stars(year_gan_idx: int, lunar_month: int, hour_zhi_idx: int) -> dict:
    """
    安辅星: 文昌文曲用时辰, 左辅右弼用月份, 天魁天钺禄存擎羊陀罗用年干
    """
    stars = {}

    # 文昌: 辰宫起子时, 逆数至生时
    stars["文昌"] = (10 - hour_zhi_idx) % 12

    # 文曲: 辰宫起子时, 顺数至生时
    stars["文曲"] = (4 + hour_zhi_idx) % 12

    # 左辅: 辰宫起正月, 顺数至生月
    stars["左辅"] = (2 + lunar_month) % 12

    # 右弼: 戌宫起正月, 逆数至生月
    stars["右弼"] = (12 - lunar_month) % 12

    # 天魁、天钺: 年干
    tian_kui_map = [1, 0, 11, 1, 11, 0, 7, 7, 3, 3]
    tian_yue_map = [7, 6, 5, 7, 5, 6, 1, 1, 11, 11]
    stars["天魁"] = tian_kui_map[year_gan_idx]
    stars["天钺"] = tian_yue_map[year_gan_idx]

    # 禄存: 年干
    lu_cun_map = [2, 3, 5, 6, 5, 6, 8, 9, 11, 0]
    stars["禄存"] = lu_cun_map[year_gan_idx]

    # 擎羊: 禄存后一位; 陀罗: 禄存前一位
    stars["擎羊"] = (stars["禄存"] + 1) % 12
    stars["陀罗"] = (stars["禄存"] - 1 + 12) % 12

    return stars


# ============================================================
#  四化
# ============================================================

def apply_si_hua(year_gan_idx: int, all_main_stars: dict, aux_stars: dict) -> dict:
    """
    安四化: 根据年干确定化禄、化权、化科、化忌所在宫位
    四化可能涉及主星 (紫微系/天府系) 或辅星 (文昌/文曲/左辅/右弼)
    返回 {star_name: {"type": "化禄/化权/化科/化忌", "position": pos}}
    """
    year_gan = TIANGAN[year_gan_idx]
    hua_lu, hua_quan, hua_ke, hua_ji = SIHUA_TABLE[year_gan]
    all_stars = {**all_main_stars, **aux_stars}
    result = {}
    for star_name, hua_type in [(hua_lu, "化禄"), (hua_quan, "化权"), (hua_ke, "化科"), (hua_ji, "化忌")]:
        pos = all_stars.get(star_name)
        if pos is None:
            continue
        result[star_name] = {"type": hua_type, "position": pos}
    return result


# ============================================================
#  大运
# ============================================================

def calc_da_yun(
    ming_pos: int, ju_number: int, year_stem_idx: int, gender: int, birth_year: int
) -> list:
    """
    计算大运 (每10年一运)
    阳男阴女顺行, 阴男阳女逆行
    起运年龄 = 局数 (顺行) 或 局数 - 1 (逆行)
    """
    is_yang = year_stem_idx % 2 == 0  # 甲丙戊庚壬为阳
    is_shunxing = (is_yang and gender == 1) or (not is_yang and gender == 0)
    start_age = ju_number if is_shunxing else ju_number - 1

    da_yun_list = []
    for i in range(12):  # 最多排12个大运
        if is_shunxing:
            pos = (ming_pos + i) % 12
        else:
            pos = (ming_pos - i + 12) % 12

        age_start = start_age + i * 10
        age_end = age_start + 9
        year_start = birth_year + age_start
        year_end = birth_year + age_end

        da_yun_list.append({
            "index": i + 1,
            "palace_name": PALACES[pos],
            "dizhi": DIZHI[pos],
            "position": pos,
            "age_start": age_start,
            "age_end": age_end,
            "year_start": year_start,
            "year_end": year_end,
        })

    return da_yun_list


# ============================================================
#  流年 / 流月 / 流日 / 流时
# ============================================================

def calc_liu_nian(year_zhi_idx: int) -> dict:
    """流年宫位 = 年支在盘中的位置"""
    return {
        "position": year_zhi_idx,
        "dizhi": DIZHI[year_zhi_idx],
    }


def calc_liu_yue(year_zhi_idx: int, lunar_month: int) -> dict:
    """流月: 从流年宫起正月, 顺数至生月"""
    pos = (year_zhi_idx + lunar_month - 1) % 12
    return {
        "position": pos,
        "dizhi": DIZHI[pos],
    }


def calc_liu_ri(day_zhi_idx: int) -> dict:
    """流日: 从日支所在宫位起子时, 那么日支本身就是当日的流日宫"""
    return {
        "position": day_zhi_idx,
        "dizhi": DIZHI[day_zhi_idx],
    }


def calc_liu_shi(day_zhi_idx: int, hour_zhi_idx: int) -> dict:
    """流时: 从流日宫起子时, 顺数至生时"""
    pos = (day_zhi_idx + hour_zhi_idx) % 12
    return {
        "position": pos,
        "dizhi": DIZHI[pos],
    }


# ============================================================
#  十二宫排列
# ============================================================

def get_twelve_palaces(ming_pos: int) -> list:
    """确定十二宫位置: 从命宫起, 逆时针排列"""
    palaces = []
    for i in range(12):
        pos = (ming_pos + i) % 12
        palaces.append({
            "name": PALACES[i],
            "position": pos,
            "dizhi": DIZHI[pos],
        })
    return palaces


# ============================================================
#  主排盘函数
# ============================================================

def lunar_to_solar(year: int, month: int, day: int) -> tuple:
    """农历转公历"""
    lunar = Lunar.fromYmd(year, month, day)
    solar = lunar.getSolar()
    return solar.getYear(), solar.getMonth(), solar.getDay()


def calculate_ziwei(
    year: int, month: int, day: int, hour: int,
    gender: int = 1, is_lunar: bool = False,
) -> dict:
    """
    紫微斗数排盘

    Args:
        year, month, day, hour: 出生时间 (公历或农历)
        gender: 1=男 0=女
        is_lunar: 是否为农历输入

    Returns:
        完整命盘数据字典
    """
    # 农历转公历
    if is_lunar:
        year, month, day = lunar_to_solar(year, month, day)

    # ---------- 获取农历信息 ----------
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()
    lunar_year = lunar.getYear()
    lunar_month = lunar.getMonth()
    lunar_day = lunar.getDay()
    year_gan = lunar.getYearGan()
    year_zhi = lunar.getYearZhi()
    year_gan_idx = TIANGAN.index(year_gan)
    year_zhi_idx = DIZHI.index(year_zhi)
    month_gan = lunar.getMonthGan()
    month_zhi = lunar.getMonthZhi()
    day_gan = lunar.getDayGan()
    day_zhi = lunar.getDayZhi()
    day_gan_idx = TIANGAN.index(day_gan)
    day_zhi_idx = DIZHI.index(day_zhi)
    hour_gan = lunar.getTimeGan()
    hour_zhi = lunar.getTimeZhi()
    hour_zhi_idx = DIZHI.index(hour_zhi)

    # 处理闰月 (取绝对值, 闰月前半月归前月, 后半月归后月)
    abs_month = abs(lunar_month)

    # ---------- 1. 安命宫、身宫 ----------
    ming_pos = get_ming_gong_pos(abs_month, hour_zhi_idx)
    shen_pos = get_shen_gong_pos(abs_month, hour_zhi_idx)

    # ---------- 2. 五行局 ----------
    ming_stem_idx = get_ming_gong_stem(year_gan_idx, ming_pos)
    wuxing, ju_number = get_wu_xing_ju(ming_stem_idx, ming_pos)
    ming_stem = TIANGAN[ming_stem_idx]

    # ---------- 3. 安紫微星 ----------
    ziwei_pos = get_ziwei_position(ju_number, lunar_day)

    # ---------- 4. 安紫微星系 (6颗) ----------
    ziwei_stars = place_ziwei_system(ziwei_pos)

    # ---------- 5. 安天府星系 (8颗) ----------
    tianfu_stars = place_tianfu_system(ziwei_pos)

    # ---------- 6. 合并主星 ----------
    all_main_stars = {**ziwei_stars, **tianfu_stars}

    # ---------- 7. 安辅星 (用年干) ----------
    aux_stars = place_aux_stars(year_gan_idx, abs_month, hour_zhi_idx)

    # ---------- 8. 四化 ----------
    si_hua = apply_si_hua(year_gan_idx, all_main_stars, aux_stars)

    # ---------- 9. 排十二宫 ----------
    palaces = get_twelve_palaces(ming_pos)

    # ---------- 10. 组装每个宫位的星曜 ----------
    palace_stars = {}
    for p in palaces:
        pos = p["position"]
        stars_in_palace = []
        # 主星
        for star_name, star_pos in all_main_stars.items():
            if star_pos == pos:
                brightness = BRIGHTNESS.get(star_name, {}).get(DIZHI[pos], "")
                stars_in_palace.append({
                    "name": star_name,
                    "type": "主星",
                    "brightness": brightness,
                })
        # 辅星
        for star_name, star_pos in aux_stars.items():
            if star_pos == pos:
                stars_in_palace.append({
                    "name": star_name,
                    "type": "辅星",
                    "brightness": "",
                })
        # 四化标记
        for star_name, hua_info in si_hua.items():
            if hua_info["position"] == pos:
                for s in stars_in_palace:
                    if s["name"] == star_name:
                        s["sihua"] = hua_info["type"]
                        break
        palace_stars[p["name"]] = stars_in_palace

    # ---------- 11. 大运 ----------
    da_yun = calc_da_yun(ming_pos, ju_number, year_gan_idx, gender, lunar_year)

    # 给每个大运补充星曜信息
    for dy in da_yun:
        pos = dy["position"]
        dy["stars"] = []
        for star_name, star_pos in all_main_stars.items():
            if star_pos == pos:
                dy["stars"].append(star_name)
        for star_name, star_pos in aux_stars.items():
            if star_pos == pos:
                dy["stars"].append(star_name)

    # ---------- 12. 流年 / 流月 / 流日 / 流时 ----------
    liu_nian = calc_liu_nian(year_zhi_idx)
    # 流年星曜
    ln_pos = liu_nian["position"]
    liu_nian["stars"] = []
    for star_name, star_pos in all_main_stars.items():
        if star_pos == ln_pos:
            liu_nian["stars"].append(star_name)

    liu_yue = calc_liu_yue(year_zhi_idx, abs_month)
    liu_ri = calc_liu_ri(day_zhi_idx)
    liu_shi = calc_liu_shi(day_zhi_idx, hour_zhi_idx)

    # ---------- 组装结果 ----------
    return {
        "input": {
            "year": year, "month": month, "day": day, "hour": hour,
            "gender": "男" if gender == 1 else "女",
        },
        "lunar": {
            "year": lunar_year,
            "month": lunar_month,
            "day": lunar_day,
            "year_gan_zhi": f"{year_gan}{year_zhi}",
            "month_gan_zhi": f"{month_gan}{month_zhi}",
            "day_gan_zhi": f"{day_gan}{day_zhi}",
            "hour_gan_zhi": f"{hour_gan}{hour_zhi}",
        },
        "ming_gong": {
            "position": ming_pos,
            "dizhi": DIZHI[ming_pos],
            "tiangan": ming_stem,
            "gan_zhi": f"{ming_stem}{DIZHI[ming_pos]}",
        },
        "shen_gong": {
            "position": shen_pos,
            "dizhi": DIZHI[shen_pos],
        },
        "wu_xing_ju": {
            "wu_xing": wuxing,
            "ju_number": ju_number,
            "name": f"{wuxing}{ju_number}局",
        },
        "palaces": palaces,
        "main_stars": {k: {"position": v, "dizhi": DIZHI[v]} for k, v in all_main_stars.items()},
        "aux_stars": {k: {"position": v, "dizhi": DIZHI[v]} for k, v in aux_stars.items()},
        "si_hua": si_hua,
        "palace_stars": palace_stars,
        "da_yun": da_yun,
        "liu_nian": liu_nian,
        "liu_yue": liu_yue,
        "liu_ri": liu_ri,
        "liu_shi": liu_shi,
        "year_gan": year_gan,
        "year_zhi": year_zhi,
        "day_gan": day_gan,
        "day_zhi": day_zhi,
    }
