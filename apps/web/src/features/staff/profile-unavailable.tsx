import type { ReactNode } from "react";

import { Card } from "@/components/ui/card";
import { RetryButton } from "@/components/ui/retry-button";
import { SignOutButton } from "@/features/auth/sign-out-button";

/** Explains why the signed-in user's staff account could not be loaded. */
export function ProfileUnavailable({ status }: { status: number | null }) {
  if (status === 403) {
    return (
      <Message title="No active staff account">
        You are signed in, but this number has no active staff account. Contact your
        administrator.
      </Message>
    );
  }

  if (status === 401) {
    return (
      <Message title="Your session is not valid">Sign out, then sign in again.</Message>
    );
  }

  return (
    <Message title="Service unavailable" action={<RetryButton />}>
      We could not load your account. Try again shortly.
    </Message>
  );
}

type MessageProps = { title: string; action?: ReactNode; children: ReactNode };

function Message({ title, action, children }: MessageProps) {
  return (
    <main className="mx-auto flex w-full max-w-lg flex-1 flex-col justify-center px-4 py-12">
      <Card className="flex flex-col gap-4 p-6">
        <h1 className="text-xl font-bold tracking-tight">{title}</h1>
        <p className="text-sm text-muted">{children}</p>
        <div className="flex gap-3">
          {action}
          <SignOutButton />
        </div>
      </Card>
    </main>
  );
}
