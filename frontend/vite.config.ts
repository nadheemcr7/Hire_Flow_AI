import { defineConfig } from "vite";

const backend = "http://127.0.0.1:" + (process.env.HIREFLOW_API_PORT ?? "8000");
export default defineConfig({
  envPrefix: [],
  server: { proxy: { "/api": backend, "/research": backend, "/admin": backend, "/static": backend } },
});
