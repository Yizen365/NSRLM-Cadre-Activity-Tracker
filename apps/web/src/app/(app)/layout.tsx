import { Suspense } from "react";

import { StaffShell } from "@/features/staff/staff-shell";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <Suspense
      fallback={
        <p role="status" className="m-auto text-sm text-muted">
          Loading your account…
        </p>
      }
    >
      <StaffShell>{children}</StaffShell>
    </Suspense>
  );
}
