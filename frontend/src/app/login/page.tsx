"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/lib/auth";
import { authApi } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const [form, setForm] = useState({ username: "admin", password: "123456" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    setError("");
    if (!form.username || !form.password) {
      setError("请填写用户名和密码");
      return;
    }

    setLoading(true);
    try {
      const data = await authApi.login({ username: form.username, password: form.password });
      login(data.access_token);
      router.push("/");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "登录失败");
    }
    setLoading(false);
  };

  return (
    <div className="min-h-[80vh] flex items-center justify-center px-4">
      <div className="w-full max-w-md p-8 rounded-2xl border border-[#2a3a4a] bg-[#1a2332]">
        <h1 className="text-2xl font-bold text-center mb-2">
          <span className="bg-gradient-to-r from-[#d4a853] to-[#c084fc] bg-clip-text text-transparent">
            登录天机命理
          </span>
        </h1>
        <p className="text-[#9aa5b4] text-center text-sm mb-8">欢迎回来</p>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-[#f87171]/10 border border-[#f87171]/30 text-[#f87171] text-sm">
            {error}
          </div>
        )}

        <div className="space-y-4">
          <div>
            <label className="block text-sm text-[#9aa5b4] mb-1.5">用户名</label>
            <input
              type="text"
              value={form.username}
              onChange={(e) => setForm({ ...form, username: e.target.value })}
              placeholder="请输入用户名"
              className="w-full px-4 py-3 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] placeholder-[#6b7a8d] focus:border-[#d4a853] focus:outline-none transition-colors"
            />
          </div>
          <div>
            <label className="block text-sm text-[#9aa5b4] mb-1.5">密码</label>
            <input
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="请输入密码"
              onKeyDown={(e) => e.key === "Enter" && handleLogin()}
              className="w-full px-4 py-3 bg-[#1e2d3d] border border-[#3a4f63] rounded-xl text-[#e8eaed] placeholder-[#6b7a8d] focus:border-[#d4a853] focus:outline-none transition-colors"
            />
          </div>
        </div>

        <button
          onClick={handleLogin}
          disabled={loading}
          className="w-full mt-6 py-3 bg-[#d4a853] text-[#0f1419] font-bold rounded-xl hover:bg-[#e0b96a] disabled:opacity-50 transition-colors"
        >
          {loading ? "登录中..." : "登录"}
        </button>

        <p className="mt-6 text-center text-sm text-[#9aa5b4]">
          还没有账号？
          <Link href="/register" className="text-[#d4a853] hover:text-[#e0b96a] ml-1">
            去注册
          </Link>
        </p>
      </div>
    </div>
  );
}
