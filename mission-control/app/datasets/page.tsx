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
} from '@mui/material';
import StorageIcon from '@mui/icons-material/Storage';
import { Layout } from '@/components/Layout';
import { apiClient, DatasetInfo } from '@/lib/api';

export default function DatasetCenter() {
  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDatasets = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await apiClient.getDatasets();
      setDatasets(data);
    } catch (err: any) {
      setError(err.message || 'Erro ao carregar datasets');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDatasets();
    const interval = setInterval(fetchDatasets, 10000);
    return () => clearInterval(interval);
  }, []);

  const formatSize = (mb: number) => {
    if (mb < 1024) return `${mb.toFixed(2)} MB`;
    return `${(mb / 1024).toFixed(2)} GB`;
  };

  return (
    <Layout>
      <Box>
        <Box sx={{ mb: 4, display: 'flex', alignItems: 'center', gap: 2 }}>
          <StorageIcon sx={{ fontSize: 40, color: 'primary.main' }} />
          <Box>
            <Typography variant="h4" fontWeight={700}>
              Dataset Center
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Gerenciamento e visualização de datasets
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
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Total de Datasets
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {datasets.length}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Tamanho Total
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {formatSize(datasets.reduce((sum: number, d: DatasetInfo) => sum + d.size_mb, 0))}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Arquivos Totais
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {datasets.reduce((sum: number, d: DatasetInfo) => sum + d.file_count, 0)}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Dados Processados
                </Typography>
                <Typography variant="h4" fontWeight={700}>
                  {datasets.filter((d: DatasetInfo) => d.name === 'processed').length}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Datasets Table */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom fontWeight={600}>
              Lista de Datasets
            </Typography>
            {isLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                <CircularProgress />
              </Box>
            ) : datasets.length === 0 ? (
              <Box sx={{ textAlign: 'center', p: 4 }}>
                <Typography variant="body2" color="text.secondary">
                  Nenhum dataset encontrado
                </Typography>
              </Box>
            ) : (
              <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell><strong>Nome</strong></TableCell>
                      <TableCell><strong>Tipo</strong></TableCell>
                      <TableCell><strong>Tamanho</strong></TableCell>
                      <TableCell><strong>Arquivos</strong></TableCell>
                      <TableCell><strong>Caminho</strong></TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {datasets.map((dataset: DatasetInfo, index: number) => (
                      <TableRow key={index} hover>
                        <TableCell>
                          <Typography variant="body1" fontWeight={500}>
                            {dataset.name}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={dataset.name === 'raw' ? 'Bruto' : 'Processado'}
                            color={dataset.name === 'raw' ? 'default' : 'primary'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2">
                            {formatSize(dataset.size_mb)}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2">
                            {dataset.file_count}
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
                            {dataset.path}
                          </Typography>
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

