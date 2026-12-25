import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// In development the browser talks only to Vite (port 5173); Vite forwards
// /api and /images to the FastAPI server, so no CORS setting is needed.
const API = process.env.VITE_API_TARGET || "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": API, "/images": API } },
  test: { environment: "jsdom", setupFiles: "./src/test/setup.js", globals: true },
});
