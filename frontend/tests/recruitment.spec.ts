import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";

async function register(page: Page, username: string, role: string) {
  await page.goto("/");
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Username").fill(username);
  await page.getByLabel("Password").fill("Example-Harbor-9421");
  await page.getByLabel("Workspace").selectOption(role);
  await page
    .getByRole("button", { name: "Create account", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: role + " workspace" }),
  ).toBeVisible();
}
test("versioned application from publication through shortlist", async ({
  browser,
}) => {
  test.setTimeout(90000);
  const recruiter = await browser.newPage(),
    candidate = await browser.newPage(),
    outsider = await browser.newPage();
  await register(recruiter, "talent-owner", "recruiter");
  await recruiter
    .getByRole("link", { name: "Organization", exact: true })
    .click();
  await recruiter
    .getByText("Create organization", { exact: true })
    .first()
    .click();
  await recruiter.getByLabel("Name *", { exact: true }).fill("Company A");
  await recruiter.getByRole("button", { name: "Create organization" }).click();
  await expect(
    recruiter.getByRole("heading", { name: "Company A" }),
  ).toBeVisible();
  await recruiter.getByRole("link", { name: "Jobs", exact: true }).click();
  await recruiter.getByText("Create job for Company A").click();
  await recruiter
    .getByLabel("Title *", { exact: true })
    .fill("Python Developer");
  await recruiter
    .getByLabel("Description *", { exact: true })
    .fill("Build reporting APIs.");
  await recruiter.getByLabel("Mandatory requirements").fill("Python");
  await recruiter.getByRole("button", { name: "Save draft" }).click();
  await recruiter.getByRole("button", { name: "Publish job" }).click();
  await expect(recruiter.getByText("Company A · published")).toBeVisible();

  await register(candidate, "dev-applicant", "candidate");
  await candidate.getByRole("link", { name: "My Profile" }).click();
  await candidate.getByLabel("Headline").fill("Backend developer");
  await candidate
    .getByLabel("Summary", { exact: true })
    .fill("Builds Python services.");
  await candidate.getByLabel("Location", { exact: true }).fill("Chennai");
  await candidate.getByLabel("Email", { exact: true }).fill("dev@example.org");
  await candidate.getByRole("button", { name: "Save profile" }).click();
  await expect(candidate.getByText("67%")).toBeVisible();
  for (const [kind, title] of [
    ["education", "B.Tech CSE"],
    ["technical skill", "Python"],
  ]) {
    await candidate.getByText("Add profile record", { exact: true }).click();
    const form = candidate
      .locator("details")
      .filter({
        has: candidate.getByText("Add profile record", { exact: true }),
      });
    await form.getByRole("combobox", { name: "Kind" }).selectOption(kind);
    await form.getByLabel("Title *").fill(title);
    await form.getByRole("button", { name: "Add record" }).click();
    await expect(
      candidate.getByText(title + " · " + kind, { exact: true }),
    ).toBeVisible();
  }
  await expect(candidate.getByText("100%")).toBeVisible();
  const file = execFileSync("../.venv/bin/python", [
    "-c",
    "import sys; from docx import Document; d=Document(); d.add_paragraph('Developed Python services'); d.save(sys.stdout.buffer)",
  ]);
  async function upload(version: number) {
    await candidate.getByRole("link", { name: "My Resumes" }).click();
    await candidate.getByLabel("Label *").fill("Engineering");
    await candidate
      .getByLabel("File *")
      .setInputFiles({
        name: "resume.docx",
        mimeType: "application/octet-stream",
        buffer: file,
      });
    await candidate.getByRole("button", { name: "Upload resume" }).click();
    const card = candidate
      .locator("article")
      .filter({ hasText: "Engineering · Version " + version });
    await expect(card.getByText("resume.docx · ready")).toBeVisible({
      timeout: 12000,
    });
  }
  await upload(1);
  await candidate.getByRole("link", { name: "Explore Jobs" }).click();
  await candidate.getByRole("article").filter({ has: candidate.getByRole("heading", { name: "Python Developer", exact: true }) }).getByRole("button", { name: "Apply", exact: true }).click();
  await expect(candidate.getByRole("status")).toHaveText("Changes saved.");
  await upload(2);

  await recruiter.getByRole("link", { name: "Pipeline" }).click();
  for (const stage of ["Under Review", "Shortlisted"]) {
    await recruiter
      .getByRole("combobox", { name: "Stage", exact: true })
      .selectOption(stage);
    await recruiter.getByRole("button", { name: "Update stage" }).click();
    await expect(recruiter.locator("article b")).toHaveText(stage);
  }
  await recruiter.getByText("Private reviewer notes").click();
  await recruiter.getByLabel("Text *").fill("Internal feedback");
  await recruiter.getByRole("button", { name: "Add private note" }).click();
  await expect(recruiter.getByRole("status")).toHaveText("Changes saved.");
  await recruiter.screenshot({
    path: test.info().outputPath("recruiter-pipeline.png"),
    fullPage: true,
  });
  await candidate.getByRole("link", { name: "My Applications" }).click();
  await expect(candidate.locator("article b")).toHaveText("Shortlisted");
  await expect(
    candidate.getByText("dev-applicant · Resume version 1"),
  ).toBeVisible();
  const app = (
    await (await candidate.request.get("/api/v1/applications/")).json()
  ).results[0];
  expect(
    (
      await candidate.request.get("/api/v1/applications/" + app.id + "/notes/")
    ).status(),
  ).toBe(403);
  await register(outsider, "second-recruiter", "recruiter");
  await outsider
    .getByRole("link", { name: "Organization", exact: true })
    .click();
  await outsider
    .getByText("Create organization", { exact: true })
    .first()
    .click();
  await outsider.getByLabel("Name *", { exact: true }).fill("Company B");
  await outsider.getByRole("button", { name: "Create organization" }).click();
  await expect(
    outsider.getByRole("heading", { name: "Company B" }),
  ).toBeVisible();
  expect(
    (
      await outsider.request.get("/api/v1/applications/" + app.id + "/")
    ).status(),
  ).toBe(404);
  await Promise.all([recruiter.close(), candidate.close(), outsider.close()]);
});
