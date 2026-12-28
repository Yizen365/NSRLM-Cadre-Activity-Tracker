import type { ComponentProps } from "react";

import { Field } from "@/components/ui/field";

export type SelectOption = {
  value: string;
  label: string;
  /** Options sharing a group are listed under that heading. */
  group?: string;
};

type SelectFieldProps = Omit<ComponentProps<"select">, "id" | "children"> & {
  label: string;
  placeholder: string;
  options: SelectOption[];
  error?: string | null;
};

export function SelectField({
  label,
  placeholder,
  options,
  error,
  ...props
}: SelectFieldProps) {
  const groups = Map.groupBy(options, (option) => option.group);

  return (
    <Field label={label} error={error}>
      {(control) => (
        <select
          className="mr-3 h-full w-full min-w-0 bg-transparent pl-3 outline-none"
          {...control}
          {...props}
        >
          <option value="">{placeholder}</option>
          {[...groups].map(([group, items]) =>
            group ? (
              <optgroup key={group} label={group}>
                <Options items={items} />
              </optgroup>
            ) : (
              <Options key="ungrouped" items={items} />
            ),
          )}
        </select>
      )}
    </Field>
  );
}

function Options({ items }: { items: SelectOption[] }) {
  return items.map(({ value, label }) => (
    <option key={value} value={value}>
      {label}
    </option>
  ));
}
