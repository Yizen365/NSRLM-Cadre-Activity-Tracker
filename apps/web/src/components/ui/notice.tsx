import type { ReactNode } from "react";

const TONES = {
  success: "bg-success-surface text-success",
  danger: "bg-danger-surface text-danger",
};

type NoticeProps = { tone: keyof typeof TONES; children: ReactNode };

export function Notice({ tone, children }: NoticeProps) {
  return (
    <div
      role={tone === "danger" ? "alert" : "status"}
      className={`rounded-lg px-4 py-3 text-sm ${TONES[tone]}`}
    >
      {children}
    </div>
  );
}
