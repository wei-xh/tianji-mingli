"use client";
import { useState } from "react";
import { qimenApi, QimenRequest } from "@/lib/api";

interface PalaceData {
  gong: number;
  name: string;
  direction: string;
  element: string;
  dipan: string;
  tianpan: string;
  bamen: string;
  jiuxing: string;
  bashen: string;
  is_kongwang: boolean;
  is_mashen: boolean;
}

interface QimenResult {
  dun_type: string;
  ju: number;
  ju_name: string;
  day_gan: string;
  hour_gan: string;
  hour_zhi: string;
  hour_ganzhi: string;
  palaces: PalaceData[];
  kongwang: number[];
  mashen: string;
  zhi_fu: string;
  zhi_shi: string;
}

const GONG_LAYOUT = [
  [4, 9, 2],
  [3, 5, 7],
  [8, 1, 6],
];

export default function QimenPage() {
  const [form, setForm] = useState<QimenRequest>({
    year: new Date().getFullYear(),
    month: new Date().getMonth() + 1,
    day: new Date().getDate(),
    hour: new Date().getHours(),
    question: "",
  });
  const [result, setResult] = useState<QimenResult | null>(null);
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<"pan" | "ai">("pan");

  const handleCalculate = async () => {
    setLoading(true);
    try {
      const res = await qimenApi.calculate(form);
      setResult(res as QimenResult);
      setActiveTab("pan");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const res = await qimenApi.analyze(form);
      setAnalysis((res as { analysis: string }).analysis);
      setActiveTab("ai");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const getPalace = (gong: number): PalaceData | undefined => {
    return result?.palaces.find((p) => p.gong === gong);
  };

  const getElementColor = (element: string) => {
    const colors: Record<string, string> = {
      "金": "border-[#d4a853]/50", "木": "border-[#4ade80]/50",
      "水": "border-[#60a5fa]/50", "火": "border-[#f87171]/50", "土": "border-[#a3734a]/50",
    };
    return colors[element] || "border-[#2a3a4a]";
  };

  const inputCls = "w-full px-3 py-2.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] focus:border-[#d4a853] focus:outline-none";

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">
        <span className="text-[#d4a853]">奇门遁甲</span>
      </h1>

      {/* 输入 */}
      <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332] mb-8">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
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
        </div>
        <div className="mb-4">
          <label className="block text-xs text-[#6b7a8d] mb-1.5">所问之事（选填）</label>
          <input type="text" value={form.question || ""}
            onChange={(e) => setForm({ ...form, question: e.target.value })}
            placeholder="例如：出行、投资、考试..."
            className={inputCls} />
        </div>
        <div className="flex gap-3">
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
          <div className="flex gap-1 mb-6 border-b border-[#2a3a4a]">
            {[
              { key: "pan" as const, label: "奇门盘" },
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

          {activeTab === "pan" && (
            <div className="space-y-6">
              {/* 基本信息 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-sm">
                <span className="text-[#6b7a8d]">时柱：</span>
                <span className="text-[#d4a853] font-bold">{result.hour_ganzhi}</span>
                <span className="ml-4 text-[#6b7a8d]">局数：</span>
                <span className="text-[#d4a853] font-bold">{result.ju_name}</span>
                <span className="ml-4 text-[#6b7a8d]">值符：</span>
                <span className="text-[#d4a853] font-bold">{result.zhi_fu}</span>
                <span className="ml-4 text-[#6b7a8d]">值使：</span>
                <span className="text-[#d4a853] font-bold">{result.zhi_shi}</span>
              </div>

              {/* 九宫格 */}
              <div className="max-w-2xl mx-auto">
                <div className="grid grid-cols-3 gap-1">
                  {GONG_LAYOUT.flat().map((gong) => {
                    const p = getPalace(gong);
                    if (!p) return <div key={gong} className="p-2" />;
                    return (
                      <div key={gong}
                        className={`p-3 rounded-lg border-2 bg-[#1a2332] min-h-[140px] ${getElementColor(p.element)} ${
                          p.is_kongwang ? "opacity-60" : ""
                        }`}>
                        <div className="text-xs text-[#6b7a8d] mb-1 text-center">
                          {p.name} {p.direction}
                        </div>
                        <div className="text-xs text-[#c084fc] text-center mb-1">
                          {p.bashen}
                        </div>
                        <div className="text-sm text-[#d4a853] text-center font-bold mb-1">
                          {p.jiuxing}
                        </div>
                        <div className="flex justify-center gap-4 mb-1">
                          <div className="text-center">
                            <div className="text-xs text-[#6b7a8d]">天</div>
                            <div className="text-lg font-bold text-[#d4a853]">{p.tianpan}</div>
                          </div>
                          <div className="text-center">
                            <div className="text-xs text-[#6b7a8d]">地</div>
                            <div className="text-lg font-bold text-[#e8eaed]">{p.dipan}</div>
                          </div>
                        </div>
                        <div className="text-xs text-[#4ade80] text-center">
                          {p.bamen}
                        </div>
                        <div className="flex justify-center gap-1 mt-1">
                          {p.is_kongwang && (
                            <span className="text-xs px-1 bg-[#f87171]/20 text-[#f87171] rounded">空</span>
                          )}
                          {p.is_mashen && (
                            <span className="text-xs px-1 bg-[#60a5fa]/20 text-[#60a5fa] rounded">马</span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* 图例 */}
              <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332]">
                <h3 className="font-bold mb-2 text-sm">图例</h3>
                <div className="flex flex-wrap gap-4 text-xs text-[#6b7a8d]">
                  <span>天 = 天盘天干</span>
                  <span>地 = 地盘天干</span>
                  <span className="text-[#c084fc]">紫色 = 八神</span>
                  <span className="text-[#d4a853]">金色 = 九星</span>
                  <span className="text-[#4ade80]">绿色 = 八门</span>
                  <span className="text-[#f87171]">空 = 空亡</span>
                  <span className="text-[#60a5fa]">马 = 马星</span>
                </div>
              </div>
            </div>
          )}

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
                  <p className="text-lg mb-2">点击&ldquo;AI分析&rdquo;获取奇门盘解读</p>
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
