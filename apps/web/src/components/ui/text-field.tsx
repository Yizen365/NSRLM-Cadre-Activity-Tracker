import type { ComponentProps } from "react";

import { Field } from "@/components/ui/field";

type TextFieldProps = Omit<ComponentProps<"input">, "id"> & {
  label: string;
  prefix?: string;
  error?: string | null;
};

export function TextField({ label, prefix, error, ...props }: TextFieldProps) {
  return (
    <Field label={label} error={error}>
      {(control) => (
        <>
          {prefix && <span className="pl-3 text-muted">{prefix}</span>}
          <input
            className="h-full w-full min-w-0 bg-transparent px-3 outline-none"
            {...control}
            {...props}
          />
        </>
      )}
    </Field>
  );
}
