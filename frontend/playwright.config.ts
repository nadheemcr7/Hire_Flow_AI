import { defineConfig } from "@playwright/test";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const directory = process.env.HIREFLOW_E2E_DIR ??= mkdtempSync(join(tmpdir(), "hireflow-ui-"));
const database = join(directory, "test.sqlite3");
export default defineConfig({
  workers: 1,
  testDir: "./tests",
  use: { baseURL: "http://127.0.0.1:5187", channel: "chrome" },
  webServer: {
    command: "../.venv/bin/python ../backend/manage.py migrate && npm --prefix .. run dev",
    env: {
      DJANGO_SETTINGS_MODULE: "config.test_settings",
      HIREFLOW_TEST_MEDIA: directory,
      HIREFLOW_TEST_SQLITE: database,
      HIREFLOW_WEB_PORT: "5187",
      HIREFLOW_API_PORT: "8017",
    },
    url: "http://127.0.0.1:5187/api/v1/health/",
  }
});
