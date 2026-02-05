'use client';

import { useState, useEffect, createContext, useContext } from 'react';
import { auth } from '../lib/auth';

interface User {
  id: string;
  email: string;
  createdAt: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is already logged in
    const checkSession = async () => {
      try {
        const session = await auth.getSession();
        if (session) {
          setUser({
            id: session.userId,
            email: session.email,
            createdAt: session.createdAt,
          });
        }
      } catch (error) {
        console.error('Error checking session:', error);
      } finally {
        setLoading(false);
      }
    };

    checkSession();
  }, []);

  const signIn = async (email: string, password: string) => {
    try {
      const response = await auth.signIn.email({
        email,
        password,
      });

      if (!response?.error) {
        setUser({
          id: response.session.userId,
          email: response.user.email,
          createdAt: response.user.createdAt,
        });
      } else {
        throw new Error(response.error.message);
      }
    } catch (error) {
      throw error;
    }
  };

  const signUp = async (email: string, password: string) => {
    try {
      const response = await auth.signUp.email({
        email,
        password,
      });

      if (!response?.error) {
        setUser({
          id: response.user.id,
          email: response.user.email,
          createdAt: response.user.createdAt,
        });
      } else {
        throw new Error(response.error.message);
      }
    } catch (error) {
      throw error;
    }
  };

  const signOut = async () => {
    try {
      await auth.signOut();
      setUser(null);
    } catch (error) {
      console.error('Error signing out:', error);
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, signIn, signUp, signOut }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}