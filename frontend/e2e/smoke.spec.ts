import { test, expect } from "@playwright/test";
import { writeFileSync, mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";

test("upload two docs and see results", async ({ page }) => {
  const dir = mkdtempSync(join(tmpdir(), "polybrief-e2e-"));
  const a = join(dir, "cats_a.txt");
  const b = join(dir, "cats_b.txt");
  writeFileSync(a, "Cats are domestic mammals known for purring and hunting mice. ".repeat(40));
  writeFileSync(b, "House cats sleep most of the day and groom themselves regularly. ".repeat(40));

  await page.goto("/");
  await page.setInputFiles("input[type=file]", [a, b]);
  await page.getByRole("button", { name: "Analyze" }).click();
  await expect(page.getByText("Processing 2 documents")).toBeVisible();
  await page.waitForURL(/\/results$/, { timeout: 180_000 });
  await expect(page.getByText(/topic|cluster/i)).toBeVisible();
});
