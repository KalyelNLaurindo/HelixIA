'use client';

import { useEffect, useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  Chip,
  CircularProgress,
  Alert,
} from '@mui/material';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import StopIcon from '@mui/icons-material/Stop';
import PauseIcon from '@mui/icons-material/Pause';
import RefreshIcon from '@mui/icons-material/Refresh';
import DownloadIcon from '@mui/icons-material/Download';
import { Layout } from '@/components/Layout';
import { apiClient } from '@/lib/api';
import { usePipelineStore } from '@/store/pipelineStore';
import { DataExporter } from '@/lib/export';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export default function Dashboard() {
  const { status, pipelineState, setStatus, setPipelineState, setLoading, setError, isLoading, error } = usePipelineStore();
  const [history, setHistory] = useState<any[]>([]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [statusData, stateData, historyData] = await Promise.all([
        apiClient.getStatus(),
        apiClient.getPipelineState(),
        apiClient.getPipelineHistory(),
      ]);
      setStatus(statusData);
      setPipelineState(stateData);
      setHistory(historyData.cycles.slice(0, 10));
    } catch (err: any) {
      setError(err.message || 'Erro ao carregar dados');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleStart = async () => {
    try {
      await apiClient.startPipeline();
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Erro ao iniciar pipeline');
    }
  };

  const handleStop = async () => {
    try {
      await apiClient.stopPipeline();
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Erro ao parar pipeline');
    }
  };

  const handlePause = async () => {
    try {
      if (status?.is_paused) {
        await apiClient.resumePipeline();
      } else {
        await apiClient.pausePipeline();
      }
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Erro ao pausar/resumir pipeline');
    }
  };

  const getStatusColor = (stage: string) => {
    switch (stage?.toLowerCase()) {
      case 'idle':
        return 'default';
      case 'hunting':
      case 'processing':
      case 'training':
      case 'evaluating':
        return 'info';
      case 'deciding':
        return 'warning';
      case 'completed':
        return 'success';
      default:
        return 'error';
    }
  };

  const chartData = history.map((cycle, index) => ({
    cycle: `Ciclo ${index + 1}`,
    stages: cycle.stages_executed || 0,
  }));

  return (
    <Layout>
      <Box>
        <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography variant="h4" fontWeight={700}>
            Dashboard
          </Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="outlined"
              startIcon={<DownloadIcon />}
              onClick={() => {
                DataExporter.exportToJSON({
                  timestamp: new Date().toISOString(),
                  status,
                  pipelineState,
                  metrics: history,
                });
              }}
            >
              Exportar
            </Button>
            <Button
              variant="outlined"
              startIcon={<RefreshIcon />}
              onClick={fetchData}
              disabled={isLoading}
            >
              Atualizar
            </Button>
          </Box>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        <Grid container spacing={3}>
          {/* Status Card */}
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Status da Pipeline
                </Typography>
                {isLoading ? (
                  <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                    <CircularProgress />
                  </Box>
                ) : (
                  <Box sx={{ mt: 2 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                      <Typography variant="body1" color="text.secondary">
                        Estágio Atual:
                      </Typography>
                      <Chip
                        label={status?.current_stage || 'N/A'}
                        color={getStatusColor(status?.current_stage || '')}
                        size="small"
                      />
                    </Box>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                      <Typography variant="body1" color="text.secondary">
                        Ciclos Completos:
                      </Typography>
                      <Typography variant="h6" fontWeight={600}>
                        {status?.total_cycles_completed || 0}
                      </Typography>
                    </Box>
                    {status?.active_cycle_id && (
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="body2" color="text.secondary">
                          Ciclo Ativo: {status.active_cycle_id}
                        </Typography>
                      </Box>
                    )}
                    <Box sx={{ display: 'flex', gap: 2, mt: 3 }}>
                      <Button
                        variant="contained"
                        color="primary"
                        startIcon={<PlayArrowIcon />}
                        onClick={handleStart}
                        disabled={status?.is_stopped === false}
                        size="small"
                      >
                        Iniciar
                      </Button>
                      <Button
                        variant="outlined"
                        color="warning"
                        startIcon={status?.is_paused ? <PlayArrowIcon /> : <PauseIcon />}
                        onClick={handlePause}
                        disabled={status?.is_stopped}
                        size="small"
                      >
                        {status?.is_paused ? 'Retomar' : 'Pausar'}
                      </Button>
                      <Button
                        variant="outlined"
                        color="error"
                        startIcon={<StopIcon />}
                        onClick={handleStop}
                        disabled={status?.is_stopped}
                        size="small"
                      >
                        Parar
                      </Button>
                    </Box>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>

          {/* Pipeline State Card */}
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Estado da Pipeline
                </Typography>
                {isLoading ? (
                  <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                    <CircularProgress />
                  </Box>
                ) : (
                  <Box sx={{ mt: 2 }}>
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        Estado Atual
                      </Typography>
                      <Chip
                        label={pipelineState?.current_stage || 'Idle'}
                        color={getStatusColor(pipelineState?.current_stage || '')}
                      />
                    </Box>
                    {pipelineState?.active_cycle && (
                      <Box>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          Ciclo Ativo
                        </Typography>
                        <Typography variant="body1" gutterBottom>
                          ID: {pipelineState.active_cycle.cycle_id}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Iniciado: {new Date(pipelineState.active_cycle.started_at).toLocaleString('pt-BR')}
                        </Typography>
                        {pipelineState.active_cycle.completed_at && (
                          <Typography variant="body2" color="text.secondary">
                            Concluído: {new Date(pipelineState.active_cycle.completed_at).toLocaleString('pt-BR')}
                          </Typography>
                        )}
                        <Box sx={{ mt: 2 }}>
                          <Chip
                            label={`Veredito: ${pipelineState.active_cycle.final_verdict || 'Pendente'}`}
                            color={pipelineState.active_cycle.final_verdict === 'approved' ? 'success' : 'default'}
                            size="small"
                          />
                        </Box>
                      </Box>
                    )}
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>

          {/* Performance Chart */}
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Performance Evolutiva
                </Typography>
                {chartData.length > 0 ? (
                  <Box sx={{ mt: 2, height: 300 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={chartData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="cycle" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="stages"
                          stroke="#00ff9d"
                          strokeWidth={2}
                          name="Estágios Executados"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </Box>
                ) : (
                  <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 300 }}>
                    <Typography variant="body2" color="text.secondary">
                      Nenhum dado disponível ainda
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Box>
    </Layout>
  );
}

