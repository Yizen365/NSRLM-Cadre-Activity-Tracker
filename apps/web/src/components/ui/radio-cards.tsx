import { useId } from "react";

export type RadioCardOption<T extends string> = {
  value: T;
  label: string;
  description: string;
};

type RadioCardsProps<T extends string> = {
  legend: string;
  name: string;
  options: RadioCardOption<T>[];
  value: T | null;
  onChange: (value: T) => void;
  error?: string | null;
};

export function RadioCards<T extends string>({
  legend,
  name,
  options,
  value,
  onChange,
  error,
}: RadioCardsProps<T>) {
  const errorId = useId();

  return (
    <fieldset aria-describedby={error ? errorId : undefined}>
      <legend className="mb-1.5 text-sm font-medium">{legend}</legend>
      <div className="grid gap-3 sm:grid-cols-2">
        {options.map((option) => (
          <label
            key={option.value}
            className="flex cursor-pointer gap-3 rounded-lg border border-input p-4 has-checked:border-primary has-checked:bg-accent has-focus-visible:outline-2 has-focus-visible:outline-offset-1 has-focus-visible:outline-primary"
          >
            <input
              type="radio"
              name={name}
              value={option.value}
              checked={option.value === value}
              onChange={() => onChange(option.value)}
              className="mt-0.5 size-4 shrink-0 accent-primary outline-none"
            />
            <span className="flex flex-col gap-0.5 text-sm">
              <span className="font-medium">{option.label}</span>
              <span className="text-muted">{option.description}</span>
            </span>
          </label>
        ))}
      </div>
      {error && (
        <p id={errorId} role="alert" className="mt-1.5 text-sm text-danger">
          {error}
        </p>
      )}
    </fieldset>
  );
}
