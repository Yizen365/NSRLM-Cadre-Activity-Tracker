import { createClient } from "@/lib/supabase/server";

const TIMEOUT_MS = 10_000;

/**
 * A failed FastAPI request. `status` is null when the API was unreachable.
 * `detail` is the API's own message, when it sent one.
 */
export class ApiError extends Error {
  constructor(
    readonly status: number | null,
    readonly detail: string | null = null,
  ) {
    super(status ? `API responded with ${status}` : "API is unreachable");
    this.name = "ApiError";
  }
}

function apiUrl(path: string): string {
  const baseUrl = process.env.API_URL;
  if (!baseUrl) throw new Error("API_URL is not set. See .env.example.");
  return `${baseUrl.replace(/\/+$/, "")}/api/v1${path}`;
}

/** Calls FastAPI as the signed-in user. Server-side only. */
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const supabase = await createClient();
  // FastAPI verifies the token itself, so it is only forwarded here.
  const { data } = await supabase.auth.getSession();
  const url = apiUrl(path);

  const headers = new Headers(init.headers);
  if (data.session) {
    headers.set("Authorization", `Bearer ${data.session.access_token}`);
  }

  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers,
      cache: "no-store",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    throw new ApiError(null);
  }

  if (!response.ok) throw new ApiError(response.status, await errorDetail(response));
  return response.json() as Promise<T>;
}

/** FastAPI sends `detail` as text, or as a list for request validation errors. */
async function errorDetail(response: Response): Promise<string | null> {
  const body: unknown = await response.json().catch(() => null);
  if (typeof body !== "object" || body === null || !("detail" in body)) return null;
  return typeof body.detail === "string" ? body.detail : null;
}
