import { auth } from '../../../../lib/auth';

// Export the auth API routes
export const { GET, POST } = auth.handler;