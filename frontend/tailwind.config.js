/** Theme "Linen / Navy / Amber" (60% / 30% / 10%). Amber is exact (#FFB020);
 *  linen and navy were picked by eye from the reference image. */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        linen: { DEFAULT: "#EFE9DF", dark: "#E2D9C9", light: "#F8F5EF" },
        navy: { DEFAULT: "#14213D", soft: "#3A4766" },
        amber: { DEFAULT: "#FFB020", dark: "#E39A0B" },
        danger: "#B3261E",
      },
      fontFamily: { sans: ["Inter", "system-ui", "Segoe UI", "Arial", "sans-serif"] },
    },
  },
  plugins: [],
};
