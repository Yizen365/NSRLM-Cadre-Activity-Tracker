"use client";

import { useEffect, useState, type SubmitEvent } from "react";

import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/text-field";
import { authErrorMessage } from "@/features/auth/errors";
import { createClient } from "@/lib/supabase/client";
import { COUNTRY_CODE, toE164 } from "@/lib/utils/phone";

const CODE_LENGTH = 6;
const RESEND_DELAY_SECONDS = 60;

export function LoginForm() {
  const [phoneInput, setPhoneInput] = useState("");
  // Set once a code has been sent; decides which step is shown.
  const [sentTo, setSentTo] = useState<string | null>(null);
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isPending, setIsPending] = useState(false);
  const [resendIn, setResendIn] = useState(0);

  useEffect(() => {
    if (resendIn === 0) return;
    const timer = setTimeout(() => setResendIn(resendIn - 1), 1000);
    return () => clearTimeout(timer);
  }, [resendIn]);

  async function sendCode(phone: string) {
    setIsPending(true);
    setError(null);
    const { error } = await createClient().auth.signInWithOtp({
      phone,
      // Staff accounts are provisioned by administrators only.
      options: { shouldCreateUser: false },
    });
    setIsPending(false);

    if (error) {
      setError(authErrorMessage(error));
      return;
    }
    setCode("");
    setSentTo(phone);
    setResendIn(RESEND_DELAY_SECONDS);
  }

  async function handlePhoneSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const phone = toE164(phoneInput);
    if (!phone) {
      setError("Enter a valid 10-digit mobile number.");
      return;
    }
    await sendCode(phone);
  }

  async function handleCodeSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!sentTo) return;
    if (code.length !== CODE_LENGTH) {
      setError(`Enter the ${CODE_LENGTH}-digit code.`);
      return;
    }

    setIsPending(true);
    setError(null);
    const { error } = await createClient().auth.verifyOtp({
      phone: sentTo,
      token: code,
      type: "sms",
    });

    if (error) {
      setError(authErrorMessage(error));
      setIsPending(false);
      return;
    }
    // proxy.ts sends signed-in users from /login to the home page. Reloading
    // rather than navigating discards anything cached for a previous user.
    window.location.reload();
  }

  function changeNumber() {
    setSentTo(null);
    setCode("");
    setError(null);
    setResendIn(0);
  }

  if (!sentTo) {
    return (
      <form key="phone" onSubmit={handlePhoneSubmit} noValidate className="flex flex-col gap-5">
        <TextField
          label="Mobile number"
          name="phone"
          type="tel"
          autoComplete="tel-national"
          prefix={COUNTRY_CODE}
          value={phoneInput}
          onChange={(event) => setPhoneInput(event.target.value)}
          error={error}
          autoFocus
        />
        <Button type="submit" disabled={isPending}>
          {isPending ? "Sending code…" : "Send code"}
        </Button>
      </form>
    );
  }

  return (
    <form key="code" onSubmit={handleCodeSubmit} noValidate className="flex flex-col gap-5">
      <p className="text-sm text-muted" role="status">
        Enter the code sent to {sentTo}.
      </p>
      <TextField
        label="Verification code"
        name="code"
        inputMode="numeric"
        autoComplete="one-time-code"
        maxLength={CODE_LENGTH}
        value={code}
        onChange={(event) => setCode(event.target.value.replace(/\D/g, ""))}
        error={error}
        autoFocus
      />
      <Button type="submit" disabled={isPending}>
        {isPending ? "Please wait…" : "Sign in"}
      </Button>
      <div className="flex justify-between">
        <Button variant="link" onClick={changeNumber} disabled={isPending}>
          Change number
        </Button>
        <Button
          variant="link"
          onClick={() => sendCode(sentTo)}
          disabled={isPending || resendIn > 0}
        >
          {resendIn > 0 ? `Resend in ${resendIn}s` : "Resend code"}
        </Button>
      </div>
    </form>
  );
}
