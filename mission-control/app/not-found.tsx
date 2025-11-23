import { Box, Typography, Button } from '@mui/material';
import { Layout } from '@/components/Layout';
import Link from 'next/link';

export default function NotFound() {
  return (
    <Layout>
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          minHeight: '60vh',
          textAlign: 'center',
        }}
      >
        <Typography variant="h1" fontWeight={700} gutterBottom>
          404
        </Typography>
        <Typography variant="h5" gutterBottom>
          Página não encontrada
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 4 }}>
          A página que você está procurando não existe.
        </Typography>
        <Button component={Link} href="/" variant="contained">
          Voltar ao Dashboard
        </Button>
      </Box>
    </Layout>
  );
}

