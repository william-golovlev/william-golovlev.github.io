// Tailwind config. Builds assets/css/site.css (run `npm run css`; CI also rebuilds it on push).
// Colors are CSS variables so dark mode can swap them in one place: see _tailwind/input.css.
const v = (name) => `rgb(var(--c-${name}) / <alpha-value>)`;
const semantic = ["background", "surface", "surface-container-low", "surface-container", "surface-container-high",
  "tertiary-fixed-dim", "primary", "on-primary", "secondary", "secondary-container", "on-surface",
  "on-background", "on-surface-variant", "outline", "outline-variant", "error"];
const zinc = {};
[50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950].forEach((n) => (zinc[n] = v(`zinc-${n}`)));

module.exports = {
  darkMode: "class", // html.dark is set by the script in _includes/head.html (system setting or the nav switch)
  content: [
    "./*.html", "./blog/**/*.html", "./radio/**/*.html",
    "./_includes/**/*.{html,svg}", "./_layouts/**/*.html",
    "./_posts/**/*.md", "./_data/**/*.yml", "./assets/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        ...Object.fromEntries(semantic.map((n) => [n, v(n)])),
        ink: "#1a1c1e",
        zinc,
      },
      fontFamily: {
        headline: ["Plus Jakarta Sans", "sans-serif"],
        body: ["Inter", "sans-serif"],
        label: ["Inter", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      transitionTimingFunction: { spring: "cubic-bezier(.2,.8,.2,1)" },
    },
  },
  plugins: [require("@tailwindcss/forms"), require("@tailwindcss/typography"), require("@tailwindcss/container-queries")],
};
