import type { Metadata } from "next";

import { Brand } from "@/components/layout/brand";
import { Card } from "@/components/ui/card";
import { LoginForm } from "@/features/auth/login-form";

export const metadata: Metadata = {
  title: "Staff sign in | NSRLM Cadre Activity Tracker",
};

export default function LoginPage() {
  return (
    <main className="mx-auto flex w-full max-w-sm flex-1 flex-col justify-center gap-6 px-4 py-12">
      <Brand />
      <Card className="flex flex-col gap-6 p-6">
        <h1 className="text-xl font-bold tracking-tight">Staff sign in</h1>
        <LoginForm />
      </Card>
    </main>
  );
}
