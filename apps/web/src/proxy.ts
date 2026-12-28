import { createServerClient } from "@supabase/ssr"; 
import { NextResponse, type NextRequest } from "next/server"; 


export async function proxy(request: NextRequest) {
    let response = NextResponse.next({request});
    const supabase = createServerClient(
        process.env.NEXT_PUBLIC_SUPABASE_URL!,
        process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
        {
            cookies: {
                getAll: () => request.cookies.getAll(), 
                setAll: (list, headers) => { 
                    list.forEach(({ name, value }) => request.cookies.set(name, value));
                    response = NextResponse.next({ request });
                    list.forEach(({ name, value, options }) => response.cookies.set(name, value, options));
                    Object.entries(headers).forEach(([k, v]) => response.headers.set(k, v)); 
                },
            },
        },
    );
    const { data } = await supabase.auth.getClaims(); 
    const isSignedIn = Boolean(data?.claims);
    const isLoginPage = request.nextUrl.pathname === "/login";

    if (isSignedIn === isLoginPage) {
        const redirect = NextResponse.redirect(new URL(isSignedIn ? "/" : "/login", request.url));
        // Keep any session cookies that were refreshed or cleared above.
        response.cookies.getAll().forEach((cookie) => redirect.cookies.set(cookie));
        return redirect;
    }
    return response; 
}

export const config = { 
    matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"], 
};