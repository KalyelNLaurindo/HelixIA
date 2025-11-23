import { create } from 'zustand';
import { apiClient } from '@/lib/api';

interface User {
  id: string;
  username: string;
  email: string;
  role: 'admin' | 'user';
}

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<boolean>;
  register: (username: string, email: string, password: string, role?: string) => Promise<boolean>;
  logout: () => void;
  checkAuth: () => Promise<void>;
  error: string | null;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  error: null,

  login: async (username: string, password: string) => {
    try {
      set({ error: null });
      const response = await apiClient.login(username, password);
      
      const user: User = {
        id: response.user.id,
        username: response.user.username,
        email: response.user.email,
        role: response.user.role as 'admin' | 'user',
      };
      
      if (typeof window !== 'undefined') {
        localStorage.setItem('helixia-user', JSON.stringify(user));
      }
      
      set({ 
        user, 
        token: response.access_token, 
        isAuthenticated: true,
        error: null
      });
      return true;
    } catch (error: any) {
      const errorMessage = error.message || 'Erro ao fazer login';
      set({ error: errorMessage, isAuthenticated: false });
      console.error('Login error:', error);
      return false;
    }
  },

  register: async (username: string, email: string, password: string, role: string = 'user') => {
    try {
      set({ error: null });
      const response = await apiClient.register(username, email, password, role);
      
      const user: User = {
        id: response.user.id,
        username: response.user.username,
        email: response.user.email,
        role: response.user.role as 'admin' | 'user',
      };
      
      if (typeof window !== 'undefined') {
        localStorage.setItem('helixia-user', JSON.stringify(user));
      }
      
      set({ 
        user, 
        token: response.access_token, 
        isAuthenticated: true,
        error: null
      });
      return true;
    } catch (error: any) {
      const errorMessage = error.message || 'Erro ao registrar';
      set({ error: errorMessage, isAuthenticated: false });
      console.error('Register error:', error);
      return false;
    }
  },

  logout: () => {
    apiClient.setToken(null);
    if (typeof window !== 'undefined') {
      localStorage.removeItem('helixia-token');
      localStorage.removeItem('helixia-user');
    }
    set({ user: null, token: null, isAuthenticated: false, error: null });
  },

  checkAuth: async () => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('helixia-token');
      const userStr = localStorage.getItem('helixia-user');
      
      if (token && userStr) {
        try {
          const user = JSON.parse(userStr);
          apiClient.setToken(token);
          
          // Verify token is still valid by calling /auth/me
          try {
            const currentUser = await apiClient.getCurrentUser();
            set({ 
              user: {
                id: currentUser.user_id || user.id,
                username: currentUser.username,
                email: currentUser.email,
                role: currentUser.role as 'admin' | 'user',
              }, 
              token, 
              isAuthenticated: true 
            });
          } catch (error) {
            // Token invalid, clear auth
            get().logout();
          }
        } catch (error) {
          console.error('Error parsing user data:', error);
          get().logout();
        }
      }
    }
  },
}));

