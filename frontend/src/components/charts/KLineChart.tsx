"use client";
import { useEffect, useRef } from "react";
import * as echarts from "echarts";

interface KLineData {
  date: string;
  open: number;
  close: number;
  high: number;
  low: number;
  is_up: boolean;
  score: number;
}

interface KLineChartProps {
  data: KLineData[];
  title?: string;
}

export default function KLineChart({ data, title = "运势K线图" }: KLineChartProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!chartRef.current || data.length === 0) return;

    if (chartInstance.current) {
      chartInstance.current.dispose();
    }

    const chart = echarts.init(chartRef.current);
    chartInstance.current = chart;

    const dates = data.map((d) => d.date);
    const ohlc = data.map((d) => [d.open, d.close, d.low, d.high]);
    const colors = data.map((d) => (d.is_up ? "#f87171" : "#4ade80")); // 红涨绿跌(中国习惯)
    const volumes = data.map((d) => d.score);

    const option: echarts.EChartsOption = {
      backgroundColor: "transparent",
      title: {
        text: title,
        left: "center",
        textStyle: { color: "#9aa5b4", fontSize: 16 },
      },
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "cross" },
        backgroundColor: "rgba(15,20,25,0.95)",
        borderColor: "#2a3a4a",
        textStyle: { color: "#9aa5b4" },
        formatter: (params: unknown) => {
          const p = Array.isArray(params) ? params : [];
          if (p.length === 0) return "";
          const idx = (p[0] as { dataIndex: number }).dataIndex;
          const d = data[idx];
          return `
            <div style="font-size:14px;font-weight:bold;margin-bottom:4px">${d.date}</div>
            <div>运势指数: <span style="color:${d.is_up ? "#f87171" : "#4ade80"};font-weight:bold">${d.score}</span></div>
            <div>开始: ${d.open} | 结束: ${d.close}</div>
            <div>最高: ${d.high} | 最低: ${d.low}</div>
            <div style="margin-top:4px;color:${d.is_up ? "#f87171" : "#4ade80"}">
              ${d.is_up ? "↑ 上升" : "↓ 下降"} ${Math.abs(d.close - d.open).toFixed(1)}分
            </div>
          `;
        },
      },
      grid: [
        { left: "10%", right: "8%", top: "15%", height: "50%" },
        { left: "10%", right: "8%", top: "72%", height: "18%" },
      ],
      xAxis: [
        {
          type: "category",
          data: dates,
          gridIndex: 0,
          axisLine: { lineStyle: { color: "#2a3a4a" } },
          axisLabel: { color: "#6b7a8d" },
          splitLine: { show: false },
        },
        {
          type: "category",
          data: dates,
          gridIndex: 1,
          axisLine: { lineStyle: { color: "#2a3a4a" } },
          axisLabel: { show: false },
          splitLine: { show: false },
        },
      ],
      yAxis: [
        {
          type: "value",
          min: 0,
          max: 100,
          gridIndex: 0,
          axisLine: { lineStyle: { color: "#2a3a4a" } },
          axisLabel: { color: "#6b7a8d" },
          splitLine: { lineStyle: { color: "#1a2332" } },
          name: "运势指数",
          nameTextStyle: { color: "#6b7a8d" },
        },
        {
          type: "value",
          gridIndex: 1,
          axisLine: { lineStyle: { color: "#374151" } },
          axisLabel: { show: false },
          splitLine: { show: false },
        },
      ],
      dataZoom: [
        {
          type: "inside",
          xAxisIndex: [0, 1],
          start: 0,
          end: 100,
        },
        {
          type: "slider",
          xAxisIndex: [0, 1],
          bottom: "2%",
          height: 20,
          borderColor: "#2a3a4a",
          backgroundColor: "#0f1419",
          dataBackground: {
            lineStyle: { color: "#2a3a4a" },
            areaStyle: { color: "#1a2332" },
          },
          fillerColor: "rgba(212,168,83,0.15)",
          handleStyle: { color: "#d4a853" },
          textStyle: { color: "#6b7a8d" },
        },
      ],
      series: [
        {
          name: "运势K线",
          type: "candlestick",
          xAxisIndex: 0,
          yAxisIndex: 0,
          data: ohlc,
          itemStyle: {
            color: "#f87171",        // 阳线填充(涨)
            color0: "#4ade80",       // 阴线填充(跌)
            borderColor: "#f87171",  // 阳线边框
            borderColor0: "#4ade80", // 阴线边框
          },
        },
        {
          name: "运势指数",
          type: "bar",
          xAxisIndex: 1,
          yAxisIndex: 1,
          data: volumes.map((v, i) => ({
            value: v,
            itemStyle: { color: colors[i] + "80" },
          })),
        },
        {
          name: "均线",
          type: "line",
          xAxisIndex: 0,
          yAxisIndex: 0,
          data: data.map((_, i) => {
            const window = 5;
            const start = Math.max(0, i - window + 1);
            const slice = data.slice(start, i + 1);
            return +(slice.reduce((s, d) => s + d.close, 0) / slice.length).toFixed(1);
          }),
          smooth: true,
          lineStyle: { color: "#d4a853", width: 1.5 },
          symbol: "none",
        },
      ],
    };

    chart.setOption(option);

    const handleResize = () => chart.resize();
    window.addEventListener("resize", handleResize);
    return () => {
      window.removeEventListener("resize", handleResize);
      chart.dispose();
    };
  }, [data, title]);

  if (data.length === 0) {
    return (
      <div className="h-80 flex items-center justify-center text-[#6b7a8d] border border-[#2a3a4a] rounded-2xl">
        暂无数据，请先排盘
      </div>
    );
  }

  return <div ref={chartRef} className="w-full h-[500px]" />;
}
