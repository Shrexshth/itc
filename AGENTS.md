# 7teen ITC Follow-up Portal: agent rules
Source of truth: docs/MASTER.md. Read the sections named in the current phase before coding.
Stack: Next.js + TypeScript strict (apps/web), FastAPI + SQLAlchemy 2 (apps/api), Supabase Postgres with RLS, Redis + ARQ.
Hard rules:
- Money is Decimal/NUMERIC, never float. Timestamps UTC. Dates are IST day-first in UI.
- Every query and every table is scoped by company_id; never bypass RLS.
- Business logic lives in services/*/core as pure functions with tests; adapters hold I/O.
- Never send real messages unless DRY_RUN=false and the tenant is live; default is dry-run.
- AI never resolves a case and never writes outbound free text. Only approved templates are sent.
- Every state change writes audit_logs; every contact writes proof_records. Both are append-only.
- No TODOs, stubs, mock data in production code. Mocks only in tests, seeds, MSW (removed by P17).
- Tests use case IDs from MASTER.md section 3 in their names. scripts/case_coverage.py must pass.
- Do not invent defaults; use MASTER.md section 8.0. Ask when unsure.
Commands: make dev | test | lint | typecheck | migrate | seed | e2e
Done means: lint, types, unit, integration, e2e smoke green; docs and OpenAPI updated; walkthrough posted; stop at the gate.
