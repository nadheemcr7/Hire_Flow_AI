import {expect,test} from "@playwright/test";
import {execFileSync} from "node:child_process";
import {join} from "node:path";
import {randomUUID} from "node:crypto";

test("administrator can inspect and export a research experiment",async({page})=>{
  const directory=process.env.HIREFLOW_E2E_DIR!;
  const password=randomUUID();
  const setup=[
    "from django.conf import settings",
    "from accounts.models import User",
    "from research.runner import evaluate,persist",
    "from pathlib import Path",
    "import os",
    "assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'",
    "User.objects.create_superuser(username='experiment-admin',password=os.environ['TEST_ACCOUNT_PASSWORD'])",
    "persist(evaluate(Path('../backend/research/fixture.json'),2,False),settings.RESEARCH_RUN_ROOT)",
  ].join("; ");
  execFileSync("../.venv/bin/python",["../backend/manage.py","shell","-c",setup],{
    env:{...process.env,DJANGO_SETTINGS_MODULE:"config.test_settings",HIREFLOW_TEST_SQLITE:join(directory,"test.sqlite3"),
      HIREFLOW_TEST_MEDIA:directory,TEST_ACCOUNT_PASSWORD:password}});
  expect((await page.request.get("/research/")).status()).toBe(403);
  await page.goto("/");
  await page.getByLabel("Username").fill("experiment-admin");
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button",{name:"Sign in",exact:true}).click();
  await page.getByRole("link",{name:"Research experiments"}).click();
  await page.getByRole("link",{name:"Token retrieval fixture · 1"}).click();
  await page.getByRole("link",{name:"weighted",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Per-job results · weighted"})).toBeVisible();
  for(const [name,expected] of [["Export rankings (CSV)","ranking.csv"],["Export complete report (JSON)","report.json"]]){
    const dl=page.waitForEvent("download");
    await page.getByRole("link",{name}).click();
    expect((await dl).suggestedFilename()).toContain(expected);
  }
});
