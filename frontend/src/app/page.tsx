'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    // Redirect to sign-in page initially
    // The dashboard layout will handle authentication checks
    router.push('/sign-in');
  }, [router]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-lg">Loading...</div>
    </div>
  );
}