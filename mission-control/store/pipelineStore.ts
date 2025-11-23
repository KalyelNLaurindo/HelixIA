import { create } from 'zustand';
import { SystemStatus, PipelineState } from '@/lib/api';

interface PipelineStore {
  status: SystemStatus | null;
  pipelineState: PipelineState | null;
  isLoading: boolean;
  error: string | null;
  setStatus: (status: SystemStatus) => void;
  setPipelineState: (state: PipelineState) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
}

export const usePipelineStore = create<PipelineStore>((set) => ({
  status: null,
  pipelineState: null,
  isLoading: false,
  error: null,
  setStatus: (status) => set({ status }),
  setPipelineState: (state) => set({ pipelineState: state }),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
}));

