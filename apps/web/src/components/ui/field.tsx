import { useId, type ReactNode } from "react";

/** Props an input needs to be tied to its label and error message. */
export type FieldControlProps = {
  id: string;
  "aria-invalid": boolean;
  "aria-describedby": string | undefined;
};

type FieldProps = {
  label: string;
  error?: string | null;
  children: (control: FieldControlProps) => ReactNode;
};

/** Label, bordered control and error message shared by all form fields. */
export function Field({ label, error, children }: FieldProps) {
  const id = useId();
  const errorId = `${id}-error`;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium">
        {label}
      </label>
      <div
        className={`flex h-11 items-center rounded-lg border bg-surface focus-within:outline-2 focus-within:outline-offset-1 focus-within:outline-primary ${error ? "border-danger" : "border-input"}`}
      >
        {children({
          id,
          "aria-invalid": Boolean(error),
          "aria-describedby": error ? errorId : undefined,
        })}
      </div>
      {error && (
        <p id={errorId} role="alert" className="text-sm text-danger">
          {error}
        </p>
      )}
    </div>
  );
}
