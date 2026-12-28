"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { HomeIcon, UsersIcon } from "@/components/ui/icons";
import type { NavigationItem } from "@/config/navigation";

const ICONS = { home: HomeIcon, staff: UsersIcon };

export function NavigationLinks({ items }: { items: NavigationItem[] }) {
  const pathname = usePathname();

  return (
    <nav aria-label="Main">
      <ul className="flex gap-1 md:flex-col">
        {items.map(({ href, label, icon }) => {
          const Icon = ICONS[icon];
          const isActive =
            href === "/" ? pathname === "/" : `${pathname}/`.startsWith(`${href}/`);

          return (
            <li key={href}>
              <Link
                href={href}
                aria-current={isActive ? "page" : undefined}
                className={`flex h-11 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-primary ${isActive ? "bg-accent text-accent-foreground" : "text-muted hover:bg-background hover:text-foreground"}`}
              >
                <Icon />
                {label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
