import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";

async function send(page: Page, path: string, data: object, multipart = false) {
  const csrf = (await page.context().cookies()).find(
    (c) => c.name === "csrftoken",
  )?.value;
  const response = await page.request.post("/api/v1/" + path + "/", {
    headers: { "X-CSRFToken": csrf ?? "" },
    ...(multipart ? { multipart: data } : { data }),
  });
  expect(response.ok(), await response.text()).toBeTruthy();
  return response.json();
}
async function account(page: Page, username: string, role: string) {
  await page.request.get("/api/v1/session/");
  await send(page, "register", {
    username,
    role,
    password: "Harbor-Test-Secret-7302",
  });
}
function resume(text: string) {
  return {
    name: "skills.docx",
    mimeType: "application/octet-stream",
    buffer: execFileSync("../.venv/bin/python", [
      "-c",
      "from docx import Document; import sys; d=Document(); d.add_paragraph(sys.argv[1]); d.save(sys.stdout.buffer)",
      text,
    ]),
  };
}
test("run, inspect and revisit a versioned ranking", async ({ browser }) => {
  test.setTimeout(120000);
  const owner = await browser.newPage();
  await account(owner, "match-owner", "recruiter");
  const org = await send(owner, "organizations", { name: "Matching lab" });
  const job = await send(owner, "jobs", {
    title: "Python",
    description: "Python",
    organization: org.id,
  });
  await send(owner, "jobs/" + job.id + "/transition", { status: "published" });
  await owner.goto("/#Matching");
  await owner.getByLabel("Vacancy").selectOption(String(job.id));
  await expect(owner.getByText("No matching runs yet.")).toBeVisible();
  await owner.getByRole("button", { name: "Run matching" }).click();
  await expect(owner.getByRole("alert")).toContainText(
    "no submitted applications",
  );
  const docs = [resume("Python"), resume("Python SQL"), resume("Illustration")];
  const candidates: Page[] = [];
  for (let i = 0; i < 6; i++) {
    const c = await browser.newPage();
    candidates.push(c);
    await account(c, "match-applicant-" + i, "candidate");
    const ver = await send(
      c,
      "versions",
      { label: "Original", file: docs[Math.min(i, 2)] },
      true,
    );
    await expect
      .poll(
        async () =>
          (
            await (
              await c.request.get("/api/v1/versions/" + ver.id + "/")
            ).json()
          ).status,
        { timeout: 20000 },
      )
      .toBe("ready");
    await send(c, "applications", { job: job.id, version: ver.id });
  }
  const launch = owner.waitForResponse(
    (r) =>
      r.request().method() === "POST" && r.url().endsWith("/matching-runs/"),
  );
  await owner.getByRole("button", { name: "Run matching" }).click();
  const run = await (await launch).json();
  expect(run.status).toBe("queued");
  await expect(owner.getByRole("status")).toContainText("completed", {
    timeout: 30000,
  });
  const rows = owner.locator(".rankings tbody tr");
  await expect(rows).toHaveCount(6);
  await expect(rows.first()).toContainText("match-applicant-0");
  await expect(rows.first()).toContainText("1.0000");
  await expect(rows.last()).toContainText("0.0000");
  await owner.getByLabel("Rows per page").selectOption("5");
  await owner.getByRole("button", { name: "Next", exact: true }).click();
  await expect(rows).toHaveCount(1);
  await owner.getByLabel("Find applicant").fill("applicant-0");
  await expect(rows.first()).toContainText("match-applicant-0");
  await send(
    candidates[0],
    "versions",
    { label: "Original", file: docs[2] },
    true,
  );
  await owner.reload();
  await owner.getByLabel("Vacancy").selectOption(String(job.id));
  await expect(rows.first()).toContainText("Version 1");
  await owner.getByText("Algorithm configuration", { exact: true }).click();
  await expect(owner.locator("pre")).toContainText("weighted-tfidf/1");
  const outside = await browser.newPage();
  await account(outside, "match-outside", "recruiter");
  await send(outside, "organizations", { name: "Another company" });
  expect(
    (
      await outside.request.get("/api/v1/matching-runs/" + run.id + "/")
    ).status(),
  ).toBe(404);
  await Promise.all([owner, outside, ...candidates].map((p) => p.close()));
});
