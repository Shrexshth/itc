import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          900: "#03195B",
        },
        brand: {
          700: "#0B2CB1",
          600: "#1951FC",
          500: "#3781FC",
          400: "#5AB0FF",
          100: "#CBE9FD",
          50: "#EEF6FF",
        },
        surface: {
          bg: "#F5F8FE",
          card: "#FFFFFF",
          border: "#E2E8F4",
        },
        content: {
          text: "#0B1535",
          muted: "#5B6785",
        },
        status: {
          ok: "#16A34A",
          warn: "#D97706",
          bad: "#DC2626",
          idle: "#64748B",
        },
      },
      fontFamily: {
        sans: ["Inter", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
