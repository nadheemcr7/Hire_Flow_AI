import { defineConfig } from "vite";

export default defineConfig({
  envPrefix: [],
  server: { proxy: { "/api": process.env.HIREFLOW_TEST_PROXY ?? "http://127.0.0.1:8000", "/admin": "http://127.0.0.1:8000", "/static": "http://127.0.0.1:8000" } }
});
