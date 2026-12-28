import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { creatableRolesFor } from "@/features/staff/roles";
import { loadScopeOptions } from "@/features/staff/scope-options";
import { getStaffSession } from "@/features/staff/session";
import { StaffForm } from "@/features/staff/staff-form";

export const metadata: Metadata = {
  title: "Add staff | NSRLM Cadre Activity Tracker",
};

export default async function NewStaffPage() {
  const { profile } = await getStaffSession();
  if (!profile) return null;

  const roles = creatableRolesFor(profile.role);
  if (roles.length === 0) notFound();

  const scopeOptions = await loadScopeOptions(roles.flatMap((item) => item.scopeFields));

  return (
    <>
      <PageHeader
        title="Add staff"
        description="They can sign in with this mobile number as soon as you add them."
      />
      <Card className="max-w-2xl p-6">
        <StaffForm roles={roles} scopeOptions={scopeOptions} />
      </Card>
    </>
  );
}
