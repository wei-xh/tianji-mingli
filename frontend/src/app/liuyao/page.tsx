"use client";
import { useState } from "react";
import { liuyaoApi, LiuyaoRequest } from "@/lib/api";

interface YaoData {
  position: number;
  name: string;
  yinyang: string;
  symbol: string;
  is_dong: boolean;
  gan: string;
  zhi: string;
  zhi_wx: string;
  qin: string;
  is_shi: boolean;
  is_ying: boolean;
  liu_shen: string;
}

interface LiuyaoResult {
  gua: {
    name: string;
    upper: { name: string; symbol: string; nature: string };
    lower: { name: string; symbol: string; nature: string };
  };
  bian_gua: {
    name: string;
    upper: { name: string; symbol: string };
    lower: { name: string; symbol: string };
  };
  dong_yao: number[];
  shi_yao: number;
  ying_yao: number;
  yao_list: YaoData[];
  day_gan_zhi: string;
}

export default function LiuyaoPage() {
  const [form, setForm] = useState<LiuyaoRequest>({
    year: new Date().getFullYear(),
    month: new Date().getMonth() + 1,
    day: new Date().getDate(),
    hour: new Date().getHours(),
    question: "",
  });
  const [result, setResult] = useState<LiuyaoResult | null>(null);
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<"gua" | "ai">("gua");

  const handleCalculate = async () => {
    setLoading(true);
    try {
      const res = await liuyaoApi.calculate(form);
      setResult(res as LiuyaoResult);
      setActiveTab("gua");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const res = await liuyaoApi.analyze(form);
      setAnalysis((res as { analysis: string }).analysis);
      setActiveTab("ai");
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const getQinColor = (qin: string) => {
    const colors: Record<string, string> = {
      "父母": "text-[#60a5fa]", "兄弟": "text-[#4ade80]", "子孙": "text-[#d4a853]",
      "妻财": "text-[#f472b6]", "官鬼": "text-[#f87171]",
    };
    return colors[qin] || "text-[#9aa5b4]";
  };

  const inputCls = "w-full px-3 py-2.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] focus:border-[#d4a853] focus:outline-none";

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">
        <span className="text-[#d4a853]">六爻</span>排盘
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
            placeholder="例如：事业、感情、财运..."
            className={inputCls} />
        </div>
        <div className="flex gap-3">
          <button onClick={handleCalculate} disabled={loading}
            className="px-6 py-2.5 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] disabled:opacity-50 transition-colors">
            {loading ? "起卦中..." : "时间起卦"}
          </button>
          <button onClick={handleAnalyze} disabled={loading || !result}
            className="px-6 py-2.5 border border-[#d4a853] text-[#d4a853] rounded-xl hover:bg-[#d4a853]/10 disabled:opacity-50 transition-colors">
            AI解卦 (3积分)
          </button>
        </div>
      </div>

      {/* 结果 */}
      {result && (
        <>
          <div className="flex gap-1 mb-6 border-b border-[#2a3a4a]">
            {[
              { key: "gua" as const, label: "卦象" },
              { key: "ai" as const, label: "AI解卦" },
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

          {activeTab === "gua" && (
            <div className="space-y-6">
              {/* 卦名 */}
              <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332] text-center">
                <div className="text-3xl font-bold text-[#d4a853] mb-2">{result.gua.name}</div>
                <div className="text-[#6b7a8d]">
                  {result.gua.upper.symbol} {result.gua.upper.nature}上 · {result.gua.lower.nature}下 {result.gua.lower.symbol}
                </div>
                {result.dong_yao.length > 0 && (
                  <div className="text-sm text-[#c084fc] mt-2">
                    动爻：第{result.dong_yao.join("、")}爻 → 变卦：{result.bian_gua.name}
                  </div>
                )}
                <div className="text-xs text-[#6b7a8d] mt-1">日柱：{result.day_gan_zhi}</div>
              </div>

              {/* 六爻 */}
              <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
                <div className="space-y-2">
                  {[...result.yao_list].reverse().map((yao) => (
                    <div key={yao.position}
                      className={`flex items-center gap-4 p-3 rounded-lg ${
                        yao.is_dong ? "bg-[#d4a853]/10 border border-[#d4a853]/30" : "bg-[#1e2d3d]/50"
                      }`}>
                      <div className="w-12 text-xs text-[#c084fc]">{yao.liu_shen}</div>
                      <div className="w-12 text-sm text-[#9aa5b4]">{yao.name}</div>
                      <div className="w-20 text-center">
                        <span className="text-xl font-mono">
                          {yao.yinyang === "阳" ? "—━—" : "— ━ —"}
                        </span>
                        {yao.is_dong && <span className="text-xs text-[#d4a853] ml-1">○</span>}
                      </div>
                      <div className={`w-12 text-sm font-bold ${getQinColor(yao.qin)}`}>
                        {yao.qin}
                      </div>
                      <div className="w-16 text-sm">
                        <span className="text-[#e8eaed]">{yao.gan}</span>
                        <span className="text-[#9aa5b4]">{yao.zhi}</span>
                        <span className="text-xs text-[#6b7a8d] ml-1">({yao.zhi_wx})</span>
                      </div>
                      <div className="w-8">
                        {yao.is_shi && <span className="text-xs text-[#d4a853] font-bold">世</span>}
                        {yao.is_ying && <span className="text-xs text-[#60a5fa] font-bold">应</span>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 卦象图 */}
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-center">
                  <div className="text-sm text-[#6b7a8d] mb-2">本卦</div>
                  <div className="text-2xl font-bold text-[#d4a853]">{result.gua.name}</div>
                </div>
                <div className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-center">
                  <div className="text-sm text-[#6b7a8d] mb-2">变卦</div>
                  <div className="text-2xl font-bold text-[#c084fc]">{result.bian_gua.name}</div>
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
                  <p className="text-lg mb-2">点击&ldquo;AI解卦&rdquo;获取卦象分析</p>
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
