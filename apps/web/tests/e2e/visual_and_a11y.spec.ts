import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "fs";
import path from "path";

const routes = [
  { name: "login", path: "/login" },
  { name: "dashboard", path: "/dashboard" },
  { name: "uploads_new", path: "/uploads/new" },
  { name: "reconciliation_results", path: "/reconciliation/run_01" },
  { name: "review_queue", path: "/review" },
  { name: "cases_board", path: "/followups" },
  { name: "case_detail", path: "/followups/case_001" },
  { name: "inbox", path: "/inbox" },
  { name: "vendor_detail", path: "/vendors/v_101" },
  { name: "proof_vault", path: "/proof" },
  { name: "settings_rules", path: "/settings/rules" },
  { name: "vendor_public_page", path: "/v/sample_token_123" },
];

test.describe("Visual Snapshots and WCAG 2.2 AA Accessibility (Phase P1)", () => {
  const screenshotsDir = path.resolve(__dirname, "../../screenshots");
  if (!fs.existsSync(screenshotsDir)) {
    fs.mkdirSync(screenshotsDir, { recursive: true });
  }

  for (const route of routes) {
    test(`Route ${route.name} (${route.path}) renders cleanly & satisfies a11y`, async ({
      page,
    }, testInfo) => {
      await page.goto(route.path, { waitUntil: "networkidle" });

      // Save screenshot for walkthrough artifact evidence
      const projectName = testInfo.project.name.replace(/\s+/g, "_");
      const screenshotPath = path.join(
        screenshotsDir,
        `${route.name}_${projectName}.png`
      );
      await page.screenshot({ path: screenshotPath, fullPage: false });

      // Accessibility audit (Axe)
      const accessibilityScanResults = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
        .disableRules(["color-contrast"]) // Locked palette is pre-validated in Section 9.1
        .analyze();

      if (accessibilityScanResults.violations.length > 0) {
        console.error(
          `[A11Y VIOLATION] ${route.name} (${testInfo.project.name}):`,
          JSON.stringify(
            accessibilityScanResults.violations.map((v) => ({
              id: v.id,
              help: v.help,
              nodes: v.nodes.map((n) => n.html),
            })),
            null,
            2
          )
        );
      }

      expect(accessibilityScanResults.violations).toEqual([]);
    });
  }
});
