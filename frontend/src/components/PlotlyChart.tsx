import React, { useEffect, useRef } from "react";
import Plotly from "plotly.js-dist-min";

interface PlotlyChartProps {
  data: Record<string, any>[];
  layout?: Record<string, any>;
  height?: number;
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data,
  layout,
  height = 300,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const mergedLayout: Record<string, any> = {
      autosize: true,
      height,
      margin: { t: 36, r: 20, b: 44, l: 52 },
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#f8fafc",
      font: { family: "Inter, Segoe UI, sans-serif", size: 12, color: "#0f172a" },
      ...layout,
    };

    Plotly.react(el, data, mergedLayout, {
      responsive: true,
      displayModeBar: false,
    });

    const onResize = () => {
      if (containerRef.current) {
        Plotly.Plots.resize(containerRef.current);
      }
    };
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
    };
  }, [data, layout, height]);

  return <div ref={containerRef} style={{ width: "100%", height }} />;
};
