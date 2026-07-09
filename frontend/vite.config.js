import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En GitHub Pages el sitio vive en https://<usuario>.github.io/<repo>/,
// asi que los assets deben resolver bajo ese subpath, no en la raiz.
// Localmente (npm run dev / build sin la env var) sigue siendo '/'.
export default defineConfig({
  plugins: [react()],
  base: process.env.GITHUB_PAGES ? "/warehouse-route-optimizer/" : "/",
  server: {
    port: 5173,
  },
});
