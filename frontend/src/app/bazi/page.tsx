"use client";
import { useState } from "react";
import { baziApi, reportApi, BaziRequest } from "@/lib/api";
import KLineChart from "@/components/charts/KLineChart";

function renderMarkdown(text: string) {
  const lines = text.split("\n");
  const elements: React.ReactNode[] = [];
  let listItems: string[] = [];

  const flushList = () => {
    if (listItems.length > 0) {
      elements.push(
        <ul key={`ul-${elements.length}`} className="list-disc list-inside space-y-1 mb-3 text-[#9aa5b4]">
          {listItems.map((item, j) => (
            <li key={j} className="leading-relaxed" dangerouslySetInnerHTML={{ __html: formatInline(item) }} />
          ))}
        </ul>
      );
      listItems = [];
    }
  };

  const formatInline = (s: string) =>
    s.replace(/\*\*(.+?)\*\*/g, '<strong class="text-[#e8eaed] font-semibold">$1</strong>');

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) {
      flushList();
      continue;
    }
    if (line.startsWith("### ")) {
      flushList();
      elements.push(
        <h3 key={`h3-${i}`} className="text-lg font-bold text-[#d4a853] mt-6 mb-3 border-b border-[#2a3a4a] pb-2">
          {line.replace("### ", "")}
        </h3>
      );
    } else if (line.startsWith("## ")) {
      flushList();
      elements.push(
        <h2 key={`h2-${i}`} className="text-xl font-bold text-[#d4a853] mt-6 mb-3">
          {line.replace("## ", "")}
        </h2>
      );
    } else if (line.startsWith("* ") || line.startsWith("- ")) {
      listItems.push(line.replace(/^[*-]\s+/, ""));
    } else if (/^\d+\.\s/.test(line)) {
      flushList();
      elements.push(
        <p key={`ol-${i}`} className="text-[#9aa5b4] leading-relaxed mb-2 ml-4" dangerouslySetInnerHTML={{ __html: formatInline(line) }} />
      );
    } else {
      flushList();
      elements.push(
        <p key={`p-${i}`} className="text-[#9aa5b4] leading-relaxed mb-2" dangerouslySetInnerHTML={{ __html: formatInline(line) }} />
      );
    }
  }
  flushList();
  return elements;
}

const CITIES_BY_PROVINCE: Record<string, string[]> = {
  "北京": ["北京"], "上海": ["上海"], "天津": ["天津"], "重庆": ["重庆"],
  "河北": ["石家庄", "唐山", "保定", "邯郸", "张家口", "沧州", "廊坊", "邢台", "承德", "秦皇岛", "衡水"],
  "山西": ["太原", "大同", "临汾", "运城", "长治", "晋城", "忻州", "晋中", "朔州", "阳泉", "吕梁"],
  "内蒙古": ["呼和浩特", "包头", "鄂尔多斯", "赤峰", "呼伦贝尔", "通辽", "乌兰察布", "巴彦淖尔", "乌海"],
  "辽宁": ["沈阳", "大连", "鞍山", "抚顺", "本溪", "丹东", "锦州", "营口", "阜新", "辽阳", "盘锦", "铁岭", "朝阳", "葫芦岛"],
  "吉林": ["长春", "吉林", "四平", "通化", "松原", "延边", "白城", "白山", "辽源"],
  "黑龙江": ["哈尔滨", "齐齐哈尔", "大庆", "牡丹江", "佳木斯", "绥化", "鸡西", "双鸭山", "鹤岗", "黑河", "伊春"],
  "江苏": ["南京", "苏州", "无锡", "常州", "徐州", "南通", "连云港", "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁"],
  "浙江": ["杭州", "宁波", "温州", "绍兴", "嘉兴", "金华", "台州", "湖州", "衢州", "舟山", "丽水"],
  "安徽": ["合肥", "芜湖", "蚌埠", "淮南", "马鞍山", "安庆", "阜阳", "六安", "宿州", "亳州", "滁州", "宣城", "铜陵", "黄山"],
  "福建": ["福州", "厦门", "泉州", "漳州", "莆田", "龙岩", "三明", "南平", "宁德"],
  "江西": ["南昌", "赣州", "九江", "上饶", "吉安", "抚州", "景德镇", "萍乡", "新余", "鹰潭", "宜春"],
  "山东": ["济南", "青岛", "烟台", "潍坊", "临沂", "济宁", "淄博", "威海", "德州", "聊城", "泰安", "菏泽", "枣庄", "日照", "滨州", "东营"],
  "河南": ["郑州", "洛阳", "南阳", "许昌", "新乡", "周口", "商丘", "信阳", "驻马店", "焦作", "平顶山", "安阳", "开封", "濮阳", "鹤壁", "漯河", "三门峡"],
  "湖北": ["武汉", "宜昌", "襄阳", "荆州", "黄冈", "十堰", "孝感", "荆门", "鄂州", "黄石", "咸宁", "随州", "恩施"],
  "湖南": ["长沙", "岳阳", "常德", "衡阳", "株洲", "湘潭", "邵阳", "郴州", "永州", "益阳", "娄底", "怀化", "张家界", "湘西"],
  "广东": ["广州", "深圳", "东莞", "佛山", "珠海", "中山", "惠州", "江门", "汕头", "湛江", "茂名", "肇庆", "揭阳", "梅州", "清远", "韶关", "潮州", "河源", "阳江", "汕尾", "云浮"],
  "广西": ["南宁", "柳州", "桂林", "玉林", "梧州", "百色", "钦州", "贵港", "北海", "防城港", "河池", "来宾", "崇左", "贺州"],
  "海南": ["海口", "三亚", "儋州", "琼海", "万宁"],
  "四川": ["成都", "绵阳", "德阳", "宜宾", "南充", "达州", "泸州", "乐山", "内江", "自贡", "遂宁", "广安", "眉山", "攀枝花", "广元", "雅安", "巴中", "资阳"],
  "贵州": ["贵阳", "遵义", "毕节", "铜仁", "黔南", "黔东南", "黔西南", "六盘水", "安顺"],
  "云南": ["昆明", "曲靖", "大理", "红河", "玉溪", "楚雄", "文山", "普洱", "昭通", "保山", "临沧", "丽江", "西双版纳", "德宏"],
  "西藏": ["拉萨", "日喀则", "昌都", "林芝", "山南", "那曲"],
  "陕西": ["西安", "咸阳", "宝鸡", "渭南", "汉中", "延安", "榆林", "安康", "商洛", "铜川"],
  "甘肃": ["兰州", "天水", "白银", "庆阳", "平凉", "酒泉", "张掖", "武威", "定西", "陇南", "金昌", "嘉峪关"],
  "青海": ["西宁", "海东", "海西", "海南", "海北"],
  "宁夏": ["银川", "吴忠", "固原", "中卫", "石嘴山"],
  "新疆": ["乌鲁木齐", "昌吉", "伊犁", "阿克苏", "喀什", "哈密", "吐鲁番", "巴音郭楞", "阿勒泰", "塔城", "和田"],
  "台湾": ["台北", "高雄", "台中"],
  "香港": ["香港"], "澳门": ["澳门"],
};

const LUNAR_MONTHS = ["正月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "冬月", "腊月"];
const LUNAR_DAYS = [
  "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
  "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
  "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十",
];

interface BaziResult {
  input: { birth_time: string; true_solar_time: string; city: string; gender: string };
  si_zhu: {
    year: { gan: string; zhi: string; gan_wx: string; zhi_wx: string };
    month: { gan: string; zhi: string; gan_wx: string; zhi_wx: string };
    day: { gan: string; zhi: string; gan_wx: string; zhi_wx: string };
    hour: { gan: string; zhi: string; gan_wx: string; zhi_wx: string };
  };
  shi_shen: { year: string; month: string; day: string; hour: string };
  na_yin: { year: string; month: string; day: string; hour: string };
  cang_gan: { year: string[]; month: string[]; day: string[]; hour: string[] };
  wu_xing: Record<string, number>;
  ri_zhu: string;
  da_yun: { 序: number; 天干: string; 地支: string; 五行干: string; 五行支: string; 起始年龄: number; 结束年龄: number; 起始年: number; 结束年: number }[];
  shen_sha: { name: string; 位置: string; 地支: string }[];
}

interface KLineData {
  date: string;
  open: number;
  close: number;
  high: number;
  low: number;
  is_up: boolean;
  score: number;
}

export default function BaziPage() {
  const [form, setForm] = useState<BaziRequest>({
    year: 1990, month: 1, day: 1, hour: 8, minute: 0, city: "北京", gender: 1,
  });
  const [isLunar, setIsLunar] = useState(false);
  const [selectedProvince, setSelectedProvince] = useState("北京");
  const [bazi, setBazi] = useState<BaziResult | null>(null);
  const [kline, setKline] = useState<KLineData[]>([]);
  const [analysis, setAnalysis] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<"chart" | "kline" | "liu" | "ai">("chart");
  const [liuYear, setLiuYear] = useState<number>(new Date().getFullYear());
  const [liuMonth, setLiuMonth] = useState<number>(new Date().getMonth() + 1);
  const [liuDay, setLiuDay] = useState<number>(new Date().getDate());
  const [liuNianData, setLiuNianData] = useState<Record<string, unknown> | null>(null);
  const [liuYueData, setLiuYueData] = useState<Record<string, unknown> | null>(null);
  const [liuRiData, setLiuRiData] = useState<Record<string, unknown> | null>(null);
  const [liuLoading, setLiuLoading] = useState(false);

  const handleCalculate = async () => {
    setLoading(true);
    try {
      const reqData = { ...form, is_lunar: isLunar };
      const [baziRes, klineRes] = await Promise.all([
        baziApi.calculate(reqData),
        baziApi.kline({ ...reqData, start_year: form.year, end_year: form.year + 60, granularity: "year" }),
      ]);
      setBazi(baziRes as BaziResult);
      setKline((klineRes as { kline: KLineData[] }).kline);
      setActiveTab("chart");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    setAnalysis("");
    setActiveTab("ai");
    try {
      const res = await baziApi.analyze({ ...form, is_lunar: isLunar });
      setAnalysis((res as { analysis: string }).analysis || "分析失败，请稍后重试");
    } catch (e: unknown) {
      setAnalysis("分析请求失败: " + (e instanceof Error ? e.message : "未知错误"));
    }
    setAnalyzing(false);
  };

  const handleLiuFetch = async () => {
    setLiuLoading(true);
    try {
      const reqBase = { ...form, is_lunar: isLunar };
      const [ln, ly, lr] = await Promise.all([
        baziApi.liuNian({ ...reqBase, target_year: liuYear }),
        baziApi.liuYue({ ...reqBase, target_year: liuYear }),
        baziApi.liuRi({ ...reqBase, target_year: liuYear, target_month: liuMonth, target_day: liuDay }),
      ]);
      setLiuNianData(ln as Record<string, unknown>);
      setLiuYueData(ly as Record<string, unknown>);
      setLiuRiData(lr as Record<string, unknown>);
    } catch (e) {
      console.error(e);
    }
    setLiuLoading(false);
  };

  const handleDownloadPDF = async () => {
    setLoading(true);
    try {
      await reportApi.bazi({ ...form, is_lunar: isLunar });
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const inputCls = "w-full px-3 py-2.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] focus:border-[#d4a853] focus:outline-none";

  const WX_COLORS: Record<string, string> = {
    金: "bg-[#d4a853]", 木: "bg-[#4ade80]", 水: "bg-[#60a5fa]",
    火: "bg-[#f87171]", 土: "bg-[#a3734a]",
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">
        <span className="text-[#d4a853]">八字</span>排盘 · 运势K线
      </h1>

      {/* 输入表单 */}
      <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332] mb-8">
        {/* 阳历/农历切换 */}
        <div className="flex items-center gap-4 mb-4">
          <div className="flex bg-[#1e2d3d] rounded-xl p-1 border border-[#3a4f63]">
            <button
              onClick={() => setIsLunar(false)}
              className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                !isLunar ? "bg-[#d4a853] text-[#0f1419]" : "text-[#9aa5b4] hover:text-[#e8eaed]"
              }`}
            >
              阳历
            </button>
            <button
              onClick={() => setIsLunar(true)}
              className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                isLunar ? "bg-[#d4a853] text-[#0f1419]" : "text-[#9aa5b4] hover:text-[#e8eaed]"
              }`}
            >
              农历
            </button>
          </div>
          <span className="text-xs text-[#6b7a8d]">
            {isLunar ? "输入农历日期，系统自动转换为阳历计算" : "输入阳历(公历)日期"}
          </span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">年</label>
            <input type="number" value={form.year}
              onChange={(e) => setForm({ ...form, year: +e.target.value })}
              className={inputCls} />
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">{isLunar ? "农历月" : "月"}</label>
            {isLunar ? (
              <select value={form.month}
                onChange={(e) => setForm({ ...form, month: +e.target.value })}
                className={inputCls}>
                {LUNAR_MONTHS.map((m, i) => (
                  <option key={i + 1} value={i + 1}>{m}</option>
                ))}
              </select>
            ) : (
              <input type="number" value={form.month} min={1} max={12}
                onChange={(e) => setForm({ ...form, month: +e.target.value })}
                className={inputCls} />
            )}
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">{isLunar ? "农历日" : "日"}</label>
            {isLunar ? (
              <select value={form.day}
                onChange={(e) => setForm({ ...form, day: +e.target.value })}
                className={inputCls}>
                {LUNAR_DAYS.map((d, i) => (
                  <option key={i + 1} value={i + 1}>{d}</option>
                ))}
              </select>
            ) : (
              <input type="number" value={form.day} min={1} max={31}
                onChange={(e) => setForm({ ...form, day: +e.target.value })}
                className={inputCls} />
            )}
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">时</label>
            <select value={form.hour}
              onChange={(e) => setForm({ ...form, hour: +e.target.value })}
              className={inputCls}>
              {Array.from({ length: 24 }, (_, i) => (
                <option key={i} value={i}>{i}时</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">分</label>
            <input type="number" value={form.minute} min={0} max={59}
              onChange={(e) => setForm({ ...form, minute: +e.target.value })}
              className={inputCls} />
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">出生地</label>
            <div className="flex gap-1">
              <select value={selectedProvince}
                onChange={(e) => {
                  const prov = e.target.value;
                  setSelectedProvince(prov);
                  const cities = CITIES_BY_PROVINCE[prov];
                  if (cities && cities.length > 0) setForm({ ...form, city: cities[0] });
                }}
                className={inputCls + " text-sm"}>
                {Object.keys(CITIES_BY_PROVINCE).map((prov) => (
                  <option key={prov} value={prov}>{prov}</option>
                ))}
              </select>
              <select value={form.city || ""}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className={inputCls + " text-sm"}>
                {(CITIES_BY_PROVINCE[selectedProvince] || []).map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">性别</label>
            <div className="flex bg-[#1e2d3d] rounded-xl border border-[#3a4f63] overflow-hidden">
              <button
                onClick={() => setForm({ ...form, gender: 1 })}
                className={`flex-1 py-2.5 text-sm font-medium transition-colors ${
                  form.gender === 1 ? "bg-[#d4a853] text-[#0f1419]" : "text-[#9aa5b4]"
                }`}
              >
                男
              </button>
              <button
                onClick={() => setForm({ ...form, gender: 0 })}
                className={`flex-1 py-2.5 text-sm font-medium transition-colors ${
                  form.gender === 0 ? "bg-[#c084fc] text-[#0f1419]" : "text-[#9aa5b4]"
                }`}
              >
                女
              </button>
            </div>
          </div>
        </div>
        <div className="flex gap-3 mt-4">
          <button onClick={handleCalculate} disabled={loading}
            className="px-6 py-2.5 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] disabled:opacity-50 transition-colors">
            {loading ? "排盘中..." : "开始排盘"}
          </button>
          <button onClick={handleAnalyze} disabled={loading || analyzing || !bazi}
            className="px-6 py-2.5 border border-[#d4a853] text-[#d4a853] rounded-xl hover:bg-[#d4a853]/10 disabled:opacity-50 transition-colors">
            {analyzing ? "分析中..." : "AI深度分析 (2积分)"}
          </button>
          <button onClick={handleDownloadPDF} disabled={loading || !bazi}
            className="px-6 py-2.5 border border-[#c084fc] text-[#c084fc] rounded-xl hover:bg-[#c084fc]/10 disabled:opacity-50 transition-colors">
            下载PDF报告 (5积分)
          </button>
        </div>
      </div>

      {/* 结果区域 */}
      {bazi && (
        <>
          {/* Tab切换 */}
          <div className="flex gap-1 mb-6 border-b border-[#2a3a4a]">
            {[
              { key: "chart" as const, label: "八字排盘" },
              { key: "kline" as const, label: "运势K线" },
              { key: "liu" as const, label: "流年/流月/流日" },
              { key: "ai" as const, label: "AI分析" },
            ].map((tab) => (
              <button key={tab.key} onClick={() => setActiveTab(tab.key)}
                className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab.key
                    ? "border-[#d4a853] text-[#d4a853]"
                    : "border-transparent text-[#6b7a8d] hover:text-[#9aa5b4]"
                }`}>
                {tab.label}
              </button>
            ))}
          </div>

          {/* 八字盘面 */}
          {activeTab === "chart" && (
            <div className="space-y-6">
              {/* 基本信息 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-sm">
                <span className="text-[#6b7a8d]">出生:</span> {bazi.input.birth_time}
                <span className="ml-4 text-[#6b7a8d]">真太阳时:</span> {bazi.input.true_solar_time}
                <span className="ml-4 text-[#6b7a8d]">地点:</span> {bazi.input.city}
                <span className="ml-4 text-[#6b7a8d]">性别:</span> {bazi.input.gender}
              </div>

              {/* 四柱 */}
              <div className="grid grid-cols-4 gap-4">
                {[
                  { label: "年柱", ...bazi.si_zhu.year, ss: bazi.shi_shen.year, ny: bazi.na_yin.year, cg: bazi.cang_gan.year },
                  { label: "月柱", ...bazi.si_zhu.month, ss: bazi.shi_shen.month, ny: bazi.na_yin.month, cg: bazi.cang_gan.month },
                  { label: "日柱", ...bazi.si_zhu.day, ss: bazi.shi_shen.day, ny: bazi.na_yin.day, cg: bazi.cang_gan.day },
                  { label: "时柱", ...bazi.si_zhu.hour, ss: bazi.shi_shen.hour, ny: bazi.na_yin.hour, cg: bazi.cang_gan.hour },
                ].map((col) => (
                  <div key={col.label} className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-center">
                    <div className="text-xs text-[#6b7a8d] mb-2">{col.label}</div>
                    <div className="text-xs text-[#c084fc] mb-1">{col.ss}</div>
                    <div className="text-3xl font-bold text-[#d4a853] mb-1">{col.gan}</div>
                    <div className="text-3xl font-bold text-[#e8eaed] mb-2">{col.zhi}</div>
                    <div className="text-xs text-[#9aa5b4]">{col.gan_wx} {col.zhi_wx}</div>
                    <div className="text-xs text-[#6b7a8d] mt-1">藏: {col.cg.join(" ")}</div>
                    <div className="text-xs text-[#6b7a8d] mt-1">{col.ny}</div>
                  </div>
                ))}
              </div>

              {/* 五行统计 */}
              <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <h3 className="font-bold mb-3">五行统计</h3>
                <div className="flex gap-4">
                  {Object.entries(bazi.wu_xing).map(([wx, count]) => (
                    <div key={wx} className="flex-1 text-center">
                      <div className="text-sm text-[#9aa5b4] mb-1">{wx}</div>
                      <div className="h-20 flex items-end justify-center">
                        <div className={`w-8 ${WX_COLORS[wx]} rounded-t transition-all`} style={{ height: `${count * 20}%` }} />
                      </div>
                      <div className="text-lg font-bold mt-1">{count}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 大运 */}
              <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <h3 className="font-bold mb-3">大运</h3>
                <div className="overflow-x-auto">
                  <div className="flex gap-2 min-w-max">
                    {bazi.da_yun.map((dy) => (
                      <div key={dy.序} className="p-3 bg-[#1e2d3d] rounded-lg text-center min-w-[80px] hover:bg-[#253545] transition-colors cursor-pointer">
                        <div className="text-xs text-[#6b7a8d]">{dy.起始年龄}-{dy.结束年龄}岁</div>
                        <div className="text-xs text-[#6b7a8d]">{dy.起始年}-{dy.结束年}</div>
                        <div className="text-xl font-bold text-[#d4a853] mt-1">{dy.天干}</div>
                        <div className="text-xl font-bold text-[#e8eaed]">{dy.地支}</div>
                        <div className="text-xs text-[#9aa5b4] mt-1">{dy.五行干}{dy.五行支}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* 神煞 */}
              {bazi.shen_sha.length > 0 && (
                <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                  <h3 className="font-bold mb-3">神煞</h3>
                  <div className="flex flex-wrap gap-2">
                    {bazi.shen_sha.map((ss, i) => (
                      <span key={i} className="px-3 py-1 bg-[#c084fc]/20 text-[#c084fc] rounded-full text-sm">
                        {ss.name} ({ss.位置}·{ss.地支})
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* K线图 */}
          {activeTab === "kline" && (
            <div className="space-y-4">
              <KLineChart data={kline} title={`${bazi.input.gender}命运势K线 (${bazi.si_zhu.day.gan}${bazi.si_zhu.day.zhi}日主)`} />
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-sm text-[#6b7a8d]">
                <p>运势指数说明: 基于大运(40%)、流年(35%)、流月(15%)、神煞(10%)综合计算，范围0-100。</p>
                <p className="mt-1">红色K线代表运势上升期，绿色代表下降期。均线(金色)反映整体趋势。</p>
              </div>
            </div>
          )}

          {/* 流年/流月/流日 */}
          {activeTab === "liu" && (
            <div className="space-y-6">
              {/* 选择器 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <div className="flex flex-wrap items-end gap-4">
                  <div>
                    <label className="block text-xs text-[#6b7a8d] mb-1.5">流年</label>
                    <input type="number" value={liuYear} min={1900} max={2100}
                      onChange={(e) => setLiuYear(+e.target.value)}
                      className="w-24 px-3 py-1.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-lg text-[#e8eaed] text-sm focus:border-[#d4a853] focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-xs text-[#6b7a8d] mb-1.5">流月(年)</label>
                    <span className="text-sm text-[#9aa5b4]">同流年</span>
                  </div>
                  <div>
                    <label className="block text-xs text-[#6b7a8d] mb-1.5">流日</label>
                    <div className="flex gap-1">
                      <select value={liuMonth}
                        onChange={(e) => setLiuMonth(+e.target.value)}
                        className="w-20 px-2 py-1.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-lg text-[#e8eaed] text-sm focus:border-[#d4a853] focus:outline-none">
                        {Array.from({ length: 12 }, (_, i) => (
                          <option key={i + 1} value={i + 1}>{i + 1}月</option>
                        ))}
                      </select>
                      <select value={liuDay}
                        onChange={(e) => setLiuDay(+e.target.value)}
                        className="w-20 px-2 py-1.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-lg text-[#e8eaed] text-sm focus:border-[#d4a853] focus:outline-none">
                        {Array.from({ length: 31 }, (_, i) => (
                          <option key={i + 1} value={i + 1}>{i + 1}日</option>
                        ))}
                      </select>
                    </div>
                  </div>
                  <button onClick={handleLiuFetch} disabled={liuLoading}
                    className="px-5 py-1.5 bg-[#d4a853] text-[#0f1419] font-bold rounded-lg hover:bg-[#e0b96a] disabled:opacity-50 transition-colors text-sm">
                    {liuLoading ? "查询中..." : "查询"}
                  </button>
                </div>
              </div>

              {/* 流年详情 */}
              {liuNianData && (() => {
                const ln = liuNianData.liu_nian as Record<string, unknown>;
                const baziData = liuNianData.bazi as Record<string, unknown>;
                const siZhu = baziData?.si_zhu as Record<string, Record<string, string>>;
                return (
                  <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                    <h3 className="text-lg font-bold text-[#d4a853] mb-4">
                      {liuYear}年 流年详批
                    </h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">流年干支</div>
                        <div className="text-2xl font-bold text-[#d4a853]">{ln?.["流年干支"] as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">十神</div>
                        <div className="text-lg font-bold text-[#c084fc]">{ln?.["流年十神"] as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">纳音</div>
                        <div className="text-lg font-bold text-[#9aa5b4]">{ln?.["流年纳音"] as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">五行</div>
                        <div className="text-lg font-bold text-[#60a5fa]">{ln?.["流年天干五行"] as string}{ln?.["流年地支五行"] as string}</div>
                      </div>
                    </div>
                    {/* 流年地支藏干 */}
                    <div className="mb-4">
                      <span className="text-xs text-[#6b7a8d] mr-2">地支藏干：</span>
                      {((ln?.["流年地支藏干"] as Array<Record<string, string>>) || []).map((cg, i) => (
                        <span key={i} className="inline-block px-2 py-0.5 mr-1 mb-1 rounded bg-[#1e2d3d] text-sm">
                          <span className="text-[#d4a853]">{cg.干}</span>
                          <span className="text-[#6b7a8d]">({cg.五行}·{cg.十神})</span>
                        </span>
                      ))}
                    </div>
                    {/* 命局关系 */}
                    {((ln?.["命局关系"] as string[]) || []).length > 0 && (
                      <div className="pt-3 border-t border-[#2a3a4a]">
                        <div className="text-xs text-[#6b7a8d] mb-2">命局关系：</div>
                        {((ln?.["命局关系"] as string[]) || []).map((r, i) => (
                          <div key={i} className="text-sm text-[#f87171] mb-1">- {r}</div>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })()}

              {/* 流月详情 */}
              {liuYueData && (() => {
                const months = liuYueData.liu_yue as Array<Record<string, unknown>>;
                return (
                  <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                    <h3 className="text-lg font-bold text-[#d4a853] mb-4">
                      {liuYear}年 流月一览
                    </h3>
                    <div className="grid grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
                      {(months || []).map((m) => (
                        <div key={m.month as number} className="p-3 bg-[#1e2d3d] rounded-lg text-center hover:bg-[#253545] transition-colors">
                          <div className="text-xs text-[#6b7a8d]">{m.month_name as string}</div>
                          <div className="text-lg font-bold text-[#d4a853] mt-1">{m.干支 as string}</div>
                          <div className="text-xs text-[#c084fc]">{m.十神 as string}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })()}

              {/* 流日详情 */}
              {liuRiData && (() => {
                const ri = liuRiData.liu_ri as Record<string, unknown>;
                return (
                  <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                    <h3 className="text-lg font-bold text-[#d4a853] mb-4">
                      流日详情 · {ri?.year as number}年{ri?.month as number}月{ri?.day as number}日
                    </h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">日柱干支</div>
                        <div className="text-2xl font-bold text-[#d4a853]">{ri?.干支 as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">十神</div>
                        <div className="text-lg font-bold text-[#c084fc]">{ri?.十神 as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">五行</div>
                        <div className="text-lg font-bold text-[#60a5fa]">{ri?.天干五行 as string}{ri?.地支五行 as string}</div>
                      </div>
                      <div className="p-3 bg-[#1e2d3d] rounded-lg">
                        <div className="text-xs text-[#6b7a8d]">纳音</div>
                        <div className="text-lg font-bold text-[#9aa5b4]">{ri?.纳音 as string}</div>
                      </div>
                    </div>
                  </div>
                );
              })()}

              {!liuNianData && !liuLoading && (
                <div className="text-center text-[#6b7a8d] py-12">
                  <p className="text-lg mb-2">选择年份后点击&ldquo;查询&rdquo;</p>
                  <p className="text-sm">查看流年、流月、流日运势详情</p>
                </div>
              )}
            </div>
          )}

          {/* AI分析 */}
          {activeTab === "ai" && (
            <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
              {analyzing ? (
                <div className="text-center py-16">
                  <div className="inline-flex items-center gap-3 text-[#d4a853]">
                    <svg className="animate-spin h-6 w-6" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    <span className="text-lg font-medium">AI正在分析中····</span>
                  </div>
                  <p className="text-[#6b7a8d] text-sm mt-3">深度命理分析需要较长时间，请耐心等待</p>
                </div>
              ) : analysis ? (
                <div className="prose prose-invert max-w-none">
                  {renderMarkdown(analysis)}
                </div>
              ) : (
                <div className="text-center text-[#6b7a8d] py-12">
                  <p className="text-lg mb-2">点击&ldquo;AI深度分析&rdquo;获取命理分析报告</p>
                  <p className="text-sm">需要2积分</p>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
