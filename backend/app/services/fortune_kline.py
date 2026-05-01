"""运势K线量化模型 - 将八字命理转化为OHLC数据"""
from datetime import datetime
from typing import Optional
from lunar_python import Solar, Lunar

from ..engines.bazi_engine import (
    GAN_WU_XING, ZHI_WU_XING, get_shi_shen,
    calculate_bazi, ZHI_CANG_GAN
)


# 五行生克关系
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}  # A生B
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}  # A克B


def wu_xing_relation(ri_wx: str, other_wx: str) -> float:
    """
    计算五行关系对运势的影响分数
    返回 -30 到 +30 的分数
    """
    if ri_wx == other_wx:
        return 15  # 比和，中吉
    if SHENG.get(other_wx) == ri_wx:
        return 25  # 生我，大吉
    if SHENG.get(ri_wx) == other_wx:
        return 5   # 我生，小吉
    if KE.get(ri_wx) == other_wx:
        return 15  # 我克，中吉(有财)
    if KE.get(other_wx) == ri_wx:
        return -20  # 克我，凶
    return 0


def calculate_fortune_score(
    bazi: dict,
    year: int,
    month: Optional[int] = None,
) -> dict:
    """
    计算指定年份/月份的运势分数(0-100)

    权重:
    - 大运: 40%
    - 流年: 35%
    - 流月: 15%
    - 神煞: 10%
    """
    ri_gan = bazi["si_zhu"]["day"]["gan"]
    ri_wx = GAN_WU_XING[ri_gan]
    ri_zhi = bazi["si_zhu"]["day"]["zhi"]

    base_score = 50  # 基准分

    # 1. 大运影响 (40%)
    da_yun_score = 0
    current_age = year - int(bazi["input"]["birth_time"][:4])
    for dy in bazi["da_yun"]:
        if dy["起始年龄"] <= current_age <= dy["结束年龄"]:
            dy_gan_wx = dy["五行干"]
            dy_zhi_wx = dy["五行支"]
            da_yun_score += wu_xing_relation(ri_wx, dy_gan_wx) * 0.6
            da_yun_score += wu_xing_relation(ri_wx, dy_zhi_wx) * 0.4
            break

    # 2. 流年影响 (35%)
    solar = Solar.fromYmd(year, 2, 4)
    lunar = solar.getLunar()
    liu_nian_gan = lunar.getYearGan()
    liu_nian_zhi = lunar.getYearZhi()
    liu_nian_gan_wx = GAN_WU_XING[liu_nian_gan]
    liu_nian_zhi_wx = ZHI_WU_XING[liu_nian_zhi]

    liu_nian_score = 0
    liu_nian_score += wu_xing_relation(ri_wx, liu_nian_gan_wx) * 0.5
    liu_nian_score += wu_xing_relation(ri_wx, liu_nian_zhi_wx) * 0.3
    # 流年十神影响
    ln_shi_shen = get_shi_shen(ri_gan, liu_nian_gan)
    shi_shen_bonus = {
        "正官": 10, "七杀": -10, "正财": 15, "偏财": 10,
        "食神": 10, "伤官": -5, "正印": 15, "偏印": 5,
        "比肩": 5, "劫财": -5,
    }
    liu_nian_score += shi_shen_bonus.get(ln_shi_shen, 0) * 0.2

    # 3. 流月影响 (15%)
    liu_yue_score = 0
    if month:
        month_solar = Solar.fromYmd(year, month, 15)
        month_lunar = month_solar.getLunar()
        ly_gan = month_lunar.getMonthGan()
        ly_zhi = month_lunar.getMonthZhi()
        ly_gan_wx = GAN_WU_XING[ly_gan]
        ly_zhi_wx = ZHI_WU_XING[ly_zhi]
        liu_yue_score += wu_xing_relation(ri_wx, ly_gan_wx) * 0.5
        liu_yue_score += wu_xing_relation(ri_wx, ly_zhi_wx) * 0.5

    # 4. 神煞影响 (10%)
    shen_sha_score = 0
    for ss in bazi.get("shen_sha", []):
        if ss["name"] in ["天乙贵人", "将星", "文昌"]:
            shen_sha_score += 5
        elif ss["name"] in ["桃花", "驿马"]:
            shen_sha_score += 2
        elif ss["name"] == "华盖":
            shen_sha_score += 3

    # 综合得分
    total = base_score + (
        da_yun_score * 0.40 +
        liu_nian_score * 0.35 +
        liu_yue_score * 0.15 +
        shen_sha_score * 0.10
    )

    return max(0, min(100, round(total, 1)))


def generate_kline_data(
    bazi: dict,
    start_year: int,
    end_year: int,
    granularity: str = "year",  # year, month
) -> list:
    """
    生成K线数据(OHLC格式)

    中国习惯: 红涨绿跌
    - 红色(涨): 运势上升
    - 绿色(跌): 运势下降
    """
    kline = []
    prev_close = 50  # 初始基准

    if granularity == "year":
        for year in range(start_year, end_year + 1):
            score = calculate_fortune_score(bazi, year)

            # OHLC计算
            volatility = abs(score - prev_close) * 0.3 + 3
            open_price = prev_close
            close_price = score
            high_price = max(open_price, close_price) + volatility
            low_price = min(open_price, close_price) - volatility

            # 限制在0-100范围
            high_price = min(100, high_price)
            low_price = max(0, low_price)

            kline.append({
                "date": str(year),
                "open": round(open_price, 1),
                "close": round(close_price, 1),
                "high": round(high_price, 1),
                "low": round(low_price, 1),
                "is_up": close_price >= open_price,
                "score": score,
            })
            prev_close = close_price

    elif granularity == "month":
        for month in range(1, 13):
            score = calculate_fortune_score(bazi, start_year, month)

            volatility = abs(score - prev_close) * 0.3 + 3
            open_price = prev_close
            close_price = score
            high_price = min(100, max(open_price, close_price) + volatility)
            low_price = max(0, min(open_price, close_price) - volatility)

            kline.append({
                "date": f"{start_year}-{month:02d}",
                "open": round(open_price, 1),
                "close": round(close_price, 1),
                "high": round(high_price, 1),
                "low": round(low_price, 1),
                "is_up": close_price >= open_price,
                "score": score,
            })
            prev_close = close_price

    return kline
