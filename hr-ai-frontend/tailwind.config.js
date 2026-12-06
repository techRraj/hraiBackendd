/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  "#eef4ff",
          100: "#d9e5ff",
          200: "#bcd2ff",
          300: "#8eb5ff",
          400: "#598dff",
          500: "#3366f1",
          600: "#2248d6",
          700: "#1c39ad",
          800: "#1b3288",
          900: "#1b2e6b",
        },
        ink: {
          50: "#f7f8fa",
          100: "#eef0f3",
          200: "#dfe3e8",
          300: "#c4cad3",
          400: "#9aa3b0",
          500: "#6b7483",
          600: "#4b5361",
          700: "#343a45",
          800: "#21252d",
          900: "#12151b",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(16,24,40,.06), 0 1px 3px rgba(16,24,40,.08)",
      },
    },
  },
  plugins: [],
};