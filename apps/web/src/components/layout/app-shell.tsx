import type { ReactNode } from "react";

import { Brand } from "@/components/layout/brand";
import { NavigationLinks } from "@/components/layout/navigation-links";
import type { NavigationItem } from "@/config/navigation";

type AppShellProps = {
  navigation: NavigationItem[];
  user: { name: string; detail: string };
  /** Shown at the end of the header, such as a sign-out button. */
  actions: ReactNode;
  children: ReactNode;
};

/** Sidebar and header around every signed-in page. Stacks on small screens. */
export function AppShell({ navigation, user, actions, children }: AppShellProps) {
  return (
    <div className="flex flex-1 flex-col md:flex-row">
      <aside className="flex flex-col border-b border-border bg-surface md:w-64 md:shrink-0 md:border-r md:border-b-0">
        <div className="flex h-16 items-center px-4 md:border-b md:border-border">
          <Brand />
        </div>
        <div className="overflow-x-auto px-3 pb-3 md:py-4">
          <NavigationLinks items={navigation} />
        </div>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-16 items-center justify-between gap-4 border-b border-border bg-surface px-4 md:justify-end md:px-8">
          <div className="flex min-w-0 items-center gap-3">
            <span
              aria-hidden="true"
              className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-medium text-primary-foreground"
            >
              {initials(user.name)}
            </span>
            <span className="flex min-w-0 flex-col text-sm leading-tight">
              <span className="truncate font-medium">{user.name}</span>
              <span className="truncate text-xs text-muted">{user.detail}</span>
            </span>
          </div>
          {actions}
        </header>
        <main className="flex w-full max-w-6xl flex-1 flex-col gap-6 px-4 py-6 md:px-8 md:py-8">
          {children}
        </main>
      </div>
    </div>
  );
}

function initials(name: string): string {
  const words = name.split(/\s+/).filter((word) => /^\p{L}/u.test(word));
  const letters = [words.at(0), words.length > 1 ? words.at(-1) : undefined];
  return letters.map((word) => word?.[0].toUpperCase() ?? "").join("") || "#";
}
