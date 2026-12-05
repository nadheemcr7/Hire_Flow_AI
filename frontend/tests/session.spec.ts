import { expect, test } from "@playwright/test";

for (const role of ["candidate", "recruiter"]) {
  test(role + " can register, return and sign in", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("button", { name: "Create an account" }).click();
    await page.getByLabel("Username").fill(role);
    await page.getByLabel("Password").fill("Example-Harbor-9421");
    await page.getByLabel("Workspace").selectOption(role);
    await page.getByRole("button", { name: "Create account", exact: true }).click();
    const workspace = page.getByRole("heading", { name: role + " workspace" });
    await expect(workspace).toBeVisible();
    await page.reload();
    await expect(workspace).toBeVisible();
    await page.getByRole("button", { name: "Sign out" }).click();
    await page.reload();
    await page.getByLabel("Username").fill(role);
    await page.getByLabel("Password").fill("Example-Harbor-9421");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(workspace).toBeVisible();
  });
}
