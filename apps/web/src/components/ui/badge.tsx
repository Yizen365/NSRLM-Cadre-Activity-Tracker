import type { ReactNode } from "react";

const TONES = {
  success: "bg-success-surface text-success",
  neutral: "bg-background text-muted",
};

type BadgeProps = { tone: keyof typeof TONES; children: ReactNode };

export function Badge({ tone, children }: BadgeProps) {
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${TONES[tone]}`}
    >
      {children}
    </span>
  );
}
