"use client";
import { useState, useEffect } from "react";
import { almanacApi } from "@/lib/api";

interface AlmanacData {
  solar: { year: number; month: number; day: number; weekday: number; weekday_cn: string };
  lunar: {
    year: string; month: string; day: string;
    year_gan_zhi: string; month_gan_zhi: string; day_gan_zhi: string;
  };
  yi_ji: { yi: string[]; ji: string[] };
  wu_xing: { year_na_yin: string; month_na_yin: string; day_na_yin: string };
  sheng_xiao: string;
  star_28: string;
  star_28_desc: string;
  peng_zu: string;
  chong: string;
  sha: string;
  jie_qi: { name: string; date: string; time: string }[];
  auspicious_stars: string;
  inauspicious_stars: string;
}

const JIE_QI_SEASON: Record<string, string> = {
  "立春": "🌱", "雨水": "🌱", "惊蛰": "🌱",
  "春分": "🌱", "清明": "🌱", "谷雨": "🌱",
  "立夏": "☀️", "小满": "☀️", "芒种": "☀️",
  "夏至": "☀️", "小暑": "☀️", "大暑": "☀️",
  "立秋": "🍂", "处暑": "🍂", "白露": "🍂",
  "秋分": "🍂", "寒露": "🍂", "霜降": "🍂",
  "立冬": "❄️", "小雪": "❄️", "大雪": "❄️",
  "冬至": "❄️", "小寒": "❄️", "大寒": "❄️",
};

export default function AlmanacPage() {
  const [data, setData] = useState<AlmanacData | null>(null);
  const [date, setDate] = useState(() => {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
  });
  const [loading, setLoading] = useState(false);

  const fetchAlmanac = async () => {
    setLoading(true);
    try {
      const [y, m, d] = date.split("-").map(Number);
      const result = await almanacApi.day(y, m, d);
      setData(result as AlmanacData);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchAlmanac();
  }, []);

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">
        <span className="text-[#d4a853]">黄历</span> · 万年历
      </h1>

      {/* 日期选择 */}
      <div className="flex items-center justify-center gap-4 mb-8">
        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          className="px-4 py-2.5 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] focus:border-[#d4a853] focus:outline-none"
        />
        <button
          onClick={fetchAlmanac}
          disabled={loading}
          className="px-6 py-2.5 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] disabled:opacity-50 transition-colors"
        >
          {loading ? "查询中..." : "查询"}
        </button>
      </div>

      {data && (
        <div className="space-y-6">
          {/* 日期信息 */}
          <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332] text-center">
            <div className="text-4xl font-bold mb-2">
              {data.solar.year}年{data.solar.month}月{data.solar.day}日
            </div>
            <div className="text-[#9aa5b4] mb-1">
              星期{data.solar.weekday_cn}
            </div>
            <div className="text-xl text-[#d4a853]">
              农历 {data.lunar.year}年 {data.lunar.month}月 {data.lunar.day}
            </div>
            <div className="text-[#6b7a8d] mt-2">
              生肖: {data.sheng_xiao}
            </div>
          </div>

          {/* 干支 */}
          <div className="grid grid-cols-4 gap-4">
            {[
              { label: "年柱", value: data.lunar.year_gan_zhi },
              { label: "月柱", value: data.lunar.month_gan_zhi },
              { label: "日柱", value: data.lunar.day_gan_zhi },
              { label: "纳音", value: data.wu_xing.day_na_yin },
            ].map((item) => (
              <div key={item.label} className="p-4 rounded-xl border border-[#2a3a4a] bg-[#1a2332] text-center">
                <div className="text-xs text-[#6b7a8d] mb-1">{item.label}</div>
                <div className="text-lg font-bold text-[#d4a853]">{item.value}</div>
              </div>
            ))}
          </div>

          {/* 宜忌 */}
          <div className="grid md:grid-cols-2 gap-4">
            <div className="p-6 rounded-2xl border border-[#4ade80]/30 bg-[#4ade80]/5">
              <h3 className="text-[#4ade80] font-bold mb-3 text-lg">宜</h3>
              <div className="flex flex-wrap gap-2">
                {data.yi_ji.yi.map((item) => (
                  <span key={item} className="px-3 py-1 bg-[#4ade80]/20 text-[#4ade80] rounded-full text-sm">
                    {item}
                  </span>
                ))}
              </div>
            </div>
            <div className="p-6 rounded-2xl border border-[#f87171]/30 bg-[#f87171]/5">
              <h3 className="text-[#f87171] font-bold mb-3 text-lg">忌</h3>
              <div className="flex flex-wrap gap-2">
                {data.yi_ji.ji.map((item) => (
                  <span key={item} className="px-3 py-1 bg-[#f87171]/20 text-[#f87171] rounded-full text-sm">
                    {item}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* 详细信息 */}
          <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
            <h3 className="font-bold mb-4 text-lg">详细信息</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div><span className="text-[#6b7a8d]">五行纳音:</span> 年{data.wu_xing.year_na_yin} 月{data.wu_xing.month_na_yin} 日{data.wu_xing.day_na_yin}</div>
              <div><span className="text-[#6b7a8d]">星宿:</span> {data.star_28} ({data.star_28_desc})</div>
              <div><span className="text-[#6b7a8d]">彭祖百忌:</span> {data.peng_zu}</div>
              <div><span className="text-[#6b7a8d]">冲煞:</span> 冲{data.chong} 煞{data.sha}</div>
              <div className="col-span-2"><span className="text-[#6b7a8d]">吉神宜趋:</span> {data.auspicious_stars}</div>
              <div className="col-span-2"><span className="text-[#6b7a8d]">凶神宜忌:</span> {data.inauspicious_stars}</div>
            </div>
          </div>

          {/* 节气 */}
          {data.jie_qi.length > 0 && (
            <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
              <h3 className="font-bold mb-4 text-lg">节气</h3>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {data.jie_qi.map((jq) => (
                  <div key={jq.name} className="p-3 bg-[#1e2d3d] rounded-lg">
                    <div className="font-bold text-[#d4a853]">
                      {JIE_QI_SEASON[jq.name] || "📅"} {jq.name}
                    </div>
                    <div className="text-xs text-[#6b7a8d]">{jq.date} {jq.time}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
