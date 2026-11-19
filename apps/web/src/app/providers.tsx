"use client";

import React, { useEffect, useState } from "react";

export function Providers({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(process.env.NEXT_PUBLIC_MOCKS !== "1");

  useEffect(() => {
    if (process.env.NEXT_PUBLIC_MOCKS === "1" && typeof window !== "undefined") {
      import("../../tests/mocks/browser")
        .then(({ worker }) =>
          worker.start({ onUnhandledRequest: "bypass" } as Parameters<typeof worker.start>[0])
        )
        .then(() => setReady(true))
        .catch((err) => {
          console.error("Failed to start MSW worker:", err);
          setReady(true);
        });
    }
  }, []);

  if (!ready) {
    return (
      <div className="flex h-screen items-center justify-center bg-surface-bg">
        <div className="h-6 w-6 animate-spin rounded-full border-2 border-brand-600 border-t-transparent" />
      </div>
    );
  }

  return <>{children}</>;
}
