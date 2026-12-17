import React from "react";
import type { HealthStatus } from "../types";

export const StatusBadge: React.FC<{ status: HealthStatus | string }> = ({ status }) => {
  const cls =
    status === "Healthy" || status === "Normal"
      ? "badge badge-healthy"
      : status === "Warning"
      ? "badge badge-warning"
      : status === "Abnormal" || status === "Anomaly"
      ? "badge badge-abnormal"
      : "badge badge-info";

  return <span className={cls}>{status}</span>;
};
