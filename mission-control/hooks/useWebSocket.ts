'use client';

import { useEffect, useState } from 'react';
import { websocketClient, WebSocketMessage } from '@/lib/websocket';
import { usePipelineStore } from '@/store/pipelineStore';
import { useNotificationStore } from '@/store/notificationStore';

export function useWebSocket() {
  const [isConnected, setIsConnected] = useState(false);
  const { setStatus, setPipelineState } = usePipelineStore();
  const { addNotification } = useNotificationStore();

  useEffect(() => {
    // Connect to WebSocket
    websocketClient.connect();

    // Handle status changes
    const handleStatusChange = (status: 'connected' | 'disconnected' | 'error') => {
      setIsConnected(status === 'connected');
    };

    // Handle incoming messages
    const handleMessage = (message: WebSocketMessage) => {
      if (message.type === 'metrics') {
        // Update pipeline state with real-time data
        setStatus({
          status: 'operational',
          current_stage: message.current_stage || 'idle',
          total_cycles_completed: message.total_cycles_completed || 0,
          is_paused: message.is_paused || false,
          is_stopped: message.is_stopped || false,
          active_cycle_id: null,
        });

        // Update pipeline state for dashboard
        setPipelineState({
          current_stage: message.current_stage || 'idle',
          active_cycle: null,
          total_cycles_completed: message.total_cycles_completed || 0,
          is_paused: message.is_paused || false,
          is_stopped: message.is_stopped || false,
        });
      } else if (message.type === 'notification' && message.event_type) {
        // Handle notifications
        addNotification({
          id: Date.now().toString(),
          type: message.event_type,
          message: message.message || 'Evento da pipeline',
          timestamp: message.timestamp || new Date().toISOString(),
          data: message.data,
        });
      }
    };

    // Subscribe to events
    websocketClient.onStatusChange(handleStatusChange);
    websocketClient.onMessage(handleMessage);

    // Cleanup on unmount
    return () => {
      websocketClient.disconnect();
    };
  }, [setStatus, setPipelineState, addNotification]);

  return { isConnected };
}

