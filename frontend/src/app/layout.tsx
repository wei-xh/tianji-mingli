import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import Navbar from "@/components/layout/Navbar";
import ClientLayout from "@/components/layout/ClientLayout";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "天机命理 - AI命理分析平台",
  description: "八字排盘、运势K线可视化、黄历、紫微斗数、六爻、奇门遁甲，AI智能分析",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="zh-CN"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[#0f1419] text-[#e8eaed]">
        <ClientLayout>
          <Navbar />
          <main className="flex-1">{children}</main>
          <footer className="border-t border-[#2a3a4a] py-8 text-center text-[#6b7a8d] text-sm">
            <p>天机命理 &copy; {new Date().getFullYear()} | AI驱动的命理分析平台</p>
          </footer>
        </ClientLayout>
      </body>
    </html>
  );
}
