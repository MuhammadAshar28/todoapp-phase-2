'use client';

'use client';

import { useState, useEffect } from 'react';
import { getSession } from '../../lib/auth-client';
import TaskList from '../../components/tasks/TaskList';

export default function DashboardPage() {
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const session = await getSession();
        if (session) {
          setUser(session.user);
        }
      } catch (error) {
        console.error('Error fetching user:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[calc(100vh-4rem)]">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <div className="px-4 py-6 sm:px-0">
        <h1 className="text-2xl font-bold text-gray-900">Welcome back, {user?.email}!</h1>
        <p className="mt-2 text-gray-600">Manage your tasks efficiently.</p>

        <div className="mt-8">
          <TaskList />
        </div>
      </div>
    </div>
  );
}