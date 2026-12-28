"use server";

import { redirect } from "next/navigation";

import { createClient } from "@/lib/supabase/server";

export async function signOut() {
  const supabase = await createClient();
  // This device only; other sessions of the same account stay signed in.
  await supabase.auth.signOut({ scope: "local" });
  redirect("/login");
}
