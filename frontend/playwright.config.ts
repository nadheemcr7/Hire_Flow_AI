import { defineConfig } from "@playwright/test";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const database = join(mkdtempSync(join(tmpdir(), "hireflow-ui-")), "test.sqlite3");
export default defineConfig({
  testDir: "./tests",
  use: { baseURL: "http://127.0.0.1:5187", channel: "chrome" },
  webServer: [
    { command: "../.venv/bin/python ../backend/manage.py migrate && ../.venv/bin/python ../backend/manage.py runserver 127.0.0.1:8017 --noreload",
      env: { DJANGO_SETTINGS_MODULE: "config.test_settings", HIREFLOW_TEST_SQLITE: database },
      url: "http://127.0.0.1:8017/api/v1/health/" },
    { command: "npm run dev -- --host 127.0.0.1 --port 5187 --strictPort", env: { HIREFLOW_TEST_PROXY: "http://127.0.0.1:8017" }, url: "http://127.0.0.1:5187" }
  ]
});
