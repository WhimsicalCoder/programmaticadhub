import { defineConfig } from "vite";
import react from "@vitejs/plugin-react-swc";
import path from "path";
import { readFileSync } from "fs";

// The address lives in one place: ../config.json
const config = JSON.parse(readFileSync(path.resolve(__dirname, "../config.json"), "utf8"));

export default defineConfig({
  base: new URL(config.site_url.replace(/\/*$/, "/")).pathname,
  plugins: [react()],
  resolve: {
    alias: { "@": path.resolve(__dirname, "./src") },
    dedupe: ["react", "react-dom", "react/jsx-runtime"],
  },
});
