import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/authService';

export type UserRole = 'SUPER_ADMIN' | 'BLOOD_BANK_ADMIN' | 'DONOR' | 'HOSPITAL';

export interface User {
  id: string;
  username: string;
  role: UserRole;
  fullName: string;
  email?: string;
}

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  register: (data: any) => Promise<void>;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('token');
      const storedUser = localStorage.getItem('user');

      if (token && storedUser) {
        setUser(JSON.parse(storedUser));
        // Optionally verify token/refresh profile here
      }
      setLoading(false);
    };
    initAuth();
  }, []);

  const login = async (username: string, password: string) => {
    try {
      const data = await authService.login(username, password);
      const authUser: User = {
        id: data.user_id.toString(),
        username: data.username,
        role: data.role as UserRole,
        fullName: data.username, // Profile endpoint can provide better name if needed
      };

      setUser(authUser);
      localStorage.setItem('token', data.access);
      localStorage.setItem('user', JSON.stringify(authUser));
    } catch (error: any) {
      throw new Error(error.message || 'Login failed');
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('user');
    localStorage.removeItem('token');
  };

  const register = async (data: any) => {
    try {
      const result = await authService.register(data);
      // After registration, usually we login or redirect to login
      // For simplicity, let's just log them in if the response has tokens
      if (result.access) {
        const authUser: User = {
          id: result.id.toString(),
          username: result.username,
          role: result.role as UserRole,
          fullName: result.username,
        };
        setUser(authUser);
        localStorage.setItem('token', result.access);
        localStorage.setItem('user', JSON.stringify(authUser));
      }
    } catch (error: any) {
      throw new Error(error.message || 'Registration failed');
    }
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, register, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
