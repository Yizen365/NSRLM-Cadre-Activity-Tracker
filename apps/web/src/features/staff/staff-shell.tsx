import type { ReactNode } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { navigationFor } from "@/config/navigation";
import { SignOutButton } from "@/features/auth/sign-out-button";
import { ProfileUnavailable } from "@/features/staff/profile-unavailable";
import { ROLE_LABELS } from "@/features/staff/roles";
import { getStaffSession } from "@/features/staff/session";

/** App shell for the signed-in staff member, or why it cannot be shown. */
export async function StaffShell({ children }: { children: ReactNode }) {
  const session = await getStaffSession();
  if (!session.profile) return <ProfileUnavailable status={session.status} />;

  const { profile } = session;
  return (
    <AppShell
      navigation={navigationFor(profile.role)}
      user={{
        name: profile.full_name ?? profile.phone,
        detail: ROLE_LABELS[profile.role],
      }}
      actions={<SignOutButton />}
    >
      {children}
    </AppShell>
  );
}
