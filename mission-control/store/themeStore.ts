import { create } from 'zustand';

interface ThemeState {
  mode: 'light' | 'dark';
  toggleMode: () => void;
  setMode: (mode: 'light' | 'dark') => void;
}

export const useThemeStore = create<ThemeState>((set) => ({
  mode: typeof window !== 'undefined' 
    ? (localStorage.getItem('helixia-theme') as 'light' | 'dark') || 'dark'
    : 'dark',
  toggleMode: () =>
    set((state) => {
      const newMode = state.mode === 'dark' ? 'light' : 'dark';
      if (typeof window !== 'undefined') {
        localStorage.setItem('helixia-theme', newMode);
      }
      return { mode: newMode };
    }),
  setMode: (mode) => {
    if (typeof window !== 'undefined') {
      localStorage.setItem('helixia-theme', mode);
    }
    set({ mode });
  },
}));

