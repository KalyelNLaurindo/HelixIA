'use client';

import { ThemeProvider as MuiThemeProvider, CssBaseline } from '@mui/material';
import { useThemeStore } from '@/store/themeStore';
import { createAppTheme } from '@/lib/theme';
import { useEffect, useState } from 'react';

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const { mode } = useThemeStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const theme = createAppTheme(mode);

  if (!mounted) {
    return <>{children}</>;
  }

  return (
    <MuiThemeProvider theme={theme}>
      <CssBaseline />
      {children}
    </MuiThemeProvider>
  );
}

