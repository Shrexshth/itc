/**
 * Generate TypeScript types from OpenAPI spec.
 */
import fs from "fs";
import path from "path";
import openapiTS, { astToString } from "openapi-typescript";

const REPO_ROOT = path.resolve(__dirname, "../../..");
const API_DOC = path.join(REPO_ROOT, "docs/API.md");
const OUTPUT_FILE = path.join(__dirname, "../src/lib/api-types.ts");

async function main() {
  if (!fs.existsSync(API_DOC)) {
    console.error(`Error: OpenAPI doc not found at ${API_DOC}`);
    process.exit(1);
  }

  const content = fs.readFileSync(API_DOC, "utf-8");
  const match = content.match(/```json\s*([\s\S]*?)\s*```/);
  if (!match) {
    console.error("Error: Could not extract JSON block from docs/API.md");
    process.exit(1);
  }

  const schemaJson = JSON.parse(match[1]);
  const ast = await openapiTS(schemaJson);
  const tsContent = astToString(ast);

  fs.mkdirSync(path.dirname(OUTPUT_FILE), { recursive: true });
  fs.writeFileSync(
    OUTPUT_FILE,
    `/**\n * Auto-generated OpenAPI TypeScript definitions.\n * Generated via 'npm run generate:api'.\n */\n\n${tsContent}`,
    "utf-8"
  );
  console.log(`TypeScript API definitions generated at ${OUTPUT_FILE}`);
}

main().catch((err) => {
  console.error("Failed to generate API client types:", err);
  process.exit(1);
});
