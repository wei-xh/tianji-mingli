"""PDF报告生成服务 - 使用fpdf2"""
import os
from datetime import datetime
from pathlib import Path

from fpdf import FPDF

STATIC_DIR = Path(__file__).parent.parent.parent / "static"

# 颜色常量
GOLD = (201, 169, 110)
DARK_GOLD = (139, 105, 20)
DARK = (51, 51, 51)
GRAY = (153, 153, 153)
RED = (220, 20, 60)
GREEN = (34, 139, 34)
LIGHT_BG = (250, 247, 242)
WHITE = (255, 255, 255)


class BaziPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        # 尝试加载中文字体
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",     # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",    # 黑体
            "C:/Windows/Fonts/simsun.ttc",    # 宋体
            "C:/Windows/Fonts/msyhbd.ttc",    # 微软雅黑粗体
        ]
        font_loaded = False
        for fp in font_paths:
            if os.path.exists(fp):
                try:
                    self.add_font("zh", "", fp, uni=True)
                    self.add_font("zh", "B", fp, uni=True)
                    font_loaded = True
                    break
                except Exception:
                    continue
        if not font_loaded:
            # 降级：使用内置字体
            self.add_font("zh", "", "Helvetica")

    def header(self):
        self.set_font("zh", "B", 24)
        self.set_text_color(*DARK_GOLD)
        self.cell(0, 15, "天 机 命 理", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("zh", "", 12)
        self.set_text_color(*GRAY)
        self.cell(0, 8, "八字命理综合分析报告", align="C", new_x="LMARGIN", new_y="NEXT")
        # 分隔线
        self.set_draw_color(*GOLD)
        self.set_line_width(0.8)
        self.line(20, self.get_y() + 5, 190, self.get_y() + 5)
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font("zh", "", 8)
        self.set_text_color(*GRAY)
        self.cell(0, 10, f"天机命理 - 第 {self.page_no} 页", align="C")

    def section_title(self, title: str):
        self.set_font("zh", "B", 14)
        self.set_text_color(*DARK_GOLD)
        self.set_fill_color(*LIGHT_BG)
        # 左侧竖线
        x = self.get_x()
        y = self.get_y()
        self.set_draw_color(*GOLD)
        self.set_line_width(1.5)
        self.line(x, y, x, y + 8)
        self.set_x(x + 5)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def info_row(self, label: str, value: str):
        self.set_font("zh", "", 10)
        self.set_text_color(*GRAY)
        self.cell(35, 7, label)
        self.set_text_color(*DARK)
        self.set_font("zh", "B", 10)
        self.cell(60, 7, value)

    def pillar_cell(self, label: str, gan: str, zhi: str, wx_info: str, shi_shen: str, na_yin: str):
        x = self.get_x()
        y = self.get_y()
        w = 42

        # 背景
        self.set_fill_color(*LIGHT_BG)
        self.set_draw_color(*GOLD)
        self.rect(x, y, w, 55, style="DF")

        # 标签
        self.set_font("zh", "", 9)
        self.set_text_color(*GRAY)
        self.set_xy(x, y + 2)
        self.cell(w, 5, label, align="C")

        # 天干
        self.set_font("zh", "B", 22)
        self.set_text_color(*DARK_GOLD)
        self.set_xy(x, y + 8)
        self.cell(w, 10, gan, align="C")

        # 地支
        self.set_text_color(*DARK)
        self.set_xy(x, y + 18)
        self.cell(w, 10, zhi, align="C")

        # 五行
        self.set_font("zh", "", 8)
        self.set_text_color(100, 100, 100)
        self.set_xy(x, y + 29)
        self.cell(w, 5, wx_info, align="C")

        # 十神
        self.set_text_color(123, 104, 238)
        self.set_xy(x, y + 34)
        self.cell(w, 5, shi_shen, align="C")

        # 纳音
        self.set_text_color(*GRAY)
        self.set_font("zh", "", 7)
        self.set_xy(x, y + 40)
        self.cell(w, 5, na_yin, align="C")

        self.set_xy(x + w + 1, y)

    def wuxing_bar(self, wu_xing: dict):
        x_start = 30
        bar_w = 25
        gap = 28
        y_base = self.get_y() + 30

        wx_colors = {
            "金": (184, 134, 11), "木": (34, 139, 34), "水": (65, 105, 225),
            "火": (220, 20, 60), "土": (139, 69, 19),
        }
        wx_names = ["金", "木", "水", "火", "土"]

        for i, wx in enumerate(wx_names):
            x = x_start + i * gap
            count = wu_xing.get(wx, 0)
            color = wx_colors[wx]

            # 名称
            self.set_font("zh", "B", 11)
            self.set_text_color(*color)
            self.set_xy(x - 5, y_base - 25)
            self.cell(bar_w + 10, 6, wx, align="C")

            # 柱子
            bar_h = count * 8
            self.set_fill_color(*color)
            self.rect(x + 5, y_base - bar_h, bar_w - 10, bar_h, style="F")

            # 数量
            self.set_font("zh", "B", 14)
            self.set_xy(x - 5, y_base + 2)
            self.cell(bar_w + 10, 8, str(count), align="C")

        self.set_y(y_base + 15)


def generate_bazi_report(
    bazi: dict,
    kline: list = None,
    analysis: str = "",
) -> bytes:
    """生成八字命理PDF报告"""
    pdf = BaziPDF()
    pdf.add_page()

    # 基本信息
    pdf.section_title("基本信息")
    pdf.info_row("出生时间：", bazi["input"]["birth_time"])
    pdf.info_row("真太阳时：", bazi["input"]["true_solar_time"])
    pdf.ln(4)
    pdf.info_row("出生地点：", bazi["input"].get("city") or "未指定")
    pdf.info_row("性　　别：", bazi["input"]["gender"])
    pdf.ln(10)

    # 四柱排盘
    pdf.section_title("四柱排盘")
    pillars = [
        ("年柱", bazi["si_zhu"]["year"], bazi["shi_shen"]["year"], bazi["na_yin"]["year"]),
        ("月柱", bazi["si_zhu"]["month"], bazi["shi_shen"]["month"], bazi["na_yin"]["month"]),
        ("日柱", bazi["si_zhu"]["day"], bazi["shi_shen"]["day"], bazi["na_yin"]["day"]),
        ("时柱", bazi["si_zhu"]["hour"], bazi["shi_shen"]["hour"], bazi["na_yin"]["hour"]),
    ]

    x_start = 15
    y_start = pdf.get_y()
    for i, (label, pz, ss, ny) in enumerate(pillars):
        pdf.set_xy(x_start + i * 43, y_start)
        pdf.pillar_cell(
            label, pz["gan"], pz["zhi"],
            f'{pz["gan_wx"]} {pz["zhi_wx"]}', ss, ny
        )
    pdf.set_y(y_start + 60)

    # 五行统计
    pdf.section_title("五行统计")
    pdf.wuxing_bar(bazi["wu_xing"])
    pdf.ln(5)

    # 大运
    pdf.section_title("大运")
    dy_x = 15
    dy_y = pdf.get_y()
    for i, dy in enumerate(bazi["da_yun"]):
        col = i % 5
        row = i // 5
        x = dy_x + col * 37
        y = dy_y + row * 30

        pdf.set_fill_color(*LIGHT_BG)
        pdf.set_draw_color(*GOLD)
        pdf.rect(x, y, 35, 27, style="DF")

        pdf.set_font("zh", "", 8)
        pdf.set_text_color(*GRAY)
        pdf.set_xy(x, y + 1)
        pdf.cell(35, 4, f'{dy["起始年龄"]}-{dy["结束年龄"]}岁', align="C")

        pdf.set_font("zh", "B", 16)
        pdf.set_text_color(*DARK_GOLD)
        pdf.set_xy(x, y + 5)
        pdf.cell(17, 10, dy["天干"], align="C")
        pdf.set_text_color(*DARK)
        pdf.set_xy(x + 17, y + 5)
        pdf.cell(18, 10, dy["地支"], align="C")

        pdf.set_font("zh", "", 7)
        pdf.set_text_color(*GRAY)
        pdf.set_xy(x, y + 17)
        pdf.cell(35, 4, f'{dy.get("起始年","")}-{dy.get("结束年","")}', align="C")

    rows = (len(bazi["da_yun"]) + 4) // 5
    pdf.set_y(dy_y + rows * 30 + 5)

    # 神煞
    if bazi.get("shen_sha"):
        pdf.section_title("神煞")
        pdf.set_font("zh", "", 10)
        for ss in bazi["shen_sha"]:
            pdf.set_text_color(123, 104, 238)
            pdf.cell(0, 6, f'{ss["name"]}（{ss["位置"]}·{ss["地支"]}）', new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

    # 运势K线数据
    if kline:
        pdf.add_page()
        pdf.section_title("运势K线数据")

        # 表头
        pdf.set_fill_color(*GOLD)
        pdf.set_text_color(*WHITE)
        pdf.set_font("zh", "B", 9)
        headers = ["年份", "运势指数", "趋势", "波动范围"]
        col_widths = [30, 30, 25, 40]
        for h, w in zip(headers, col_widths):
            pdf.cell(w, 7, h, border=1, align="C", fill=True)
        pdf.ln()

        # 数据行
        pdf.set_font("zh", "", 9)
        for i, k in enumerate(kline[:30]):
            if i % 2 == 0:
                pdf.set_fill_color(*LIGHT_BG)
            else:
                pdf.set_fill_color(*WHITE)

            pdf.set_text_color(*DARK)
            pdf.cell(col_widths[0], 6, k["date"], border=1, align="C", fill=True)
            pdf.cell(col_widths[1], 6, str(k["score"]), border=1, align="C", fill=True)

            if k["is_up"]:
                pdf.set_text_color(*RED)
                pdf.cell(col_widths[2], 6, "上升", border=1, align="C", fill=True)
            else:
                pdf.set_text_color(*GREEN)
                pdf.cell(col_widths[2], 6, "下降", border=1, align="C", fill=True)

            pdf.set_text_color(*DARK)
            pdf.cell(col_widths[3], 6, f'{k["low"]}-{k["high"]}', border=1, align="C", fill=True)
            pdf.ln()

        pdf.ln(3)
        pdf.set_font("zh", "", 8)
        pdf.set_text_color(*GRAY)
        pdf.multi_cell(0, 5, "运势指数说明：基于大运(40%)、流年(35%)、流月(15%)、神煞(10%)综合计算，范围0-100。红色=上升期，绿色=下降期。")

    # AI分析
    if analysis:
        pdf.add_page()
        pdf.section_title("AI智能分析")
        pdf.set_font("zh", "", 10)
        pdf.set_text_color(*DARK)
        pdf.multi_cell(0, 7, analysis)

    # 免责声明
    pdf.ln(10)
    pdf.set_draw_color(*GRAY)
    pdf.set_line_width(0.3)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("zh", "", 8)
    pdf.set_text_color(*GRAY)
    pdf.multi_cell(0, 5, "本报告由天机命理AI系统生成，仅供参考。命理分析基于传统命理学理论，不构成任何人生决策建议。")
    pdf.cell(0, 5, f'生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M")} | 天机命理', align="C")

    return bytes(pdf.output())


def save_report(pdf_bytes: bytes, filename: str = None) -> str:
    """保存PDF报告到本地"""
    os.makedirs(STATIC_DIR, exist_ok=True)
    if filename is None:
        filename = f"bazi_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = STATIC_DIR / filename
    with open(filepath, "wb") as f:
        f.write(pdf_bytes)
    return str(filepath)
