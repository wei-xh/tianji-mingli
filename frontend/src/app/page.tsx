import Link from "next/link";

const FEATURES = [
  {
    href: "/almanac",
    icon: "📅",
    title: "黄历·万年历",
    desc: "传统黄历、节气、宜忌、五行、星宿，全方位查询",
    free: true,
  },
  {
    href: "/bazi",
    icon: "☯",
    title: "八字排盘·运势K线",
    desc: "真太阳时精准排盘，人生运势K线可视化",
    free: false,
  },
  {
    href: "/liuyao",
    icon: "🔮",
    title: "六爻排盘",
    desc: "六爻起卦、AI智能解卦",
    free: false,
  },
  {
    href: "/qimen",
    icon: "🧭",
    title: "奇门遁甲",
    desc: "奇门排盘、格局分析、AI预测",
    free: false,
  },
];

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-[#d4a853]/10 via-transparent to-transparent" />
        <div className="max-w-7xl mx-auto px-4 py-24 text-center relative">
          <h1 className="text-5xl md:text-7xl font-bold mb-6">
            <span className="bg-gradient-to-r from-[#d4a853] via-[#e8b96a] to-[#c084fc] bg-clip-text text-transparent">
              天机命理
            </span>
          </h1>
          <p className="text-xl md:text-2xl text-[#9aa5b4] mb-4">
            AI驱动的命理分析平台
          </p>
          <p className="text-[#6b7a8d] mb-8 max-w-2xl mx-auto">
            将传统八字命理与现代数据可视化完美融合，人生运势如K线般清晰可见。
            支持八字、六爻、奇门遁甲全方位分析。
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link
              href="/bazi"
              className="px-8 py-3 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] transition-colors text-lg"
            >
              开始排盘
            </Link>
            <Link
              href="/almanac"
              className="px-8 py-3 border border-[#3a4f63] text-[#9aa5b4] rounded-xl hover:bg-[#1a2332] transition-colors text-lg"
            >
              查看黄历
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-7xl mx-auto px-4 py-20">
        <h2 className="text-3xl font-bold text-center mb-12">核心功能</h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map((f) => (
            <Link
              key={f.href}
              href={f.href}
              className="group p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]/80 hover:border-[#d4a853]/50 hover:bg-[#1a2332] transition-all"
            >
              <div className="text-4xl mb-4">{f.icon}</div>
              <div className="flex items-center gap-2 mb-2">
                <h3 className="text-lg font-bold group-hover:text-[#d4a853] transition-colors">
                  {f.title}
                </h3>
                {f.free && (
                  <span className="text-xs px-2 py-0.5 bg-[#4ade80]/20 text-[#4ade80] rounded-full">
                    免费
                  </span>
                )}
              </div>
              <p className="text-[#6b7a8d] text-sm">{f.desc}</p>
            </Link>
          ))}
        </div>
      </section>

      {/* K-line Preview */}
      <section className="max-w-7xl mx-auto px-4 py-20">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">运势K线 - 核心亮点</h2>
          <p className="text-[#6b7a8d] max-w-2xl mx-auto">
            将八字命理与量化金融模型结合，把人生运势用股票K线的方式可视化呈现，
            直观展示人生起伏，把握关键转折点。
          </p>
        </div>
        <div className="p-8 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]/80">
          <div className="h-64 flex items-center justify-center text-[#6b7a8d]">
            <div className="text-center">
              <p className="text-lg mb-2">运势K线图预览</p>
              <p className="text-sm">输入生辰八字后即可生成专属运势K线</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
