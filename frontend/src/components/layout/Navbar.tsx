"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth";

const NAV_ITEMS = [
  { href: "/", label: "首页" },
  { href: "/almanac", label: "黄历" },
  { href: "/bazi", label: "八字排盘" },
  { href: "/liuyao", label: "六爻" },
  { href: "/qimen", label: "奇门遁甲" },
  { href: "/pricing", label: "定价" },
];

export default function Navbar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  return (
    <nav className="sticky top-0 z-50 bg-[#0f1419]/95 backdrop-blur border-b border-[#2a3a4a]">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-center gap-2">
            <span className="text-2xl">☯</span>
            <span className="text-xl font-bold bg-gradient-to-r from-[#d4a853] to-[#c084fc] bg-clip-text text-transparent">
              天机命理
            </span>
          </Link>
          <div className="hidden md:flex items-center gap-1">
            {NAV_ITEMS.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  pathname === item.href
                    ? "bg-[#d4a853]/20 text-[#d4a853]"
                    : "text-[#9aa5b4] hover:text-[#e8eaed] hover:bg-[#1a2332]"
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
          <div className="flex items-center gap-3">
            {user ? (
              <div className="flex items-center gap-3">
                <Link
                  href="/pricing"
                  className="text-sm text-[#9aa5b4] hover:text-[#d4a853] transition-colors"
                >
                  <span className="text-[#d4a853] font-bold">{user.credits}</span> 积分
                </Link>
                <span className="text-sm text-[#9aa5b4]">{user.username}</span>
                <button
                  onClick={logout}
                  className="px-3 py-1.5 text-sm text-[#9aa5b4] hover:text-[#e8eaed] border border-[#3a4f63] rounded-lg hover:bg-[#1a2332] transition-colors"
                >
                  退出
                </button>
              </div>
            ) : (
              <>
                <Link
                  href="/login"
                  className="px-4 py-2 text-sm font-medium text-[#9aa5b4] hover:text-[#e8eaed]"
                >
                  登录
                </Link>
                <Link
                  href="/register"
                  className="px-4 py-2 text-sm font-medium bg-[#d4a853] text-[#0f1419] rounded-lg hover:bg-[#e0b96a] transition-colors"
                >
                  注册
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
