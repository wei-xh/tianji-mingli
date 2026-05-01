"""黄历计算引擎 - 基于 lunar_python"""
from datetime import datetime, date
from typing import Optional
from lunar_python import Lunar, Solar, EightChar

# 节气中文名映射 (lunar_python 返回 UPPER_SNAKE_CASE 格式)
JIE_QI_CN = {
    "XIAO_HAN": "小寒", "DA_HAN": "大寒", "LI_CHUN": "立春", "YU_SHUI": "雨水",
    "JING_ZHE": "惊蛰", "CHUN_FEN": "春分", "QING_MING": "清明", "GU_YU": "谷雨",
    "LI_XIA": "立夏", "XIAO_MAN": "小满", "MANG_ZHONG": "芒种", "XIA_ZHI": "夏至",
    "XIAO_SHU": "小暑", "DA_SHU": "大暑", "LI_QIU": "立秋", "CHU_SHU": "处暑",
    "BAI_LU": "白露", "QIU_FEN": "秋分", "HAN_LU": "寒露", "SHUANG_JIANG": "霜降",
    "LI_DONG": "立冬", "XIAO_XUE": "小雪", "DA_XUE": "大雪", "DONG_ZHI": "冬至",
    # 直接中文映射 (如果已经是中文则原样返回)
    "小寒": "小寒", "大寒": "大寒", "立春": "立春", "雨水": "雨水",
    "惊蛰": "惊蛰", "春分": "春分", "清明": "清明", "谷雨": "谷雨",
    "立夏": "立夏", "小满": "小满", "芒种": "芒种", "夏至": "夏至",
    "小暑": "小暑", "大暑": "大暑", "立秋": "立秋", "处暑": "处暑",
    "白露": "白露", "秋分": "秋分", "寒露": "寒露", "霜降": "霜降",
    "立冬": "立冬", "小雪": "小雪", "大雪": "大雪", "冬至": "冬至",
}


def _ensure_cn_jie_qi(name: str) -> str:
    """确保节气名称为中文"""
    return JIE_QI_CN.get(name, name)


def get_almanac(year: int, month: int, day: int) -> dict:
    """获取指定日期的完整黄历信息"""
    solar = Solar.fromYmd(year, month, day)
    lunar = solar.getLunar()

    # 基础信息
    result = {
        "solar": {
            "year": year,
            "month": month,
            "day": day,
            "weekday": solar.getWeek(),
            "weekday_cn": ["一", "二", "三", "四", "五", "六", "日"][solar.getWeek()],
        },
        "lunar": {
            "year": lunar.getYearInChinese(),
            "month": lunar.getMonthInChinese(),
            "day": lunar.getDayInChinese(),
            "year_gan_zhi": lunar.getYearInGanZhi(),
            "month_gan_zhi": lunar.getMonthInGanZhi(),
            "day_gan_zhi": lunar.getDayInGanZhi(),
            "is_leap_month": lunar.getMonth() < 0,
        },
        "gan_zhi": {
            "year": {"gan": lunar.getYearGan(), "zhi": lunar.getYearZhi()},
            "month": {"gan": lunar.getMonthGan(), "zhi": lunar.getMonthZhi()},
            "day": {"gan": lunar.getDayGan(), "zhi": lunar.getDayZhi()},
        },
        "wu_xing": {
            "year_na_yin": lunar.getYearNaYin(),
            "month_na_yin": lunar.getMonthNaYin(),
            "day_na_yin": lunar.getDayNaYin(),
        },
        "sheng_xiao": lunar.getYearShengXiao(),
        "yi_ji": {
            "yi": lunar.getDayYi(),
            "ji": lunar.getDayJi(),
        },
        "star_28": lunar.getXiu(),
        "star_28_desc": lunar.getXiuLuck(),
        "jie_qi": [],
        "fetal_god": lunar.getDayPositionTai(),
    }

    # 当天节气
    jie_qi_list = lunar.getJieQiTable()
    for name, jq_solar in jie_qi_list.items():
        jq_date = f"{jq_solar.getYear()}-{jq_solar.getMonth():02d}-{jq_solar.getDay():02d}"
        result["jie_qi"].append({
            "name": _ensure_cn_jie_qi(name),
            "date": jq_date,
            "time": f"{jq_solar.getHour():02d}:{jq_solar.getMinute():02d}",
        })

    # 吉神宜趋 / 凶神宜忌
    result["auspicious_stars"] = lunar.getDayJiShen()
    result["inauspicious_stars"] = lunar.getDayXiongSha()

    # 彭祖百忌
    result["peng_zu"] = lunar.getPengZuGan() + " " + lunar.getPengZuZhi()

    # 九星
    result["jiu_xing"] = lunar.getDayNineStar()

    # 冲煞
    result["chong"] = lunar.getDayChong()
    result["sha"] = lunar.getDaySha()

    return result


def get_month_almanac(year: int, month: int) -> list:
    """获取整月黄历"""
    days = []
    solar = Solar.fromYmd(year, month, 1)
    days_in_month = solar.getDaysOfMonth()

    for day in range(1, days_in_month + 1):
        try:
            almanac = get_almanac(year, month, day)
            days.append({
                "date": f"{year}-{month:02d}-{day:02d}",
                "lunar_day": almanac["lunar"]["day"],
                "yi": almanac["yi_ji"]["yi"][:3],
                "ji": almanac["yi_ji"]["ji"][:3],
                "gan_zhi_day": almanac["lunar"]["day_gan_zhi"],
                "weekday": almanac["solar"]["weekday"],
            })
        except Exception:
            continue

    return days


def get_solar_terms(year: int) -> list:
    """获取全年24节气"""
    solar = Solar.fromYmd(year, 1, 1)
    lunar = solar.getLunar()
    jie_qi_table = lunar.getJieQiTable()

    terms = []
    for name, jq_solar in jie_qi_table.items():
        terms.append({
            "name": _ensure_cn_jie_qi(name),
            "date": f"{jq_solar.getYear()}-{jq_solar.getMonth():02d}-{jq_solar.getDay():02d}",
            "time": f"{jq_solar.getHour():02d}:{jq_solar.getMinute():02d}",
        })

    return terms


def get_today_almanac() -> dict:
    """获取今日黄历"""
    now = datetime.now()
    return get_almanac(now.year, now.month, now.day)
