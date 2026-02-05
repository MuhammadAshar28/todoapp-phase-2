// Client-side auth utilities for Better Auth
import { createAuthClient } from "better-auth/client";

// Create the auth client instance
export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || "http://localhost:3000",
  // You can add additional client options here if needed
});

// Export convenience methods
export const { signIn, signUp, getSession, signOut } = authClient;