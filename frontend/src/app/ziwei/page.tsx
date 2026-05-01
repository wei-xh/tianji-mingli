"use client";
import { useState } from "react";
import { ziweiApi, ZiweiRequest } from "@/lib/api";

interface PalaceStar {
  name: string;
  type: string;
  brightness: string;
  sihua?: string;
}

interface DaYun {
  index: number;
  palace_name: string;
  dizhi: string;
  position: number;
  age_start: number;
  age_end: number;
  year_start: number;
  year_end: number;
  stars: string[];
}

interface ZiweiResult {
  input: { year: number; month: number; day: number; hour: number; gender: string };
  lunar: {
    year: number; month: number; day: number;
    year_gan_zhi: string; month_gan_zhi: string;
    day_gan_zhi: string; hour_gan_zhi: string;
  };
  ming_gong: { position: number; dizhi: string; tiangan: string; gan_zhi: string };
  shen_gong: { position: number; dizhi: string };
  wu_xing_ju: { wu_xing: string; ju_number: number; name: string };
  palaces: { name: string; position: number; dizhi: string }[];
  palace_stars: Record<string, PalaceStar[]>;
  si_hua: Record<string, { type: string; position: number }>;
  da_yun: DaYun[];
  liu_nian: { position: number; dizhi: string; stars: string[] };
  liu_yue: { position: number; dizhi: string };
  liu_ri: { position: number; dizhi: string };
  liu_shi: { position: number; dizhi: string };
  year_gan: string;
  year_zhi: string;
  day_gan: string;
  day_zhi: string;
}

const DIZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"];

// 四化颜色
const SIHUA_COLORS: Record<string, string> = {
  "化禄": "#4ade80",
  "化权": "#f87171",
  "化科": "#60a5fa",
  "化忌": "#9ca3af",
};

export default function ZiweiPage() {
  const [form, setForm] = useState<ZiweiRequest>({
    year: 1990, month: 1, day: 1, hour: 8, gender: 1,
  });
  const [isLunar, setIsLunar] = useState(false);
  const [result, setResult] = useState<ZiweiResult | null>(null);
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<"chart" | "dayun" | "liu" | "ai">("chart");
  const [selectedDaYun, setSelectedDaYun] = useState<number>(0);
  const [liuYear, setLiuYear] = useState<number>(new Date().getFullYear());

  const handleCalculate = async () => {
    setLoading(true);
    try {
      const res = await ziweiApi.calculate({ ...form, is_lunar: isLunar });
      setResult(res as ZiweiResult);
      setActiveTab("chart");
      setSelectedDaYun(0);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const res = await ziweiApi.analyze({ ...form, is_lunar: isLunar });
      setAnalysis((res as { analysis: string }).analysis);
      setActiveTab("ai");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const getBriColor = (bri: string) => {
    if (bri === "庙") return "text-[#d4a853]";
    if (bri === "旺") return "text-[#4ade80]";
    if (bri === "平") return "text-[#9aa5b4]";
    if (bri === "陷") return "text-[#f87171]";
    return "text-[#6b7a8d]";
  };

  const inputCls = "w-full px-3 py-2.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] focus:border-[#d4a853] focus:outline-none";

  // 获取当前选中大运的流年信息
  const getCurrentAge = () => {
    if (!result) return 0;
    return liuYear - result.lunar.year;
  };

  const getDaYunForYear = (year: number) => {
    if (!result) return null;
    return result.da_yun.find(dy => year >= dy.year_start && year <= dy.year_end);
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">
        <span className="text-[#d4a853]">紫微斗数</span>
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
            >阳历</button>
            <button
              onClick={() => setIsLunar(true)}
              className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                isLunar ? "bg-[#d4a853] text-[#0f1419]" : "text-[#9aa5b4] hover:text-[#e8eaed]"
              }`}
            >农历</button>
          </div>
          <span className="text-xs text-[#6b7a8d]">
            {isLunar ? "输入农历日期，系统自动转换为阳历计算" : "输入阳历(公历)日期"}
          </span>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">年</label>
            <input type="number" value={form.year}
              onChange={(e) => setForm({ ...form, year: +e.target.value })}
              className={inputCls} />
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">月</label>
            <input type="number" value={form.month} min={1} max={12}
              onChange={(e) => setForm({ ...form, month: +e.target.value })}
              className={inputCls} />
          </div>
          <div>
            <label className="block text-xs text-[#6b7a8d] mb-1.5">日</label>
            <input type="number" value={form.day} min={1} max={31}
              onChange={(e) => setForm({ ...form, day: +e.target.value })}
              className={inputCls} />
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
            <label className="block text-xs text-[#6b7a8d] mb-1.5">性别</label>
            <div className="flex bg-[#1e2d3d] rounded-xl border border-[#3a4f63] overflow-hidden">
              <button
                onClick={() => setForm({ ...form, gender: 1 })}
                className={`flex-1 py-2.5 text-sm font-medium transition-colors ${
                  form.gender === 1 ? "bg-[#d4a853] text-[#0f1419]" : "text-[#9aa5b4]"
                }`}
              >男</button>
              <button
                onClick={() => setForm({ ...form, gender: 0 })}
                className={`flex-1 py-2.5 text-sm font-medium transition-colors ${
                  form.gender === 0 ? "bg-[#c084fc] text-[#0f1419]" : "text-[#9aa5b4]"
                }`}
              >女</button>
            </div>
          </div>
        </div>
        <div className="flex gap-3 mt-4">
          <button onClick={handleCalculate} disabled={loading}
            className="px-6 py-2.5 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] disabled:opacity-50 transition-colors">
            {loading ? "排盘中..." : "开始排盘"}
          </button>
          <button onClick={handleAnalyze} disabled={loading || !result}
            className="px-6 py-2.5 border border-[#d4a853] text-[#d4a853] rounded-xl hover:bg-[#d4a853]/10 disabled:opacity-50 transition-colors">
            AI分析 (3积分)
          </button>
        </div>
      </div>

      {/* 结果 */}
      {result && (
        <>
          {/* Tab 导航 */}
          <div className="flex gap-1 mb-6 border-b border-[#2a3a4a]">
            {[
              { key: "chart" as const, label: "星盘" },
              { key: "dayun" as const, label: "大运" },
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

          {/* ====== 星盘 Tab ====== */}
          {activeTab === "chart" && (
            <div className="space-y-6">
              {/* 基本信息 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-sm">
                <div className="flex flex-wrap gap-x-6 gap-y-2">
                  <div>
                    <span className="text-[#6b7a8d]">农历：</span>
                    <span className="text-[#e8eaed]">{result.lunar.year_gan_zhi}年 {result.lunar.month_gan_zhi}月 {result.lunar.day_gan_zhi}日 {result.lunar.hour_gan_zhi}时</span>
                  </div>
                  <div>
                    <span className="text-[#6b7a8d]">命宫：</span>
                    <span className="text-[#d4a853] font-bold">{result.ming_gong.gan_zhi}</span>
                  </div>
                  <div>
                    <span className="text-[#6b7a8d]">身宫：</span>
                    <span className="text-[#d4a853] font-bold">{result.shen_gong.dizhi}</span>
                  </div>
                  <div>
                    <span className="text-[#6b7a8d]">五行局：</span>
                    <span className="text-[#d4a853] font-bold">{result.wu_xing_ju.name}</span>
                  </div>
                </div>
                {/* 四化 */}
                <div className="mt-3 pt-3 border-t border-[#2a3a4a]">
                  <span className="text-[#6b7a8d] mr-3">四化：</span>
                  {Object.entries(result.si_hua).map(([star, info]) => (
                    <span key={star} className="mr-3">
                      <span style={{ color: SIHUA_COLORS[info.type] }}>{info.type}</span>
                      <span className="text-[#e8eaed]"> {star}</span>
                      <span className="text-[#6b7a8d]">({DIZHI[info.position]})</span>
                    </span>
                  ))}
                </div>
              </div>

              {/* 十二宫星盘 - 4x3 布局 */}
              <div className="grid grid-cols-4 gap-2">
                {/* 按盘面位置排列: 巳午未申 / 辰___酉 / 卯___戌 / 寅丑子亥 */}
                {[5, 6, 7, 8, 4, 9, 3, 10, 2, 11, 1, 0].map((pos) => {
                  const palace = result.palaces.find(p => p.position === pos);
                  if (!palace) return null;
                  const stars = result.palace_stars[palace.name] || [];
                  const isMing = palace.name === "命宫";
                  const isShen = palace.position === result.shen_gong.position && !isMing;

                  return (
                    <div key={pos}
                      className={`p-3 rounded-xl border text-center min-h-[120px] transition-colors ${
                        isMing ? "border-[#d4a853] bg-[#d4a853]/10" :
                        isShen ? "border-[#c084fc] bg-[#c084fc]/10" :
                        "border-[#2a3a4a] bg-[#1a2332]"
                      }`}>
                      <div className="text-xs mb-1.5">
                        <span className={isMing ? "text-[#d4a853] font-bold" : isShen ? "text-[#c084fc] font-bold" : "text-[#6b7a8d]"}>
                          {palace.name}
                        </span>
                        <span className="text-[#3a4f63] ml-1">({palace.dizhi})</span>
                      </div>
                      <div className="space-y-0.5">
                        {stars.map((s) => (
                          <div key={s.name} className="flex items-center justify-center gap-1">
                            <span className={`text-sm font-bold ${
                              s.type === "主星" ? "text-[#d4a853]" : "text-[#c084fc]"
                            }`}>
                              {s.name}
                            </span>
                            {s.brightness && (
                              <span className={`text-xs ${getBriColor(s.brightness)}`}>
                                {s.brightness}
                              </span>
                            )}
                            {s.sihua && (
                              <span className="text-xs font-bold" style={{ color: SIHUA_COLORS[s.sihua] }}>
                                {s.sihua.replace("化", "")}
                              </span>
                            )}
                          </div>
                        ))}
                        {stars.length === 0 && (
                          <span className="text-xs text-[#3a4f63]">空宫</span>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* ====== 大运 Tab ====== */}
          {activeTab === "dayun" && (
            <div className="space-y-6">
              {/* 大运列表 - 横向滚动 */}
              <div className="flex gap-2 overflow-x-auto pb-2">
                {result.da_yun.map((dy, i) => (
                  <button key={i}
                    onClick={() => setSelectedDaYun(i)}
                    className={`flex-shrink-0 p-3 rounded-xl border text-center min-w-[100px] transition-colors ${
                      selectedDaYun === i
                        ? "border-[#d4a853] bg-[#d4a853]/10"
                        : "border-[#2a3a4a] bg-[#1a2332] hover:border-[#3a4f63]"
                    }`}>
                    <div className="text-xs text-[#6b7a8d]">第{dy.index}运</div>
                    <div className="text-lg font-bold text-[#d4a853] my-1">{dy.dizhi}</div>
                    <div className="text-xs text-[#9aa5b4]">{dy.palace_name}</div>
                    <div className="text-xs text-[#6b7a8d] mt-1">{dy.age_start}-{dy.age_end}岁</div>
                    <div className="text-xs text-[#6b7a8d]">{dy.year_start}-{dy.year_end}</div>
                  </button>
                ))}
              </div>

              {/* 选中大运详情 */}
              {result.da_yun[selectedDaYun] && (
                <div className="p-6 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                  <h3 className="text-lg font-bold text-[#d4a853] mb-4">
                    第{result.da_yun[selectedDaYun].index}大运 · {result.da_yun[selectedDaYun].dizhi} · {result.da_yun[selectedDaYun].palace_name}宫
                  </h3>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="text-[#6b7a8d]">年龄：</span>
                      <span className="text-[#e8eaed]">{result.da_yun[selectedDaYun].age_start} - {result.da_yun[selectedDaYun].age_end}岁</span>
                    </div>
                    <div>
                      <span className="text-[#6b7a8d]">年份：</span>
                      <span className="text-[#e8eaed]">{result.da_yun[selectedDaYun].year_start} - {result.da_yun[selectedDaYun].year_end}</span>
                    </div>
                    <div>
                      <span className="text-[#6b7a8d]">宫位：</span>
                      <span className="text-[#d4a853]">{result.da_yun[selectedDaYun].palace_name}</span>
                    </div>
                    <div>
                      <span className="text-[#6b7a8d]">地支：</span>
                      <span className="text-[#d4a853]">{result.da_yun[selectedDaYun].dizhi}</span>
                    </div>
                  </div>
                  {result.da_yun[selectedDaYun].stars.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-[#2a3a4a]">
                      <span className="text-[#6b7a8d] mr-2">星曜：</span>
                      {result.da_yun[selectedDaYun].stars.map(s => (
                        <span key={s} className="inline-block px-2 py-0.5 mr-1 mb-1 rounded bg-[#d4a853]/20 text-[#d4a853] text-sm">{s}</span>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* 大运十二宫盘面 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <h3 className="text-sm font-bold text-[#9aa5b4] mb-3">大运盘面</h3>
                <div className="grid grid-cols-4 gap-2">
                  {[5, 6, 7, 8, 4, 9, 3, 10, 2, 11, 1, 0].map((pos) => {
                    const dyAtPos = result.da_yun.find(dy => dy.position === pos);
                    const palace = result.palaces.find(p => p.position === pos);
                    const isSelected = dyAtPos && result.da_yun[selectedDaYun]?.position === pos;
                    return (
                      <div key={pos}
                        className={`p-2 rounded-lg border text-center text-xs ${
                          isSelected ? "border-[#d4a853] bg-[#d4a853]/10" : "border-[#2a3a4a]"
                        }`}>
                        <div className="text-[#6b7a8d]">{palace?.name}</div>
                        {dyAtPos && (
                          <div className="text-[#d4a853] font-bold mt-1">
                            {dyAtPos.dizhi} ({dyAtPos.age_start}-{dyAtPos.age_end})
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          )}

          {/* ====== 流年/流月/流日 Tab ====== */}
          {activeTab === "liu" && (
            <div className="space-y-6">
              {/* 流年选择 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <div className="flex items-center gap-4 mb-4">
                  <label className="text-sm text-[#6b7a8d]">流年：</label>
                  <input type="number" value={liuYear} min={1900} max={2100}
                    onChange={(e) => setLiuYear(+e.target.value)}
                    className="w-24 px-3 py-1.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-lg text-[#e8eaed] text-sm focus:border-[#d4a853] focus:outline-none" />
                  <span className="text-sm text-[#9aa5b4]">年</span>
                  <span className="text-sm text-[#6b7a8d] ml-2">
                    当前年龄：{getCurrentAge()}岁
                  </span>
                  {getDaYunForYear(liuYear) && (
                    <span className="text-sm text-[#d4a853]">
                      大运：{getDaYunForYear(liuYear)?.dizhi} {getDaYunForYear(liuYear)?.palace_name}宫
                    </span>
                  )}
                </div>

                {/* 流年信息 */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="p-3 rounded-lg bg-[#1e2d3d]">
                    <div className="text-xs text-[#6b7a8d] mb-1">流年宫位</div>
                    <div className="text-lg font-bold text-[#d4a853]">{result.liu_nian.dizhi}</div>
                    <div className="text-xs text-[#9aa5b4]">
                      {result.palaces.find(p => p.position === result.liu_nian.position)?.name || ""}宫
                    </div>
                  </div>
                  <div className="p-3 rounded-lg bg-[#1e2d3d]">
                    <div className="text-xs text-[#6b7a8d] mb-1">流月宫位</div>
                    <div className="text-lg font-bold text-[#c084fc]">{result.liu_yue.dizhi}</div>
                    <div className="text-xs text-[#9aa5b4]">
                      {result.palaces.find(p => p.position === result.liu_yue.position)?.name || ""}宫
                    </div>
                  </div>
                  <div className="p-3 rounded-lg bg-[#1e2d3d]">
                    <div className="text-xs text-[#6b7a8d] mb-1">流日宫位</div>
                    <div className="text-lg font-bold text-[#60a5fa]">{result.liu_ri.dizhi}</div>
                    <div className="text-xs text-[#9aa5b4]">
                      {result.palaces.find(p => p.position === result.liu_ri.position)?.name || ""}宫
                    </div>
                  </div>
                  <div className="p-3 rounded-lg bg-[#1e2d3d]">
                    <div className="text-xs text-[#6b7a8d] mb-1">流时宫位</div>
                    <div className="text-lg font-bold text-[#9aa5b4]">{result.liu_shi.dizhi}</div>
                    <div className="text-xs text-[#9aa5b4]">
                      {result.palaces.find(p => p.position === result.liu_shi.position)?.name || ""}宫
                    </div>
                  </div>
                </div>

                {/* 流年星曜 */}
                {result.liu_nian.stars.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-[#2a3a4a]">
                    <span className="text-xs text-[#6b7a8d] mr-2">流年星曜：</span>
                    {result.liu_nian.stars.map(s => (
                      <span key={s} className="inline-block px-2 py-0.5 mr-1 mb-1 rounded bg-[#d4a853]/20 text-[#d4a853] text-sm">{s}</span>
                    ))}
                  </div>
                )}
              </div>

              {/* 流年盘面标注 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <h3 className="text-sm font-bold text-[#9aa5b4] mb-3">流年盘面</h3>
                <div className="grid grid-cols-4 gap-2">
                  {[5, 6, 7, 8, 4, 9, 3, 10, 2, 11, 1, 0].map((pos) => {
                    const palace = result.palaces.find(p => p.position === pos);
                    const isLiuNian = result.liu_nian.position === pos;
                    const isLiuYue = result.liu_yue.position === pos;
                    const isLiuRi = result.liu_ri.position === pos;
                    const stars = palace ? result.palace_stars[palace.name] || [] : [];
                    return (
                      <div key={pos}
                        className={`p-2 rounded-lg border text-center min-h-[80px] ${
                          isLiuNian ? "border-[#d4a853] bg-[#d4a853]/10" :
                          isLiuYue ? "border-[#c084fc] bg-[#c084fc]/10" :
                          "border-[#2a3a4a]"
                        }`}>
                        <div className="text-xs text-[#6b7a8d]">{palace?.name}({palace?.dizhi})</div>
                        {isLiuNian && <div className="text-xs text-[#d4a853] font-bold mt-0.5">流年</div>}
                        {isLiuYue && <div className="text-xs text-[#c084fc] font-bold mt-0.5">流月</div>}
                        {isLiuRi && <div className="text-xs text-[#60a5fa] font-bold mt-0.5">流日</div>}
                        <div className="mt-1">
                          {stars.slice(0, 2).map(s => (
                            <span key={s.name} className="text-xs text-[#d4a853]">{s.name} </span>
                          ))}
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="flex gap-4 mt-3 text-xs">
                  <span><span className="inline-block w-3 h-3 rounded bg-[#d4a853]/30 border border-[#d4a853] mr-1"></span>流年</span>
                  <span><span className="inline-block w-3 h-3 rounded bg-[#c084fc]/30 border border-[#c084fc] mr-1"></span>流月</span>
                  <span><span className="inline-block w-3 h-3 rounded bg-[#60a5fa]/30 border border-[#60a5fa] mr-1"></span>流日</span>
                </div>
              </div>
            </div>
          )}

          {/* ====== AI分析 Tab ====== */}
          {activeTab === "ai" && (
            <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
              {analysis ? (
                <div className="prose prose-invert max-w-none">
                  {analysis.split("\n").map((line, i) => (
                    <p key={i} className="text-[#9aa5b4] leading-relaxed">{line}</p>
                  ))}
                </div>
              ) : (
                <div className="text-center text-[#6b7a8d] py-12">
                  <p className="text-lg mb-2">点击&ldquo;AI分析&rdquo;获取紫微命盘解读</p>
                  <p className="text-sm">需要3积分</p>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
