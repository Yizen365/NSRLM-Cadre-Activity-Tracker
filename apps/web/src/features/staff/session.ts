import { cache } from "react";

import { ApiError } from "@/lib/api/client";
import { getMyProfile, type StaffProfile } from "@/lib/api/staff";

type StaffSession =
  | { profile: StaffProfile }
  | { profile: null; status: number | null };

/** The signed-in staff member, fetched once per request. */
export const getStaffSession = cache(async (): Promise<StaffSession> => {
  try {
    return { profile: await getMyProfile() };
  } catch (error) {
    if (!(error instanceof ApiError)) throw error;
    return { profile: null, status: error.status };
  }
});
