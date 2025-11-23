'use client';

import { useEffect, useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Chip,
} from '@mui/material';
import MonitorHeartIcon from '@mui/icons-material/MonitorHeart';
import DownloadIcon from '@mui/icons-material/Download';
import { Layout } from '@/components/Layout';
import { apiClient } from '@/lib/api';
import { usePipelineStore } from '@/store/pipelineStore';
import { DataExporter } from '@/lib/export';
import { Button } from '@mui/material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  AreaChart,
  Area,
} from 'recharts';

export default function TrainingMonitor() {
  const { pipelineState, setPipelineState, setLoading, setError, isLoading, error } = usePipelineStore();
  const [metrics, setMetrics] = useState<any[]>([]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const state = await apiClient.getPipelineState();
      setPipelineState(state);

      // Simular métricas de treinamento (em produção, viria do WebSocket)
      if (state.current_stage === 'training' || state.current_stage === 'evaluating') {
        const mockMetrics = Array.from({ length: 20 }, (_, i) => ({
          batch: i + 1,
          loss: Math.max(0.1, 2.5 - (i * 0.1) + Math.random() * 0.2),
          perplexity: Math.max(1, 10 - (i * 0.3) + Math.random() * 0.5),
        }));
        setMetrics(mockMetrics);
      } else {
        setMetrics([]);
      }
    } catch (err: any) {
      setError(err.message || 'Erro ao carregar dados');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, []);

  const isTraining = pipelineState?.current_stage === 'training' || 
                     pipelineState?.current_stage === 'evaluating';

  return (
    <Layout>
      <Box>
        <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <MonitorHeartIcon sx={{ fontSize: 40, color: 'primary.main' }} />
            <Box>
              <Typography variant="h4" fontWeight={700}>
                Training Monitor
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Monitoramento em tempo real do treinamento
              </Typography>
            </Box>
          </Box>
          {metrics.length > 0 && (
            <Button
              variant="outlined"
              startIcon={<DownloadIcon />}
              onClick={() => {
                DataExporter.exportToCSV(metrics, `training-metrics-${new Date().toISOString().split('T')[0]}.csv`);
              }}
            >
              Exportar CSV
            </Button>
          )}
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Status Card */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Status do Treinamento
                </Typography>
                <Box sx={{ mt: 2 }}>
                  <Chip
                    label={isTraining ? 'Em Treinamento' : 'Inativo'}
                    color={isTraining ? 'success' : 'default'}
                    size="large"
                  />
                </Box>
                {pipelineState?.active_cycle && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color="text.secondary">
                      Ciclo: {pipelineState.active_cycle.cycle_id}
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Estágio Atual
                </Typography>
                <Typography variant="h5" fontWeight={700} sx={{ mt: 1 }}>
                  {pipelineState?.current_stage || 'Idle'}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Batches Processados
                </Typography>
                <Typography variant="h5" fontWeight={700} sx={{ mt: 1 }}>
                  {metrics.length}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Metrics Charts */}
        {isLoading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
            <CircularProgress />
          </Box>
        ) : metrics.length === 0 ? (
          <Card>
            <CardContent>
              <Box sx={{ textAlign: 'center', p: 4 }}>
                <Typography variant="body1" color="text.secondary">
                  Nenhum treinamento em andamento
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                  As métricas aparecerão aqui quando o treinamento iniciar
                </Typography>
              </Box>
            </CardContent>
          </Card>
        ) : (
          <Grid container spacing={3}>
            {/* Loss Chart */}
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom fontWeight={600}>
                    Loss por Batch
                  </Typography>
                  <Box sx={{ mt: 2, height: 350 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={metrics}>
                        <defs>
                          <linearGradient id="colorLoss" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#00ff9d" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#00ff9d" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="batch" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Area
                          type="monotone"
                          dataKey="loss"
                          stroke="#00ff9d"
                          fillOpacity={1}
                          fill="url(#colorLoss)"
                          name="Loss"
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            {/* Perplexity Chart */}
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom fontWeight={600}>
                    Perplexity por Batch
                  </Typography>
                  <Box sx={{ mt: 2, height: 350 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={metrics}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="batch" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="perplexity"
                          stroke="#bd00ff"
                          strokeWidth={2}
                          name="Perplexity"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        )}
      </Box>
    </Layout>
  );
}

