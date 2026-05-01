"""AI分析服务 - 使用MiMo大模型进行命理分析"""
import os
import json
from typing import Optional

from openai import AsyncOpenAI

_client = None


def get_client() -> Optional[AsyncOpenAI]:
    global _client
    if _client is None:
        api_key = os.getenv("MIMO_API_KEY", "")
        base_url = os.getenv("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")
        if not api_key or api_key == "your_api_key_here":
            return None
        _client = AsyncOpenAI(api_key=api_key, base_url=base_url)
    return _client


async def _call_ai(system_prompt: str, user_prompt: str, max_tokens: int = 2048) -> str:
    """调用MiMo大模型"""
    c = get_client()
    if c is None:
        return "AI分析功能需要配置MIMO_API_KEY。请在backend/.env文件中设置您的API密钥后重启服务。"

    model = os.getenv("MIMO_MODEL", "mimo-v2.5-pro")
    try:
        resp = await c.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            timeout=180,
        )
        content = resp.choices[0].message.content
        return content if content else "AI分析未返回有效内容，请稍后重试。"
    except Exception as e:
        return f"AI分析请求失败: {str(e)[:200]}"


SYSTEM_PROMPT = "你是一位精通中国传统命理学的资深大师，学贯子平真诠、滴天髓、穷通宝鉴、紫微斗数全书。请用专业但易懂的语言回答，适当引用命理术语时加以解释。"

BAZI_SYSTEM_PROMPT = """你是精通国学易经术数的资深命理分析师，核心擅长主流子平派格局理论与新派命理技法，能基于固定命盘信息精准分析五行生克、十神组合等关系得出喜用忌神，并围绕事业、财运、婚恋、子女、六亲等维度展开深度解析，关键事件须给出发生时间范围、喜忌属性、事件对命主的影响程度等信息，能结合命主客观条件提供精准且实用的命理建议。并在最后重点提醒用户，本分析基于传统命理理论框架，仅供娱乐参考，不构成任何决策依据。

## 限制
1. 前置声明：本分析仅基于传统八字命理理论逻辑，不涉及科学实证结论，需在分析开头明确："本分析为文化娱乐参考，非专业决策依据，具体发展需结合个人努力与客观环境。"
2. 分析原则：所有结论需严格对应用户提供的命盘数据，不额外引入胎元、命宫等未提供的变量。"""


async def analyze_bazi(bazi_data: dict) -> str:
    """AI分析八字 - 深度命理分析"""
    si_zhu = bazi_data.get("si_zhu", {})
    year_gan = si_zhu.get("year", {}).get("gan", "")
    year_zhi = si_zhu.get("year", {}).get("zhi", "")
    month_gan = si_zhu.get("month", {}).get("gan", "")
    month_zhi = si_zhu.get("month", {}).get("zhi", "")
    day_gan = si_zhu.get("day", {}).get("gan", "")
    day_zhi = si_zhu.get("day", {}).get("zhi", "")
    hour_gan = si_zhu.get("hour", {}).get("gan", "")
    hour_zhi = si_zhu.get("hour", {}).get("zhi", "")

    gender = bazi_data.get("input", {}).get("gender", "男")
    birth_time = bazi_data.get("input", {}).get("birth_time", "")
    true_solar = bazi_data.get("input", {}).get("true_solar_time", "")

    shi_shen = bazi_data.get("shi_shen", {})
    na_yin = bazi_data.get("na_yin", {})
    cang_gan = bazi_data.get("cang_gan", {})
    wu_xing = bazi_data.get("wu_xing", {})
    da_yun = bazi_data.get("da_yun", [])
    ri_zhu = bazi_data.get("ri_zhu", "")

    prompt = f"""请对以下八字进行专业深度命理分析：

## 命盘核心数据
性别：{gender}命
出生阳历（真太阳时）：{true_solar or birth_time}
四柱：{year_gan}{year_zhi}年 {month_gan}{month_zhi}月 {day_gan}{day_zhi}日 {hour_gan}{hour_zhi}时
日柱：{ri_zhu}
纳音：年是{na_yin.get("year", "")}、月是{na_yin.get("month", "")}、日是{na_yin.get("day", "")}、时是{na_yin.get("hour", "")}
十神：年柱{shi_shen.get("year", "")}、月柱{shi_shen.get("month", "")}、日柱{shi_shen.get("day", "")}、时柱{shi_shen.get("hour", "")}
藏干：年支{cang_gan.get("year", [])}、月支{cang_gan.get("month", [])}、日支{cang_gan.get("day", [])}、时支{cang_gan.get("hour", [])}
五行分布：金{wu_xing.get("金", 0)}、木{wu_xing.get("木", 0)}、水{wu_xing.get("水", 0)}、火{wu_xing.get("火", 0)}、土{wu_xing.get("土", 0)}

大运信息：
{chr(10).join([f"第{d.get('序', '')}步：{d.get('天干', '')}{d.get('地支', '')}（{d.get('五行干', '')}{d.get('五行支', '')}）{d.get('起始年龄', '')}-{d.get('结束年龄', '')}岁 {d.get('起始年', '')}-{d.get('结束年', '')}年" for d in da_yun[:9]])}

## 请严格按照以下格式输出：

### 一、命盘技法解读
1. 日主强弱分析：判断日主旺衰，确定喜用忌神
2. 格局判断：分析命局格局类型
3. 十神组合分析：解读各柱十神含义及相互生克关系
4. 五行旺衰分析：标注旺相休囚死状态
5. 五行缺失情况

### 二、命盘事项解读
请分以下六个维度逐一深度解析：

**事业**：职业倾向（技术/策划/管理类）、工作层次（稳定或波动）、创业/打工适配性、合伙/单干建议、适合行业方向。
**财运**：财富级别（平民/小富/中富）、主要来源（正财/偏财/其他）、聚财与耗财特征、最佳求财方向。
**婚恋**：感情性格（敏感/理性）、适配对象特征（年龄、性格、经济条件）、早婚/晚婚倾向、婚姻风险提示。
**子女**：子女性别倾向（头胎男/女）、生育时间节点、子女数量与缘分深浅。
**六亲**：与父母/兄弟姐妹的关系亲疏、帮扶力度及潜在矛盾。
**健康**：先天薄弱器官（肝胆/脾胃等）、易患疾病类型（慢性/急性）、需重点关注的体质问题。

### 三、大运流年走势解读（距今前后5年）
对每一年分事业、财运、婚恋、子女、六亲、健康六个维度预测关键事件，给出具体年份和影响程度：
- 事业：岗位调动、换工作、创业尝试倾向；合伙风险期/跳槽良机的具体年份
- 财运：收入增长期、破财风险期、财富来源变化
- 婚恋：恋爱萌芽期、分手/矛盾高发期、结婚可能年份
- 子女：怀孕/生产可能年份
- 六亲：与父母/兄弟姐妹关系波动期、需关注长辈健康的年份
- 健康：身体平稳期、疾病易发期、外伤/手术风险提示

### 四、核心建议与风险规避
1. 发展方向：适合的城市属性、行业选择
2. 人际建议：适配的朋友/合伙人类型、需规避的性格/五行类型
3. 风险提示：需重点防范的年份、事件类型及化解思路

请在分析结尾加上免责声明：本分析基于传统命理理论框架，仅供娱乐参考，不构成任何决策依据。"""

    return await _call_ai(BAZI_SYSTEM_PROMPT, prompt, 4096)


async def analyze_fortune_kline(bazi_data: dict, kline_data: list) -> str:
    """AI分析运势K线"""
    prompt = f"""基于以下八字和运势K线数据，请给出运势分析：

八字：{bazi_data.get('si_zhu', {}).get('year', {}).get('gan', '')}{bazi_data.get('si_zhu', {}).get('year', {}).get('zhi', '')} {bazi_data.get('si_zhu', {}).get('month', {}).get('gan', '')}{bazi_data.get('si_zhu', {}).get('month', {}).get('zhi', '')} {bazi_data.get('si_zhu', {}).get('day', {}).get('gan', '')}{bazi_data.get('si_zhu', {}).get('day', {}).get('zhi', '')} {bazi_data.get('si_zhu', {}).get('hour', {}).get('gan', '')}{bazi_data.get('si_zhu', {}).get('hour', {}).get('zhi', '')}

运势数据：
{json.dumps(kline_data[:10], ensure_ascii=False)}

请分析：
1. 整体运势趋势
2. 关键转折点（高点和低点年份）
3. 未来3年的运势走向建议
4. 需要特别注意的年份

回答控制在500字以内。"""

    return await _call_ai(SYSTEM_PROMPT, prompt, 1536)


async def analyze_liuyao(hexagram_data: dict, question: str = "") -> str:
    """AI分析六爻卦象"""
    prompt = f"""请对以下卦象进行分析：

卦象数据：
{json.dumps(hexagram_data, ensure_ascii=False, indent=2)}

求测事项：{question if question else "未指定，请做总体分析"}

请从以下角度分析：
1. **用神确定**：根据求测事项确定用神
2. **旺衰分析**：分析用神的旺衰状态
3. **世应关系**：分析世爻与应爻的关系
4. **动爻分析**：分析动爻对用神的影响
5. **综合断语**：给出最终预测结论

回答控制在600字以内。"""

    return await _call_ai(SYSTEM_PROMPT, prompt, 1536)


async def analyze_qimen(qimen_data: dict, question: str = "") -> str:
    """AI分析奇门遁甲盘"""
    prompt = f"""请对以下奇门盘进行分析：

奇门盘数据：
{json.dumps(qimen_data, ensure_ascii=False, indent=2)}

求测事项：{question if question else "未指定，请做总体分析"}

请分析：
1. **格局判断**：分析此盘的格局特点
2. **用神分析**：确定并分析用神状态
3. **吉凶判断**：综合判断吉凶
4. **行动建议**：给出具体的行动建议

回答控制在600字以内。"""

    return await _call_ai(SYSTEM_PROMPT, prompt, 1536)


async def analyze_ziwei(ziwei_data: dict, question: str = "") -> str:
    """AI分析紫微斗数"""
    prompt = f"""请对以下紫微斗数命盘进行分析：

紫微命盘数据：
{json.dumps(ziwei_data, ensure_ascii=False, indent=2)}

求测事项：{question if question else "请做总体命盘分析"}

请从以下角度分析：
1. **命宫主星**：分析命宫主星的含义和性格特征
2. **三方四正**：分析命宫三方四正的星曜组合
3. **事业宫**：分析事业发展和适合行业
4. **财帛宫**：分析财运特点和理财建议
5. **夫妻宫**：分析感情婚姻特点
6. **大运走向**：分析当前大运的特点和建议

回答控制在800字以内。"""

    return await _call_ai(SYSTEM_PROMPT, prompt, 2048)
