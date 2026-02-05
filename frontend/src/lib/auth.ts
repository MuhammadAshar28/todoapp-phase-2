// This file configures Better Auth server-side
// For client-side operations, we'll use the client API

import { betterAuth } from "better-auth";

export const auth = betterAuth({
  secret: process.env.JWT_SECRET || "your-super-secret-jwt-key-here-make-it-long-and-random",
  // Additional auth configuration
  socialProviders: {
    // Add social providers if needed
  },
  emailAndPassword: {
    enabled: true,
  },
  session: {
    expires: 7 * 24 * 60 * 60 * 1000, // 7 days
  },
});