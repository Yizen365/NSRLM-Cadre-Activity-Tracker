import type { StaffProfile } from "@/lib/api/staff";

/** For example "Chümoukedima", "State · Livelihoods" or "State". */
export function describeScope(staff: StaffProfile): string {
  return [staff.block_name ?? "State", staff.clf_name, staff.thematic_name]
    .filter(Boolean)
    .join(" · ");
}
