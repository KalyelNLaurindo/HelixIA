'use client';

import { useEffect, useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  CircularProgress,
  Alert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
} from '@mui/material';
import ModelTrainingIcon from '@mui/icons-material/ModelTraining';
import DownloadIcon from '@mui/icons-material/Download';
import { Layout } from '@/components/Layout';
import { apiClient, ModelInfo } from '@/lib/api';

export default function ModelCenter() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchModels = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await apiClient.getModels();
      setModels(data);
    } catch (err: any) {
      setError(err.message || 'Erro ao carregar modelos');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchModels();
    const interval = setInterval(fetchModels, 15000);
    return () => clearInterval(interval);
  }, []);

  const formatSize = (mb: number) => {
    if (mb < 1024) return `${mb.toFixed(2)} MB`;
    return `${(mb / 1024).toFixed(2)} GB`;
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleString('pt-BR');
  };

  return (
    <Layout>
      <Box>
        <Box sx={{ mb: 4, display: 'flex', alignItems: 'center', gap: 2 }}>
          <ModelTrainingIcon sx={{ fontSize: 40, color: 'primary.main' }} />
          <Box>
            <Typography variant="h4" fontWeight={700}>
              Model Center
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Gerenciamento do ciclo de vida dos modelos
            </Typography>
          </Box>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Summary Cards */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Total de Modelos
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {models.length}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Tamanho Total
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {formatSize(models.reduce((sum: number, m: ModelInfo) => sum + m.size_mb, 0))}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Modelo Mais Recente
                </Typography>
                <Typography variant="h6" fontWeight={600}>
                  {models.length > 0
                    ? models.sort((a, b) => 
                        (b.created_at || '').localeCompare(a.created_at || '')
                      )[0]?.name || 'N/A'
                    : 'N/A'}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Models Table */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom fontWeight={600}>
              Lista de Modelos
            </Typography>
            {isLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                <CircularProgress />
              </Box>
            ) : models.length === 0 ? (
              <Box sx={{ textAlign: 'center', p: 4 }}>
                <Typography variant="body2" color="text.secondary">
                  Nenhum modelo encontrado
                </Typography>
              </Box>
            ) : (
              <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell><strong>Nome</strong></TableCell>
                      <TableCell><strong>Tamanho</strong></TableCell>
                      <TableCell><strong>Criado em</strong></TableCell>
                      <TableCell><strong>Caminho</strong></TableCell>
                      <TableCell><strong>Ações</strong></TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {models
                      .sort((a: ModelInfo, b: ModelInfo) => 
                        (b.created_at || '').localeCompare(a.created_at || '')
                      )
                      .map((model: ModelInfo, index: number) => (
                        <TableRow key={index} hover>
                          <TableCell>
                            <Typography variant="body1" fontWeight={500}>
                              {model.name}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {formatSize(model.size_mb)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {formatDate(model.created_at)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography
                              variant="body2"
                              color="text.secondary"
                              sx={{
                                fontFamily: 'monospace',
                                fontSize: '0.75rem',
                                maxWidth: 300,
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                whiteSpace: 'nowrap',
                              }}
                            >
                              {model.path}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <IconButton
                              size="small"
                              color="primary"
                              title="Download"
                              onClick={async () => {
                                try {
                                  const result = await apiClient.getModelDownloadUrl(model.name);
                                  if (result.download_url) {
                                    window.open(result.download_url, '_blank');
                                  } else if (result.path) {
                                    alert(`Modelo disponível em: ${result.path}`);
                                  } else {
                                    alert('URL de download não disponível');
                                  }
                                } catch (err: any) {
                                  alert(`Erro ao obter URL de download: ${err.message}`);
                                }
                              }}
                            >
                              <DownloadIcon />
                            </IconButton>
                          </TableCell>
                        </TableRow>
                      ))}
                  </TableBody>
                </Table>
              </TableContainer>
            )}
          </CardContent>
        </Card>
      </Box>
    </Layout>
  );
}

