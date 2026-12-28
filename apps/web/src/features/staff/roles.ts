import type { StaffRole } from "@/lib/api/staff";

export const ROLE_LABELS: Record<StaffRole, string> = {
  clf_manager: "CLF Manager",
  area_coordinator: "Area Coordinator",
  block_admin: "Block Admin",
  state_project_manager: "State Project Manager",
  state_admin: "State Admin",
};

/** Part of a staff member's scope that the creator picks from a list. */
export type ScopeField = "block" | "thematic";

export type CreatableRole = {
  role: StaffRole;
  description: string;
  scopeFields: ScopeField[];
};

/**
 * The accounts each role can create, and what they choose for each one.
 * FastAPI enforces the same rules; this only decides what the form shows.
 */
const CREATABLE_ROLES: Partial<Record<StaffRole, CreatableRole[]>> = {
  state_admin: [
    {
      role: "block_admin",
      description: "Manages accounts within one block.",
      scopeFields: ["block"],
    },
    {
      role: "state_project_manager",
      description: "Gives final review of reports for one thematic, across the state.",
      scopeFields: ["thematic"],
    },
  ],
};

export function creatableRolesFor(role: StaffRole): CreatableRole[] {
  return CREATABLE_ROLES[role] ?? [];
}
