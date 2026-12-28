import type { SelectOption } from "@/components/ui/select-field";
import type { ScopeField } from "@/features/staff/roles";
import { getBlocks, getThematics } from "@/lib/api/lookups";

export type ScopeOptions = Partial<Record<ScopeField, SelectOption[]>>;

const LOADERS: Record<ScopeField, () => Promise<SelectOption[]>> = {
  block: async () =>
    (await getBlocks()).map(({ id, name, district_name }) => ({
      value: id,
      label: name,
      group: district_name,
    })),
  thematic: async () =>
    (await getThematics()).map(({ id, name }) => ({ value: id, label: name })),
};

/** Loads the choices for the given scope fields only. */
export async function loadScopeOptions(fields: ScopeField[]): Promise<ScopeOptions> {
  const entries = await Promise.all(
    [...new Set(fields)].map(async (field) => [field, await LOADERS[field]()] as const),
  );
  return Object.fromEntries(entries);
}
