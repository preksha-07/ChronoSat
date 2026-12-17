/// <reference types="vite/client" />

declare module "plotly.js-dist-min" {
  const Plotly: {
    react: (
      root: HTMLElement,
      data: Record<string, any>[],
      layout?: Record<string, any>,
      config?: Record<string, any>
    ) => void;
    Plots: {
      resize: (root: HTMLElement) => void;
    };
  };
  export default Plotly;
}
