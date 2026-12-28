import type { StaffRole } from "@/lib/api/staff";

export type NavigationIcon = "home" | "staff";

export type NavigationItem = {
  href: string;
  label: string;
  icon: NavigationIcon;
  /** Roles that see the item. Omit to show it to everyone. */
  roles?: StaffRole[];
};

const NAVIGATION: NavigationItem[] = [
  { href: "/", label: "Home", icon: "home" },
  { href: "/staff", label: "Staff accounts", icon: "staff", roles: ["state_admin"] },
];

export function navigationFor(role: StaffRole): NavigationItem[] {
  return NAVIGATION.filter((item) => !item.roles || item.roles.includes(role));
}
