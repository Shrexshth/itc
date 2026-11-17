#!/usr/bin/env python3
"""
Generate OpenAPI documentation and write to docs/API.md.
"""

import json
import sys
from pathlib import Path

# Ensure apps/api is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
API_DOC = REPO_ROOT / "docs" / "API.md"


def main() -> None:
    openapi_schema = app.openapi()
    schema_json = json.dumps(openapi_schema, indent=2)

    content = f"""# 7teen ITC Follow-up Portal: OpenAPI Specification

> This specification is automatically generated from the FastAPI backend schema.
> Do not edit manually. Re-generate via `make api-spec`.

```json
{schema_json}
```
"""
    API_DOC.write_text(content, encoding="utf-8")
    print(f"OpenAPI spec successfully written to {API_DOC}")


if __name__ == "__main__":
    main()
