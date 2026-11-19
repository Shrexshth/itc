import { handlers } from "./handlers";

export async function initMocks(): Promise<void> {
  if (typeof window === "undefined") {
    return;
  }
  const { setupWorker } = await import("msw/browser");
  const worker = setupWorker(...handlers);
  await worker.start({ quiet: true });
}
