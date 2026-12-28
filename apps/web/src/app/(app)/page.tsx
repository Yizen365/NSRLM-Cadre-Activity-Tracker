import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { ROLE_LABELS } from "@/features/staff/roles";
import { describeScope } from "@/features/staff/scope";
import { getStaffSession } from "@/features/staff/session";

export default async function HomePage() {
  const { profile } = await getStaffSession();
  // The layout explains why there is no profile.
  if (!profile) return null;

  const details = [
    { label: "Role", value: ROLE_LABELS[profile.role] },
    { label: "Scope", value: describeScope(profile) },
    { label: "Mobile", value: profile.phone },
  ];

  return (
    <>
      <PageHeader
        title="Home"
        description={`Welcome back, ${profile.full_name ?? profile.phone}`}
      />
      <Card className="flex flex-col gap-4 p-6">
        <h2 className="font-semibold">Your account</h2>
        <dl className="grid gap-4 text-sm sm:grid-cols-3">
          {details.map(({ label, value }) => (
            <div key={label} className="flex flex-col gap-1">
              <dt className="text-muted">{label}</dt>
              <dd className="font-medium">{value}</dd>
            </div>
          ))}
        </dl>
      </Card>
    </>
  );
}
