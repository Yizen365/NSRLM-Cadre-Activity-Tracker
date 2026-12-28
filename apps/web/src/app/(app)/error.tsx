"use client";

import { Card } from "@/components/ui/card";
import { RetryButton } from "@/components/ui/retry-button";

export default function ErrorPage() {
  return (
    <Card className="flex flex-col gap-4 p-6">
      <h1 className="text-xl font-bold tracking-tight">This page could not be loaded</h1>
      <p className="text-sm text-muted">Something went wrong. Try again shortly.</p>
      <RetryButton />
    </Card>
  );
}
