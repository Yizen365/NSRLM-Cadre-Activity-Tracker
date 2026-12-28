import { apiFetch } from "@/lib/api/client";

export type StaffRole =
  | "clf_manager"
  | "area_coordinator"
  | "block_admin"
  | "state_project_manager"
  | "state_admin";

export type StaffProfile = {
  id: string;
  phone: string;
  full_name: string | null;
  role: StaffRole;
  block_id: string | null;
  block_name: string | null;
  clf_id: string | null;
  clf_name: string | null;
  thematic_id: string | null;
  thematic_name: string | null;
};

export type StaffListItem = StaffProfile & {
  account_status: "active" | "inactive";
};

/** Scope IDs are required or rejected by the API depending on the role. */
export type NewStaff = {
  role: StaffRole;
  phone: string;
  full_name: string | null;
  block_id?: string;
  thematic_id?: string;
};

export function getMyProfile(): Promise<StaffProfile> {
  return apiFetch<StaffProfile>("/staff/me");
}

/** Accounts managed by the signed-in staff member. */
export function getManagedStaff(): Promise<StaffListItem[]> {
  return apiFetch<StaffListItem[]>("/staff");
}

export function createStaff(staff: NewStaff): Promise<StaffProfile> {
  return apiFetch<StaffProfile>("/staff", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(staff),
  });
}
