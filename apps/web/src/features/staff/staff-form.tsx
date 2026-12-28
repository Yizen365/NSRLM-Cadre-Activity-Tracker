"use client";

import { useState, useTransition, type SubmitEvent } from "react";

import { Button, ButtonLink } from "@/components/ui/button";
import { Notice } from "@/components/ui/notice";
import { RadioCards } from "@/components/ui/radio-cards";
import { SelectField } from "@/components/ui/select-field";
import { TextField } from "@/components/ui/text-field";
import { createStaffAccount } from "@/features/staff/actions";
import { ROLE_LABELS, type CreatableRole, type ScopeField } from "@/features/staff/roles";
import type { ScopeOptions } from "@/features/staff/scope-options";
import type { StaffRole } from "@/lib/api/staff";
import { COUNTRY_CODE, toE164 } from "@/lib/utils/phone";

const SCOPE_FIELDS = {
  block: { label: "Block", placeholder: "Select a block", key: "block_id" },
  thematic: { label: "Thematic", placeholder: "Select a thematic", key: "thematic_id" },
} as const satisfies Record<ScopeField, object>;

type Errors = Partial<Record<"role" | "phone" | ScopeField, string>>;

type StaffFormProps = {
  /** Roles the signed-in staff member can create. */
  roles: CreatableRole[];
  /** Choices for every scope field those roles use. */
  scopeOptions: ScopeOptions;
};

/** Creates a staff account. The chosen role decides which scope fields appear. */
export function StaffForm({ roles, scopeOptions }: StaffFormProps) {
  const [role, setRole] = useState<StaffRole | null>(null);
  const [scope, setScope] = useState<Partial<Record<ScopeField, string>>>({});
  const [fullName, setFullName] = useState("");
  const [phoneInput, setPhoneInput] = useState("");
  const [errors, setErrors] = useState<Errors>({});
  const [failure, setFailure] = useState<string | null>(null);
  const [created, setCreated] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  const scopeFields = roles.find((item) => item.role === role)?.scopeFields ?? [];

  function selectRole(next: StaffRole) {
    setRole(next);
    setErrors({});
    setFailure(null);
  }

  function clearError(field: keyof Errors) {
    setErrors((current) => ({ ...current, [field]: undefined }));
  }

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    setFailure(null);
    setCreated(null);

    const phone = toE164(phoneInput);
    const nextErrors: Errors = {};
    if (!role) nextErrors.role = "Choose a role.";
    if (!phone) nextErrors.phone = "Enter a valid 10-digit mobile number.";
    for (const field of scopeFields) {
      if (!scope[field]) nextErrors[field] = `${SCOPE_FIELDS[field].placeholder}.`;
    }
    setErrors(nextErrors);
    if (!role || !phone || Object.keys(nextErrors).length > 0) return;

    // Only the chosen role's fields are sent, even if others were filled earlier.
    const scopeIds = Object.fromEntries(
      scopeFields.map((field) => [SCOPE_FIELDS[field].key, scope[field]]),
    );
    const name = fullName.trim();

    startTransition(async () => {
      try {
        const result = await createStaffAccount({
          role,
          phone,
          full_name: name || null,
          ...scopeIds,
        });
        if (!result.ok) {
          setFailure(result.message);
          return;
        }
        // The role stays selected, so several accounts can be added in a row.
        setCreated(`${name || phone} was added as ${ROLE_LABELS[role]} and can sign in now.`);
        setScope({});
        setFullName("");
        setPhoneInput("");
      } catch {
        setFailure(
          "We could not reach the server. Check the staff list before trying again.",
        );
      }
    });
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-6">
      {created && <Notice tone="success">{created}</Notice>}
      {failure && <Notice tone="danger">{failure}</Notice>}

      <RadioCards
        legend="Role"
        name="role"
        options={roles.map((item) => ({
          value: item.role,
          label: ROLE_LABELS[item.role],
          description: item.description,
        }))}
        value={role}
        onChange={selectRole}
        error={errors.role}
      />

      {scopeFields.map((field) => {
        const options = scopeOptions[field] ?? [];
        const { label, placeholder } = SCOPE_FIELDS[field];
        return (
          <SelectField
            key={field}
            label={label}
            name={field}
            placeholder={options.length > 0 ? placeholder : "None available yet"}
            options={options}
            value={scope[field] ?? ""}
            onChange={(event) => {
              setScope({ ...scope, [field]: event.target.value });
              clearError(field);
            }}
            error={errors[field]}
          />
        );
      })}

      <TextField
        label="Full name (optional)"
        name="full_name"
        autoComplete="off"
        value={fullName}
        onChange={(event) => setFullName(event.target.value)}
      />
      <TextField
        label="Mobile number"
        name="phone"
        type="tel"
        autoComplete="off"
        prefix={COUNTRY_CODE}
        value={phoneInput}
        onChange={(event) => {
          setPhoneInput(event.target.value);
          clearError("phone");
        }}
        error={errors.phone}
      />

      <div className="flex gap-3">
        <Button type="submit" disabled={isPending}>
          {isPending ? "Adding…" : "Add staff"}
        </Button>
        <ButtonLink href="/staff" variant="secondary">
          Back to list
        </ButtonLink>
      </div>
    </form>
  );
}
