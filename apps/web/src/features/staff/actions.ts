"use server";

import { revalidatePath } from "next/cache";

import { ApiError } from "@/lib/api/client";
import { createStaff, type NewStaff } from "@/lib/api/staff";

export type CreateStaffResult = { ok: true } | { ok: false; message: string };

export async function createStaffAccount(staff: NewStaff): Promise<CreateStaffResult> {
  try {
    await createStaff(staff);
  } catch (error) {
    if (!(error instanceof ApiError)) throw error;
    return { ok: false, message: errorMessage(error) };
  }

  revalidatePath("/staff");
  return { ok: true };
}

function errorMessage({ status, detail }: ApiError): string {
  switch (status) {
    case 409:
      return detail ?? "This account conflicts with an existing one.";
    case 401:
      return "Your session has expired. Sign in again.";
    case 403:
      return "You do not have permission to create this account.";
    case 422:
      return "Some details are not valid. Check them and try again.";
    default:
      return "We could not confirm that the account was created. Check the staff list before trying again.";
  }
}
