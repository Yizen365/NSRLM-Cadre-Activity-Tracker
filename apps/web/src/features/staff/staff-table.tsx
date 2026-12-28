import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { ROLE_LABELS } from "@/features/staff/roles";
import { describeScope } from "@/features/staff/scope";
import type { StaffListItem } from "@/lib/api/staff";

const COLUMNS = ["Name", "Role", "Scope", "Mobile", "Status"];

export function StaffTable({ staff }: { staff: StaffListItem[] }) {
  if (staff.length === 0) {
    return (
      <Card>
        <p className="text-sm text-muted">No staff accounts yet.</p>
      </Card>
    );
  }

  return (
    <Card className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-border text-muted">
          <tr>
            {COLUMNS.map((column) => (
              <th key={column} scope="col" className="px-6 py-3 font-medium">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {staff.map((member) => (
            <tr key={member.id} className="whitespace-nowrap">
              <td className="px-6 py-4 font-medium">{member.full_name ?? "Not provided"}</td>
              <td className="px-6 py-4">{ROLE_LABELS[member.role]}</td>
              <td className="px-6 py-4">{describeScope(member)}</td>
              <td className="px-6 py-4 tabular-nums">{member.phone}</td>
              <td className="px-6 py-4">
                {member.account_status === "active" ? (
                  <Badge tone="success">Active</Badge>
                ) : (
                  <Badge tone="neutral">Inactive</Badge>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}
