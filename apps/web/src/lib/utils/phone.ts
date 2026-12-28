export const COUNTRY_CODE = "+91";

/** Converts a 10-digit Indian mobile number to E.164, or returns null. */
export function toE164(input: string): string | null {
  const digits = input.replace(/[\s-]/g, "").replace(/^\+91/, "");
  return /^[6-9]\d{9}$/.test(digits) ? `${COUNTRY_CODE}${digits}` : null;
}
