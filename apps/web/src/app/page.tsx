export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8 bg-surface-bg">
      <div className="w-full max-w-xl rounded-xl bg-surface-card p-8 shadow-sm border border-surface-border">
        <div className="flex items-center gap-3 mb-6">
          <div className="h-10 w-10 rounded-lg bg-navy-900 flex items-center justify-center text-white font-bold text-xl">
            17
          </div>
          <div>
            <h1 className="text-xl font-bold text-navy-900">7teen ITC Follow-up Portal</h1>
            <p className="text-sm text-content-muted">Foundation & Core Tooling (Phase P0)</p>
          </div>
        </div>

        <div className="rounded-lg bg-brand-50 p-4 border border-brand-100 mb-6">
          <p className="text-sm font-medium text-brand-700">
            System status: Operational
          </p>
          <p className="text-xs text-content-muted mt-1">
            Stack: Next.js + TypeScript strict, FastAPI + SQLAlchemy 2, ARQ workers, Supabase Postgres.
          </p>
        </div>

        <div className="flex justify-between items-center text-xs text-content-muted border-t border-surface-border pt-4">
          <span>Version 1.0 (P0)</span>
          <span>Single Source of Truth: docs/MASTER.md</span>
        </div>
      </div>
    </main>
  );
}
