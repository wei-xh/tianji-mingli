"use client";
import { useState, useEffect } from "react";
import { paymentApi } from "@/lib/api";
import { useAuth } from "@/lib/auth";

const PLANS = [
  { id: "pack_10", credits: 10, price: "$4.99", per: "$0.50/次", desc: "适合体验用户" },
  { id: "pack_30", credits: 30, price: "$11.99", per: "$0.40/次", desc: "最受欢迎", popular: true },
  { id: "pack_100", credits: 100, price: "$29.99", per: "$0.30/次", desc: "适合重度用户" },
];

const FEATURES = [
  { name: "基础黄历查询", cost: "免费", icon: "📅" },
  { name: "基础八字排盘", cost: "免费", icon: "☯" },
  { name: "AI八字分析", cost: "2积分", icon: "🤖" },
  { name: "运势K线图", cost: "2积分", icon: "📈" },
  { name: "PDF命理报告", cost: "5积分", icon: "📄" },
  { name: "紫微斗数分析", cost: "3积分", icon: "⭐" },
  { name: "六爻AI解卦", cost: "3积分", icon: "🔮" },
  { name: "奇门遁甲分析", cost: "3积分", icon: "🧭" },
];

export default function PricingPage() {
  const { user, refreshUser } = useAuth();
  const [loading, setLoading] = useState(false);

  const handleBuy = async (packId: string) => {
    if (!user) {
      window.location.href = "/login";
      return;
    }
    setLoading(true);
    try {
      const res = await paymentApi.checkout(String(user.id), packId) as { url?: string; error?: string };
      if (res.url) {
        window.location.href = res.url;
      } else {
        alert(res.error || "支付失败");
      }
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleAddTest = async () => {
    if (!user) {
      window.location.href = "/login";
      return;
    }
    try {
      await paymentApi.addTestCredits(String(user.id), 10);
      await refreshUser();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-4 text-center">
        <span className="text-[#d4a853]">定价</span>方案
      </h1>
      <p className="text-[#6b7a8d] mb-6 text-center">按次付费，灵活选择积分包</p>

      {/* 积分余额 */}
      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-4 px-6 py-3 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
          <span className="text-[#6b7a8d]">当前积分：</span>
          <span className="text-2xl font-bold text-[#d4a853]">
            {user ? user.credits : "—"}
          </span>
          {user && (
            <button onClick={handleAddTest} className="text-sm px-3 py-1 bg-[#4ade80]/20 text-[#4ade80] rounded-lg hover:bg-[#4ade80]/30">
              +10测试积分
            </button>
          )}
          {!user && (
            <a href="/login" className="text-sm text-[#d4a853] hover:text-[#e0b96a]">
              登录查看
            </a>
          )}
        </div>
      </div>

      {/* 积分包 */}
      <div className="grid md:grid-cols-3 gap-6 mb-16">
        {PLANS.map((plan) => (
          <div key={plan.id}
            className={`p-6 rounded-2xl border ${
              plan.popular ? "border-[#d4a853] bg-[#d4a853]/5" : "border-[#2a3a4a] bg-[#1a2332]"
            } relative`}>
            {plan.popular && (
              <span className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-[#d4a853] text-[#0f1419] text-xs font-bold rounded-full">
                最受欢迎
              </span>
            )}
            <div className="text-center">
              <div className="text-4xl font-bold mb-2">{plan.credits}</div>
              <div className="text-[#6b7a8d] text-sm mb-4">积分</div>
              <div className="text-3xl font-bold text-[#d4a853] mb-1">{plan.price}</div>
              <div className="text-[#6b7a8d] text-sm mb-2">{plan.per}</div>
              <div className="text-[#6b7a8d] text-xs mb-6">{plan.desc}</div>
              <button
                onClick={() => handleBuy(plan.id)}
                disabled={loading}
                className={`w-full py-3 rounded-xl font-bold transition-colors disabled:opacity-50 ${
                  plan.popular
                    ? "bg-[#d4a853] text-[#0f1419] hover:bg-[#e0b96a]"
                    : "border border-[#3a4f63] text-[#9aa5b4] hover:bg-[#1e2d3d]"
                }`}>
                {loading ? "处理中..." : "购买"}
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* 功能定价 */}
      <h2 className="text-2xl font-bold mb-6 text-center">功能定价</h2>
      <div className="p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
        {FEATURES.map((f) => (
          <div key={f.name} className="flex items-center justify-between py-3 border-b border-[#2a3a4a] last:border-0">
            <div className="flex items-center gap-3">
              <span className="text-xl">{f.icon}</span>
              <span className="text-[#9aa5b4]">{f.name}</span>
            </div>
            <span className={f.cost === "免费" ? "text-[#4ade80] font-bold" : "text-[#d4a853]"}>
              {f.cost}
            </span>
          </div>
        ))}
      </div>

      {/* 说明 */}
      <div className="mt-8 p-6 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
        <h3 className="font-bold mb-3">使用说明</h3>
        <ul className="text-sm text-[#6b7a8d] space-y-2">
          <li>• 基础黄历和八字排盘功能完全免费</li>
          <li>• AI分析、PDF报告等高级功能需要消耗积分</li>
          <li>• 积分永不过期，按需购买</li>
          <li>• 支持Stripe安全支付</li>
          <li>• 注册即送10积分体验</li>
        </ul>
      </div>
    </div>
  );
}
