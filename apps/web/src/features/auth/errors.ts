import { isAuthRetryableFetchError, type AuthError } from "@supabase/supabase-js";

/** Maps a Supabase Auth error to a message that is safe to show to staff. */
export function authErrorMessage(error: AuthError): string {
  switch (error.code) {
    case "otp_disabled":
    case "signup_disabled":
    case "user_not_found":
      return "This number is not registered for staff access. Contact your administrator.";
    case "user_banned":
      return "This account cannot sign in. Contact your administrator.";
    case "otp_expired":
      return "That code is incorrect or has expired. Check it or request a new one.";
    case "over_sms_send_rate_limit":
    case "over_request_rate_limit":
      return "Too many attempts. Wait a minute and try again.";
    case "sms_send_failed":
      return "We could not send the code. Try again shortly.";
  }

  return isAuthRetryableFetchError(error)
    ? "We could not reach the sign-in service. Check your connection and try again."
    : "Something went wrong. Try again.";
}
