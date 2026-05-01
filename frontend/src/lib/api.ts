const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((options?.headers as Record<string, string>) || {}),
  };
  // 自动附加认证 token
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("token");
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    if (res.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "请求失败");
  }
  return res.json();
}

export async function get<T>(path: string) {
  return request<T>(path);
}

export async function post<T>(path: string, body: unknown) {
  return request<T>(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

// 黄历
export const almanacApi = {
  today: () => get("/api/almanac/today"),
  day: (year: number, month: number, day: number) =>
    post("/api/almanac/day", { year, month, day }),
  month: (year: number, month: number) =>
    post("/api/almanac/month", { year, month }),
  solarTerms: (year: number) => get(`/api/almanac/solar-terms/${year}`),
};

// 八字
export const baziApi = {
  calculate: (data: BaziRequest) => post("/api/bazi/calculate", data),
  kline: (data: KlineRequest) => post("/api/bazi/kline", data),
  analyze: (data: BaziRequest) => post("/api/bazi/analyze", data),
  cities: () => get("/api/bazi/cities"),
  liuNian: (data: BaziRequest & { target_year: number }) => post("/api/bazi/liu-nian", data),
  liuYue: (data: BaziRequest & { target_year: number }) => post("/api/bazi/liu-yue", data),
  liuRi: (data: BaziRequest & { target_year: number; target_month: number; target_day: number }) => post("/api/bazi/liu-ri", data),
};

export interface BaziRequest {
  year: number;
  month: number;
  day: number;
  hour: number;
  minute?: number;
  city?: string;
  longitude?: number;
  gender: number;
  is_lunar?: boolean;
}

export interface KlineRequest extends BaziRequest {
  start_year?: number;
  end_year?: number;
  granularity?: string;
  target_year?: number;
}

// PDF报告
export const reportApi = {
  bazi: (data: BaziRequest) => {
    const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    return fetch(`${API_BASE}/api/report/bazi`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }).then(async (res) => {
      if (!res.ok) throw new Error("生成报告失败");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `bazi_report_${data.year}${String(data.month).padStart(2, "0")}${String(data.day).padStart(2, "0")}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    });
  },
};

// 支付
export const paymentApi = {
  packs: () => get("/api/payment/packs"),
  credits: (userId: string) => get(`/api/payment/credits/${userId}`),
  checkout: (userId: string, packId: string) =>
    post("/api/payment/checkout", { user_id: userId, pack_id: packId }),
  deduct: (userId: string, feature: string) =>
    post("/api/payment/deduct", { user_id: userId, feature }),
  addTestCredits: (userId: string, amount: number = 10) =>
    post(`/api/payment/add-test-credits?user_id=${userId}&amount=${amount}`, {}),
};

// 紫微斗数
export const ziweiApi = {
  calculate: (data: ZiweiRequest) => post("/api/ziwei/calculate", data),
  analyze: (data: ZiweiRequest) => post("/api/ziwei/analyze", data),
  daYun: (data: ZiweiRequest) => post("/api/ziwei/da-yun", data),
  liuNian: (data: ZiweiRequest & { target_year: number }) => post("/api/ziwei/liu-nian", data),
  liuYue: (data: ZiweiRequest & { target_year: number; target_month: number }) => post("/api/ziwei/liu-yue", data),
  liuRi: (data: ZiweiRequest & { target_year: number; target_month: number; target_day: number }) => post("/api/ziwei/liu-ri", data),
};

// 六爻
export const liuyaoApi = {
  calculate: (data: LiuyaoRequest) => post("/api/liuyao/calculate", data),
  analyze: (data: LiuyaoRequest) => post("/api/liuyao/analyze", data),
};

export interface ZiweiRequest {
  year: number;
  month: number;
  day: number;
  hour: number;
  gender: number;
  city?: string;
  is_lunar?: boolean;
}

export interface LiuyaoRequest {
  year: number;
  month: number;
  day: number;
  hour: number;
  method?: string;
  manual_lines?: number[];
  question?: string;
}

// 奇门遁甲
export const qimenApi = {
  calculate: (data: QimenRequest) => post("/api/qimen/calculate", data),
  analyze: (data: QimenRequest) => post("/api/qimen/analyze", data),
};

export interface QimenRequest {
  year: number;
  month: number;
  day: number;
  hour: number;
  question?: string;
}

// 认证
export const authApi = {
  register: (data: { username: string; email: string; password: string }) =>
    request<{ access_token: string }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  login: (data: { username: string; password: string }) =>
    request<{ access_token: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  me: () => get<{ id: number; username: string; email: string; credits: number }>("/api/auth/me"),
};
