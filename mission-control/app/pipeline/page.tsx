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
  LinearProgress,
} from '@mui/material';
import { Layout } from '@/components/Layout';
import { apiClient } from '@/lib/api';
import { usePipelineStore } from '@/store/pipelineStore';
import AccountTreeIcon from '@mui/icons-material/AccountTree';
import SearchIcon from '@mui/icons-material/Search';
import ScienceIcon from '@mui/icons-material/Science';
import BuildIcon from '@mui/icons-material/Build';
import TrainIcon from '@mui/icons-material/Train';
import GavelIcon from '@mui/icons-material/Gavel';
import LoopIcon from '@mui/icons-material/Loop';

const agents = [
  { name: 'Hunter', icon: SearchIcon, color: '#00b8ff', description: 'Coleta de dados' },
  { name: 'Alchemist', icon: ScienceIcon, color: '#bd00ff', description: 'Processamento' },
  { name: 'Smith', icon: BuildIcon, color: '#ffaa00', description: 'Configuração' },
  { name: 'Trainer', icon: TrainIcon, color: '#00ff9d', description: 'Treinamento' },
  { name: 'Critic', icon: GavelIcon, color: '#ff0055', description: 'Avaliação' },
  { name: 'Loopmaster', icon: LoopIcon, color: '#ffffff', description: 'Orquestração' },
];

export default function PipelineViewer() {
  const { pipelineState, setPipelineState, setLoading, setError, isLoading, error } = usePipelineStore();
  const [agentStatuses, setAgentStatuses] = useState<Record<string, any>>({});

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const state = await apiClient.getPipelineState();
      setPipelineState(state);

      // Fetch agent statuses
      const statuses: Record<string, any> = {};
      for (const agent of agents.map(a => a.name.toLowerCase())) {
        try {
          statuses[agent] = await apiClient.getAgentStatus(agent);
        } catch (err) {
          statuses[agent] = { status: 'unknown', agent };
        }
      }
      setAgentStatuses(statuses);
    } catch (err: any) {
      setError(err.message || 'Erro ao carregar dados');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  const getAgentStatus = (agentName: string) => {
    const agent = agentName.toLowerCase();
    return agentStatuses[agent]?.status || 'unknown';
  };

  const isActive = (agentName: string) => {
    const currentStage = pipelineState?.current_stage?.toLowerCase() || '';
    const agent = agentName.toLowerCase();
    
    const stageMap: Record<string, string[]> = {
      hunting: ['hunter'],
      processing: ['alchemist'],
      training: ['smith', 'trainer'],
      evaluating: ['critic'],
      deciding: ['loopmaster'],
    };

    for (const [stage, agents] of Object.entries(stageMap)) {
      if (currentStage === stage && agents.includes(agent)) {
        return true;
      }
    }
    return false;
  };

  return (
    <Layout>
      <Box>
        <Typography variant="h4" fontWeight={700} gutterBottom>
          Pipeline Viewer
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 4 }}>
          Visualização em tempo real do fluxo de processamento
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {isLoading && !pipelineState ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
            <CircularProgress />
          </Box>
        ) : (
          <Box>
            {/* Pipeline Flow */}
            <Card sx={{ mb: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Fluxo da Pipeline
                </Typography>
                <Box
                  sx={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: 2,
                    mt: 3,
                    justifyContent: 'center',
                    alignItems: 'center',
                  }}
                >
                  {agents.map((agent, index) => {
                    const Icon = agent.icon;
                    const status = getAgentStatus(agent.name);
                    const active = isActive(agent.name);
                    const isOperational = status === 'operational';

                    return (
                      <Box key={agent.name} sx={{ display: 'flex', alignItems: 'center' }}>
                        <Card
                          sx={{
                            minWidth: 200,
                            border: active ? `2px solid ${agent.color}` : '1px solid',
                            borderColor: active ? agent.color : 'divider',
                            backgroundColor: active
                              ? `${agent.color}15`
                              : 'background.paper',
                            transition: 'all 0.3s',
                          }}
                        >
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
                              <Icon sx={{ color: agent.color, fontSize: 32 }} />
                              <Box>
                                <Typography variant="h6" fontWeight={600}>
                                  {agent.name}
                                </Typography>
                                <Typography variant="caption" color="text.secondary">
                                  {agent.description}
                                </Typography>
                              </Box>
                            </Box>
                            <Box sx={{ mt: 2 }}>
                              <Chip
                                label={isOperational ? 'Operacional' : 'Inativo'}
                                color={isOperational ? 'success' : 'default'}
                                size="small"
                              />
                              {active && (
                                <Chip
                                  label="Ativo"
                                  color="info"
                                  size="small"
                                  sx={{ ml: 1 }}
                                />
                              )}
                            </Box>
                            {active && (
                              <Box sx={{ mt: 2 }}>
                                <LinearProgress
                                  sx={{
                                    height: 6,
                                    borderRadius: 3,
                                    backgroundColor: 'rgba(255, 255, 255, 0.1)',
                                    '& .MuiLinearProgress-bar': {
                                      backgroundColor: agent.color,
                                    },
                                  }}
                                />
                              </Box>
                            )}
                          </CardContent>
                        </Card>
                        {index < agents.length - 1 && (
                          <Typography
                            variant="h4"
                            sx={{
                              mx: 2,
                              color: 'text.secondary',
                              display: { xs: 'none', sm: 'block' },
                            }}
                          >
                            →
                          </Typography>
                        )}
                      </Box>
                    );
                  })}
                </Box>
              </CardContent>
            </Card>

            {/* Current Stage Info */}
            {pipelineState && (
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom fontWeight={600}>
                        Estágio Atual
                      </Typography>
                      <Box sx={{ mt: 2 }}>
                        <Chip
                          label={pipelineState.current_stage}
                          color="primary"
                          size="large"
                          sx={{ fontSize: '1rem', p: 2 }}
                        />
                        {pipelineState.active_cycle && (
                          <Box sx={{ mt: 3 }}>
                            <Typography variant="body2" color="text.secondary" gutterBottom>
                              Informações do Ciclo
                            </Typography>
                            <Typography variant="body1">
                              ID: {pipelineState.active_cycle.cycle_id}
                            </Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                              Estágios Executados: {pipelineState.active_cycle.stage_results?.length || 0}
                            </Typography>
                          </Box>
                        )}
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            )}
          </Box>
        )}
      </Box>
    </Layout>
  );
}

