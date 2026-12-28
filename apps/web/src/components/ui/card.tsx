import type { ReactNode } from "react";

type CardProps = { className?: string; children: ReactNode };

export function Card({ className = "p-6", children }: CardProps) {
  return (
    <section
      className={`rounded-xl border border-border bg-surface shadow-xs ${className}`}
    >
      {children}
    </section>
  );
}
