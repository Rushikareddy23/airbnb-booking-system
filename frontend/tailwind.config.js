/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: { colors: { brand: { 500: "#FF385C", 600: "#E31C5F" } } } },
  plugins: [],
};
