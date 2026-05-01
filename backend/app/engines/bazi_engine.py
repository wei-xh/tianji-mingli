"""八字排盘引擎 - 基于 lunar_python + 真太阳时修正"""
from datetime import datetime
from typing import Optional
from lunar_python import Lunar, Solar

from .solar_time import get_true_solar_time, CITIES

# 天干五行映射
GAN_WU_XING = {
    "甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
    "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水",
}

# 地支五行映射
ZHI_WU_XING = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
    "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水",
}

# 地支藏干
ZHI_CANG_GAN = {
    "子": ["癸"], "丑": ["己", "癸", "辛"], "寅": ["甲", "丙", "戊"],
    "卯": ["乙"], "辰": ["戊", "乙", "癸"], "巳": ["丙", "庚", "戊"],
    "午": ["丁", "己"], "未": ["己", "丁", "乙"], "申": ["庚", "壬", "戊"],
    "酉": ["辛"], "戌": ["戊", "辛", "丁"], "亥": ["壬", "甲"],
}

# 十神表 (日干 → 其他干)
SHI_SHEN_MAP = {
    ("木", "木"): "比肩", ("木", "木"): "比肩",
    "甲甲": "比肩", "甲乙": "劫财", "甲丙": "食神", "甲丁": "伤官",
    "甲戊": "偏财", "甲己": "正财", "甲庚": "七杀", "甲辛": "正官",
    "甲壬": "偏印", "甲癸": "正印",
    "乙甲": "劫财", "乙乙": "比肩", "乙丙": "伤官", "乙丁": "食神",
    "乙戊": "正财", "乙己": "偏财", "乙庚": "正官", "乙辛": "七杀",
    "乙壬": "正印", "乙癸": "偏印",
    "丙甲": "偏印", "丙乙": "正印", "丙丙": "比肩", "丙丁": "劫财",
    "丙戊": "食神", "丙己": "伤官", "丙庚": "偏财", "丙辛": "正财",
    "丙壬": "七杀", "丙癸": "正官",
    "丁甲": "正印", "丁乙": "偏印", "丁丙": "劫财", "丁丁": "比肩",
    "丁戊": "伤官", "丁己": "食神", "丁庚": "正财", "丁辛": "偏财",
    "丁壬": "正官", "丁癸": "七杀",
    "戊甲": "七杀", "戊乙": "正官", "戊丙": "偏印", "戊丁": "正印",
    "戊戊": "比肩", "戊己": "劫财", "戊庚": "食神", "戊辛": "伤官",
    "戊壬": "偏财", "戊癸": "正财",
    "己甲": "正官", "己乙": "七杀", "己丙": "正印", "己丁": "偏印",
    "己戊": "劫财", "己己": "比肩", "己庚": "伤官", "己辛": "食神",
    "己壬": "正财", "己癸": "偏财",
    "庚甲": "偏财", "庚乙": "正财", "庚丙": "七杀", "庚丁": "正官",
    "庚戊": "偏印", "庚己": "正印", "庚庚": "比肩", "庚辛": "劫财",
    "庚壬": "食神", "庚癸": "伤官",
    "辛甲": "正财", "辛乙": "偏财", "辛丙": "正官", "辛丁": "七杀",
    "辛戊": "正印", "辛己": "偏印", "辛庚": "劫财", "辛辛": "比肩",
    "辛壬": "伤官", "辛癸": "食神",
    "壬甲": "食神", "壬乙": "伤官", "壬丙": "偏财", "壬丁": "正财",
    "壬戊": "七杀", "壬己": "正官", "壬庚": "偏印", "壬辛": "正印",
    "壬壬": "比肩", "壬癸": "劫财",
    "癸甲": "伤官", "癸乙": "食神", "癸丙": "正财", "癸丁": "偏财",
    "癸戊": "正官", "癸己": "七杀", "癸庚": "正印", "癸辛": "偏印",
    "癸壬": "劫财", "癸癸": "比肩",
}


def get_shi_shen(ri_gan: str, other_gan: str) -> str:
    """计算十神"""
    key = ri_gan + other_gan
    return SHI_SHEN_MAP.get(key, "未知")


def lunar_to_solar(year: int, month: int, day: int) -> tuple:
    """农历转阳历 (返回 year, month, day)"""
    try:
        lunar = Lunar.fromYmd(year, month, day)
        solar = lunar.getSolar()
        return solar.getYear(), solar.getMonth(), solar.getDay()
    except Exception as e:
        raise ValueError(f"无效的农历日期: {year}年{month}月{day}日 ({e})")


def calculate_bazi(
    year: int, month: int, day: int, hour: int, minute: int = 0,
    longitude: Optional[float] = None,
    city: Optional[str] = None,
    gender: int = 1,  # 1=男, 0=女
    is_lunar: bool = False,  # 是否为农历输入
) -> dict:
    """
    计算八字排盘

    Args:
        year, month, day, hour, minute: 出生时间(北京时间)
        longitude/city: 出生地点(用于真太阳时修正)
        gender: 性别 1=男 0=女
        is_lunar: 输入是否为农历

    Returns:
        完整八字排盘数据
    """
    # 0. 农历转阳历
    if is_lunar:
        year, month, day = lunar_to_solar(year, month, day)

    # 1. 真太阳时修正
    dt = datetime(year, month, day, hour, minute)
    if longitude is not None or city is not None:
        true_time = get_true_solar_time(dt, longitude, city)
    else:
        true_time = dt

    # 2. 用真太阳时排盘
    solar = Solar.fromYmdHms(
        true_time.year, true_time.month, true_time.day,
        true_time.hour, true_time.minute, true_time.second
    )
    lunar = solar.getLunar()
    eight_char = lunar.getEightChar()

    # 3. 四柱
    year_gan = eight_char.getYearGan()
    year_zhi = eight_char.getYearZhi()
    month_gan = eight_char.getMonthGan()
    month_zhi = eight_char.getMonthZhi()
    day_gan = eight_char.getDayGan()
    day_zhi = eight_char.getDayZhi()
    hour_gan = eight_char.getTimeGan()
    hour_zhi = eight_char.getTimeZhi()

    ri_gan = day_gan  # 日干为命主

    # 4. 十神
    shi_shen = {
        "year": get_shi_shen(ri_gan, year_gan),
        "month": get_shi_shen(ri_gan, month_gan),
        "day": "日主",
        "hour": get_shi_shen(ri_gan, hour_gan),
    }

    # 5. 五行统计
    all_gan = [year_gan, month_gan, day_gan, hour_gan]
    all_zhi = [year_zhi, month_zhi, day_zhi, hour_zhi]
    wu_xing_count = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
    for g in all_gan:
        wu_xing_count[GAN_WU_XING[g]] += 1
    for z in all_zhi:
        wu_xing_count[ZHI_WU_XING[z]] += 1

    # 6. 藏干
    cang_gan = {
        "year": ZHI_CANG_GAN[year_zhi],
        "month": ZHI_CANG_GAN[month_zhi],
        "day": ZHI_CANG_GAN[day_zhi],
        "hour": ZHI_CANG_GAN[hour_zhi],
    }

    # 7. 纳音
    na_yin = {
        "year": lunar.getYearNaYin(),
        "month": lunar.getMonthNaYin(),
        "day": lunar.getDayNaYin(),
        "hour": lunar.getTimeNaYin(),
    }

    # 8. 大运计算
    da_yun = calculate_da_yun(
        year_gan, year_zhi, month_gan, month_zhi,
        gender, eight_char
    )

    # 9. 神煞
    shen_sha = calculate_shen_sha(all_gan, all_zhi, ri_gan)

    return {
        "input": {
            "birth_time": f"{year}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}",
            "true_solar_time": true_time.strftime("%Y-%m-%d %H:%M:%S"),
            "city": city,
            "longitude": longitude,
            "gender": "男" if gender == 1 else "女",
        },
        "si_zhu": {
            "year": {"gan": year_gan, "zhi": year_zhi, "gan_wx": GAN_WU_XING[year_gan], "zhi_wx": ZHI_WU_XING[year_zhi]},
            "month": {"gan": month_gan, "zhi": month_zhi, "gan_wx": GAN_WU_XING[month_gan], "zhi_wx": ZHI_WU_XING[month_zhi]},
            "day": {"gan": day_gan, "zhi": day_zhi, "gan_wx": GAN_WU_XING[day_gan], "zhi_wx": ZHI_WU_XING[day_zhi]},
            "hour": {"gan": hour_gan, "zhi": hour_zhi, "gan_wx": GAN_WU_XING[hour_gan], "zhi_wx": ZHI_WU_XING[hour_zhi]},
        },
        "shi_shen": shi_shen,
        "cang_gan": cang_gan,
        "na_yin": na_yin,
        "wu_xing": wu_xing_count,
        "ri_zhu": f"{day_gan}{day_zhi}",
        "da_yun": da_yun,
        "shen_sha": shen_sha,
    }


def calculate_da_yun(year_gan, year_zhi, month_gan, month_zhi, gender, eight_char) -> list:
    """
    计算大运 - 使用lunar_python内置的getYun方法
    """
    yun = eight_char.getYun(gender)
    da_yun_list = []
    for dy in yun.getDaYun():
        gz = dy.getGanZhi()
        if not gz:
            continue  # 跳过起运前的空大运
        da_yun_list.append({
            "序": len(da_yun_list) + 1,
            "天干": gz[0] if len(gz) > 0 else "",
            "地支": gz[1] if len(gz) > 1 else "",
            "五行干": GAN_WU_XING.get(gz[0], "") if len(gz) > 0 else "",
            "五行支": ZHI_WU_XING.get(gz[1], "") if len(gz) > 1 else "",
            "起始年龄": dy.getStartAge(),
            "结束年龄": dy.getEndAge(),
            "起始年": dy.getStartYear(),
            "结束年": dy.getEndYear(),
        })
    return da_yun_list


def calculate_shen_sha(all_gan, all_zhi, ri_gan) -> list:
    """计算常见神煞"""
    result = []
    ri_zhi = all_zhi[2]  # 日支

    # 天乙贵人
    tian_yi_map = {
        "甲": ["丑", "未"], "戊": ["丑", "未"], "庚": ["丑", "未"],
        "乙": ["子", "申"], "己": ["子", "申"],
        "丙": ["亥", "酉"], "丁": ["亥", "酉"],
        "壬": ["卯", "巳"], "癸": ["卯", "巳"],
        "辛": ["午", "寅"],
    }
    for i, zhi in enumerate(all_zhi):
        if zhi in tian_yi_map.get(ri_gan, []):
            labels = ["年支", "月支", "日支", "时支"]
            result.append({"name": "天乙贵人", "位置": labels[i], "地支": zhi})

    # 桃花(咸池)
    tao_hua_map = {"子": "酉", "丑": "午", "寅": "卯", "卯": "子",
                   "辰": "酉", "巳": "午", "午": "卯", "未": "子",
                   "申": "酉", "酉": "午", "戌": "卯", "亥": "子"}
    tao_hua = tao_hua_map.get(ri_zhi)
    if tao_hua:
        for i, zhi in enumerate(all_zhi):
            if zhi == tao_hua:
                labels = ["年支", "月支", "日支", "时支"]
                result.append({"name": "桃花", "位置": labels[i], "地支": zhi})

    # 驿马
    yi_ma_map = {"子": "寅", "丑": "亥", "寅": "申", "卯": "巳",
                 "辰": "寅", "巳": "亥", "午": "申", "未": "巳",
                 "申": "寅", "酉": "亥", "戌": "申", "亥": "巳"}
    yi_ma = yi_ma_map.get(ri_zhi)
    if yi_ma:
        for i, zhi in enumerate(all_zhi):
            if zhi == yi_ma:
                labels = ["年支", "月支", "日支", "时支"]
                result.append({"name": "驿马", "位置": labels[i], "地支": zhi})

    # 华盖
    hua_gai_map = {"子": "辰", "丑": "丑", "寅": "戌", "卯": "未",
                   "辰": "辰", "巳": "丑", "午": "戌", "未": "未",
                   "申": "辰", "酉": "丑", "戌": "戌", "亥": "未"}
    hua_gai = hua_gai_map.get(ri_zhi)
    if hua_gai:
        for i, zhi in enumerate(all_zhi):
            if zhi == hua_gai:
                labels = ["年支", "月支", "日支", "时支"]
                result.append({"name": "华盖", "位置": labels[i], "地支": zhi})

    # 将星
    jiang_xing_map = {"子": "子", "丑": "酉", "寅": "午", "卯": "卯",
                      "辰": "子", "巳": "酉", "午": "午", "未": "卯",
                      "申": "子", "酉": "酉", "戌": "午", "亥": "卯"}
    jiang_xing = jiang_xing_map.get(ri_zhi)
    if jiang_xing:
        for i, zhi in enumerate(all_zhi):
            if zhi == jiang_xing:
                labels = ["年支", "月支", "日支", "时支"]
                result.append({"name": "将星", "位置": labels[i], "地支": zhi})

    return result


def get_liu_nian(year: int, month: int, day: int, target_year: int) -> dict:
    """计算流年运势"""
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()

    # 流年干支
    target_solar = Solar.fromYmd(target_year, 2, 4)  # 立春前后
    target_lunar = target_solar.getLunar()

    return {
        "year": target_year,
        "gan_zhi": target_lunar.getYearInGanZhi(),
        "gan": target_lunar.getYearGan(),
        "zhi": target_lunar.getYearZhi(),
        "na_yin": target_lunar.getYearNaYin(),
    }


# ============================================================
#  辅助函数
# ============================================================

def _split_ganzhi(gz: str) -> tuple:
    """将干支字符串拆分为 (天干, 地支)，如 '甲寅' -> ('甲', '寅')"""
    if gz and len(gz) >= 2:
        return gz[0], gz[1]
    return "", ""


def _get_zhi_cang_gan_with_shishen(zhi: str, ri_gan: str) -> list:
    """获取地支藏干及其十神"""
    cang = ZHI_CANG_GAN.get(zhi, [])
    return [
        {"干": g, "五行": GAN_WU_XING.get(g, ""), "十神": get_shi_shen(ri_gan, g)}
        for g in cang
    ]


# ============================================================
#  1. 流年详情
# ============================================================

def get_liu_nian_detail(bazi: dict, target_year: int) -> dict:
    """
    计算流年详情

    Args:
        bazi: calculate_bazi 返回的完整排盘数据
        target_year: 目标流年年份

    Returns:
        流年详情，包括干支、十神、纳音、与命局关系
    """
    ri_gan = bazi["si_zhu"]["day"]["gan"]

    # 流年以立春为界，取目标年立春当日的年柱
    target_solar = Solar.fromYmd(target_year, 2, 4)
    target_lunar = target_solar.getLunar()
    ln_gan = target_lunar.getYearGan()
    ln_zhi = target_lunar.getYearZhi()
    ln_ganzhi = target_lunar.getYearInGanZhi()
    ln_nayin = target_lunar.getYearNaYin()

    # 流年十神（相对于日主）
    ln_shishen = get_shi_shen(ri_gan, ln_gan)

    # 流年与命局关系分析
    relations = []

    # 与四柱天干的关系
    for pillar, label in [("year", "年柱"), ("month", "月柱"), ("day", "日柱"), ("hour", "时柱")]:
        pg = bazi["si_zhu"][pillar]["gan"]
        pz = bazi["si_zhu"][pillar]["zhi"]

        # 天干关系
        if ln_gan == pg:
            relations.append(f"流年天干{ln_gan}与{label}天干{pg}相同")
        elif GAN_WU_XING.get(ln_gan) == GAN_WU_XING.get(pg):
            relations.append(f"流年天干{ln_gan}与{label}天干{pg}同五行({GAN_WU_XING.get(ln_gan)})")

        # 地支关系
        if ln_zhi == pz:
            relations.append(f"流年地支{ln_zhi}与{label}地支{pz}相同（伏吟）")

    # 地支六合
    liu_he = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅",
              "卯": "戌", "戌": "卯", "辰": "酉", "酉": "辰",
              "巳": "申", "申": "巳", "午": "未", "未": "午"}
    for pillar, label in [("year", "年支"), ("month", "月支"), ("day", "日支"), ("hour", "时支")]:
        pz = bazi["si_zhu"][pillar]["zhi"]
        if liu_he.get(ln_zhi) == pz:
            relations.append(f"流年地支{ln_zhi}与{label}{pz}六合")

    # 地支六冲
    liu_chong = {"子": "午", "午": "子", "丑": "未", "未": "丑",
                 "寅": "申", "申": "寅", "卯": "酉", "酉": "卯",
                 "辰": "戌", "戌": "辰", "巳": "亥", "亥": "巳"}
    for pillar, label in [("year", "年支"), ("month", "月支"), ("day", "日支"), ("hour", "时支")]:
        pz = bazi["si_zhu"][pillar]["zhi"]
        if liu_chong.get(ln_zhi) == pz:
            relations.append(f"流年地支{ln_zhi}与{label}{pz}六冲")

    if not relations:
        relations.append("流年与命局无特殊关系")

    return {
        "target_year": target_year,
        "流年干支": ln_ganzhi,
        "流年天干": ln_gan,
        "流年地支": ln_zhi,
        "流年天干五行": GAN_WU_XING.get(ln_gan, ""),
        "流年地支五行": ZHI_WU_XING.get(ln_zhi, ""),
        "流年十神": ln_shishen,
        "流年纳音": ln_nayin,
        "流年地支藏干": _get_zhi_cang_gan_with_shishen(ln_zhi, ri_gan),
        "命局关系": relations,
    }


# ============================================================
#  2. 流月（某年12个月的干支与十神）
# ============================================================

def get_liu_yue(year: int, month: int, day: int, ri_gan: str) -> list:
    """
    计算指定年份的12个流月干支及十神

    Args:
        year: 出生阳历年
        month: 出生阳历月
        day: 出生阳历日
        ri_gan: 日主天干

    Returns:
        12个月的流月信息列表
    """
    # 取该年立春对应干支来确定年干
    solar_li_chun = Solar.fromYmd(year, 2, 4)
    lunar_li_chun = solar_li_chun.getLunar()
    year_gan = lunar_li_chun.getYearGan()
    year_zhi = lunar_li_chun.getYearZhi()

    # 五虎遁月：年干 → 正月起始天干索引
    gan_list = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    year_gan_idx = gan_list.index(year_gan)
    start_stem_idx = (year_gan_idx * 2 + 2) % 10

    # 地支：正月=寅，依次
    zhi_list = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

    results = []
    for i in range(12):
        lunar_month = i + 1  # 1=正月
        zhi_idx = (lunar_month + 1) % 12  # 正月→寅(index 2)
        zhi = zhi_list[zhi_idx]
        gan = gan_list[(start_stem_idx + i) % 10]
        shishen = get_shi_shen(ri_gan, gan)

        results.append({
            "month": lunar_month,
            "month_name": ["正月", "二月", "三月", "四月", "五月", "六月",
                           "七月", "八月", "九月", "十月", "十一月", "腊月"][i],
            "干支": f"{gan}{zhi}",
            "天干": gan,
            "地支": zhi,
            "天干五行": GAN_WU_XING.get(gan, ""),
            "地支五行": ZHI_WU_XING.get(zhi, ""),
            "十神": shishen,
        })

    return results


# ============================================================
#  3. 流日（指定日的干支、十神、纳音）
# ============================================================

def get_liu_ri(year: int, month: int, day: int, ri_gan: str) -> dict:
    """
    计算指定日期的流日干支、十神、纳音

    Args:
        year: 阳历年
        month: 阳历月
        day: 阳历日
        ri_gan: 日主天干

    Returns:
        流日详情
    """
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()

    ri_gz = lunar.getDayInGanZhi()
    ri_tg, ri_dz = _split_ganzhi(ri_gz)

    # 如果日干为空（某些边界情况），用 EightChar 取
    if not ri_tg:
        eight_char = lunar.getEightChar()
        ri_tg = eight_char.getDayGan()
        ri_dz = eight_char.getDayZhi()
        ri_gz = f"{ri_tg}{ri_dz}"

    return {
        "year": year,
        "month": month,
        "day": day,
        "干支": ri_gz,
        "天干": ri_tg,
        "地支": ri_dz,
        "天干五行": GAN_WU_XING.get(ri_tg, ""),
        "地支五行": ZHI_WU_XING.get(ri_dz, ""),
        "十神": get_shi_shen(ri_gan, ri_tg) if ri_tg else "未知",
        "纳音": lunar.getDayNaYin(),
    }


# ============================================================
#  4. 大运增强版（含十神与藏干）
# ============================================================

def enhance_da_yun(da_yun_list: list, ri_gan: str) -> list:
    """
    为已有大运列表追加十神与藏干信息

    Args:
        da_yun_list: calculate_da_yun 返回的大运列表
        ri_gan: 日主天干

    Returns:
        增强后的大运列表（原列表不被修改，返回新列表）
    """
    enhanced = []
    for dy in da_yun_list:
        item = dict(dy)  # 浅拷贝
        gan = item.get("天干", "")
        zhi = item.get("地支", "")

        item["天干十神"] = get_shi_shen(ri_gan, gan) if gan else ""
        item["地支藏干"] = _get_zhi_cang_gan_with_shishen(zhi, ri_gan) if zhi else []

        enhanced.append(item)

    return enhanced


# ============================================================
#  5. 命宫
# ============================================================

def calculate_ming_gong(month_zhi: str, hour_zhi: str) -> dict:
    """
    计算命宫

    以子为起点(1)，顺数至月支，再逆数至时支，所得地支为命宫地支。
    口诀：子上起正月，顺数到生月，生月起子时，逆数到生时。
    命宫天干按年干五虎遁推出（此处仅返回地支，天干需结合年干推算）。

    Args:
        month_zhi: 月支
        hour_zhi: 时支

    Returns:
        命宫信息
    """
    zhi_list = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    zhi_idx = {z: i for i, z in enumerate(zhi_list)}

    month_idx = zhi_idx[month_zhi]  # 月支在子起的序号
    hour_idx = zhi_idx[hour_zhi]    # 时支在子起的序号

    # 命宫地支 = (2 + 月支序号 - 时支序号) mod 12
    # 推导：从子起数到月支得月序，再从月支逆数到时支
    # 即: 命宫序 = (子序 + 月序 - 时序) mod 12，但要加 2（寅月起始偏移）
    mg_idx = (2 + month_idx - hour_idx) % 12
    if mg_idx < 0:
        mg_idx += 12
    mg_zhi = zhi_list[mg_idx]

    # 命宫藏干
    cang_gan = _get_zhi_cang_gan_with_shishen(mg_zhi, "")  # ri_gan 留空

    return {
        "命宫地支": mg_zhi,
        "命宫地支五行": ZHI_WU_XING.get(mg_zhi, ""),
        "命宫藏干": ZHI_CANG_GAN.get(mg_zhi, []),
    }


def calculate_ming_gong_with_gan(year_gan: str, month_zhi: str, hour_zhi: str) -> dict:
    """
    计算命宫（含天干）

    天干根据年干用五虎遁推出：年干 → 寅月起始天干，
    寅月起数到命宫地支所在的月份偏移。

    Args:
        year_gan: 年干
        month_zhi: 月支
        hour_zhi: 时支

    Returns:
        命宫信息（含天干地支）
    """
    result = calculate_ming_gong(month_zhi, hour_zhi)
    mg_zhi = result["命宫地支"]

    # 五虎遁：年干 → 寅月起始天干
    gan_list = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    year_gan_idx = gan_list.index(year_gan)
    yin_stem_idx = (year_gan_idx * 2 + 2) % 10  # 寅月天干索引

    # 命宫地支相对寅的偏移
    zhi_list = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    mg_zhi_idx = zhi_list.index(mg_zhi)
    # 从寅(2)到命宫地支的偏移
    offset = (mg_zhi_idx - 2) % 12
    mg_gan_idx = (yin_stem_idx + offset) % 10
    mg_gan = gan_list[mg_gan_idx]

    result["命宫天干"] = mg_gan
    result["命宫干支"] = f"{mg_gan}{mg_zhi}"
    result["命宫天干五行"] = GAN_WU_XING.get(mg_gan, "")
    return result


# ============================================================
#  6. 胎元
# ============================================================

def calculate_tai_yuan(month_gan: str, month_zhi: str) -> dict:
    """
    计算胎元

    胎元天干 = 月干后一位（月干 + 1）
    胎元地支 = 月支后三位（月支 + 3）

    Args:
        month_gan: 月干
        month_zhi: 月支

    Returns:
        胎元信息
    """
    gan_list = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    zhi_list = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

    tg_idx = (gan_list.index(month_gan) + 1) % 10
    dz_idx = (zhi_list.index(month_zhi) + 3) % 12

    tg_gan = gan_list[tg_idx]
    dz_zhi = zhi_list[dz_idx]
    ganzhi = f"{tg_gan}{dz_zhi}"

    # 纳音用 lunar_python 取（通过六十甲子纳音表）
    # 手动查询纳音
    na_yin_table = {
        "甲子": "海中金", "乙丑": "海中金", "丙寅": "炉中火", "丁卯": "炉中火",
        "戊辰": "大林木", "己巳": "大林木", "庚午": "路旁土", "辛未": "路旁土",
        "壬申": "剑锋金", "癸酉": "剑锋金", "甲戌": "山头火", "乙亥": "山头火",
        "丙子": "涧下水", "丁丑": "涧下水", "戊寅": "城头土", "己卯": "城头土",
        "庚辰": "白蜡金", "辛巳": "白蜡金", "壬午": "杨柳木", "癸未": "杨柳木",
        "甲申": "泉中水", "乙酉": "泉中水", "丙戌": "屋上土", "丁亥": "屋上土",
        "戊子": "霹雳火", "己丑": "霹雳火", "庚寅": "松柏木", "辛卯": "松柏木",
        "壬辰": "长流水", "癸巳": "长流水", "甲午": "砂中金", "乙未": "砂中金",
        "丙申": "山下火", "丁酉": "山下火", "戊戌": "平地木", "己亥": "平地木",
        "庚子": "壁上土", "辛丑": "壁上土", "壬寅": "金箔金", "癸卯": "金箔金",
        "甲辰": "覆灯火", "乙巳": "覆灯火", "丙午": "天河水", "丁未": "天河水",
        "戊申": "大驿土", "己酉": "大驿土", "庚戌": "钗钏金", "辛亥": "钗钏金",
        "壬子": "桑柘木", "癸丑": "桑柘木", "甲寅": "大溪水", "乙卯": "大溪水",
        "丙辰": "沙中土", "丁巳": "沙中土", "戊午": "天上火", "己未": "天上火",
        "庚申": "石榴木", "辛酉": "石榴木", "壬戌": "大海水", "癸亥": "大海水",
    }
    nayin = na_yin_table.get(ganzhi, "")

    return {
        "胎元干支": ganzhi,
        "胎元天干": tg_gan,
        "胎元地支": dz_zhi,
        "胎元天干五行": GAN_WU_XING.get(tg_gan, ""),
        "胎元地支五行": ZHI_WU_XING.get(dz_zhi, ""),
        "胎元纳音": nayin,
        "胎元藏干": ZHI_CANG_GAN.get(dz_zhi, []),
    }


# ============================================================
#  便捷聚合函数（供 API 使用）
# ============================================================

def get_bazi_liu_nian(year: int, month: int, day: int, hour: int, minute: int,
                      target_year: int, **kwargs) -> dict:
    """API 便捷函数：计算八字 + 流年详情"""
    bazi = calculate_bazi(year, month, day, hour, minute, **kwargs)
    liu_nian = get_liu_nian_detail(bazi, target_year)
    return {"bazi": bazi, "liu_nian": liu_nian}


def get_bazi_liu_yue(year: int, month: int, day: int, hour: int, minute: int,
                     target_year: int, **kwargs) -> dict:
    """API 便捷函数：计算八字 + 指定年12个流月"""
    bazi = calculate_bazi(year, month, day, hour, minute, **kwargs)
    ri_gan = bazi["si_zhu"]["day"]["gan"]
    liu_yue = get_liu_yue(target_year, month, day, ri_gan)
    return {"bazi": bazi, "target_year": target_year, "liu_yue": liu_yue}


def get_bazi_liu_ri(year: int, month: int, day: int, hour: int, minute: int,
                    target_year: int, target_month: int, target_day: int,
                    **kwargs) -> dict:
    """API 便捷函数：计算八字 + 指定日流日详情"""
    bazi = calculate_bazi(year, month, day, hour, minute, **kwargs)
    ri_gan = bazi["si_zhu"]["day"]["gan"]
    liu_ri = get_liu_ri(target_year, target_month, target_day, ri_gan)
    return {"bazi": bazi, "liu_ri": liu_ri}
