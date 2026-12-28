import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ButtonLink } from "@/components/ui/button";
import { PlusIcon } from "@/components/ui/icons";
import { PageHeader } from "@/components/ui/page-header";
import { creatableRolesFor } from "@/features/staff/roles";
import { getStaffSession } from "@/features/staff/session";
import { StaffTable } from "@/features/staff/staff-table";
import { getManagedStaff } from "@/lib/api/staff";

export const metadata: Metadata = {
  title: "Staff accounts | NSRLM Cadre Activity Tracker",
};

export default async function StaffPage() {
  const { profile } = await getStaffSession();
  if (!profile) return null;
  if (creatableRolesFor(profile.role).length === 0) notFound();

  return (
    <>
      <PageHeader
        title="Staff accounts"
        description="Accounts you create and manage."
        action={
          <ButtonLink href="/staff/new">
            <PlusIcon className="size-4" />
            Add staff
          </ButtonLink>
        }
      />
      <StaffTable staff={await getManagedStaff()} />
    </>
  );
}
