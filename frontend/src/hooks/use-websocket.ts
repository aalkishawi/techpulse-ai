"use client";

import { useEffect, useRef, useCallback } from "react";
import { create } from "zustand";
import { useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/hooks/use-api";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export type WebSocketChannel =
  | "job_progress"
  | "alerts"
  | "research_updates"
  | "content_ready"
  | "system";

export interface WebSocketMessage<T = unknown> {
  channel: WebSocketChannel;
  event: string;
  data: T;
  timestamp: string;
}

export interface JobProgressPayload {
  job_id: string;
  status: string;
  progress: number;
  message?: string;
}

export interface AlertPayload {
  id: string;
  type: string;
  severity: string;
  title: string;
  message: string;
}

export interface ResearchUpdatePayload {
  status: string;
  sources_checked: number;
  new_signals: number;
  message?: string;
}

export interface ContentReadyPayload {
  content_id: string;
  content_type: string;
  title: string;
  intelligence_item_id: string;
}

type EventHandler<T = unknown> = (message: WebSocketMessage<T>) => void;

// ---------------------------------------------------------------------------
// WebSocket state store (zustand)
// ---------------------------------------------------------------------------

interface WebSocketState {
  status: "disconnected" | "connecting" | "connected" | "reconnecting";
  lastMessage: WebSocketMessage | null;
  error: string | null;

  setStatus: (status: WebSocketState["status"]) => void;
  setLastMessage: (msg: WebSocketMessage) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

export const useWebSocketStore = create<WebSocketState>((set) => ({
  status: "disconnected",
  lastMessage: null,
  error: null,

  setStatus: (status) => set({ status }),
  setLastMessage: (msg) => set({ lastMessage: msg }),
  setError: (error) => set({ error }),
  reset: () => set({ status: "disconnected", lastMessage: null, error: null }),
}));

// ---------------------------------------------------------------------------
// Hook
// ---------------------------------------------------------------------------

interface UseWebSocketOptions {
  /** Override the default ws URL. Defaults to env or ws://localhost:8000/ws */
  url?: string;
  /** Channels to subscribe to on connect. Defaults to all. */
  channels?: WebSocketChannel[];
  /** Called for every incoming message (after channel filtering). */
  onMessage?: EventHandler;
  /** Channel-specific handlers. */
  onJobProgress?: EventHandler<JobProgressPayload>;
  onAlert?: EventHandler<AlertPayload>;
  onResearchUpdate?: EventHandler<ResearchUpdatePayload>;
  onContentReady?: EventHandler<ContentReadyPayload>;
  /** Max reconnect attempts before giving up. Default 10. */
  maxReconnectAttempts?: number;
  /** Disable auto-connect (for lazy connect). */
  enabled?: boolean;
}

const DEFAULT_WS_URL =
  typeof window !== "undefined"
    ? `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.hostname}:${process.env.NEXT_PUBLIC_WS_PORT || "8000"}/ws`
    : "ws://localhost:8000/ws";

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const {
    url = DEFAULT_WS_URL,
    channels,
    onMessage,
    onJobProgress,
    onAlert,
    onResearchUpdate,
    onContentReady,
    maxReconnectAttempts = 10,
    enabled = true,
  } = options;

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttempts = useRef(0);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const heartbeatTimer = useRef<ReturnType<typeof setInterval> | null>(null);

  const store = useWebSocketStore;
  const queryClient = useQueryClient();

  // stable refs for callbacks
  const callbacksRef = useRef({
    onMessage,
    onJobProgress,
    onAlert,
    onResearchUpdate,
    onContentReady,
  });
  callbacksRef.current = {
    onMessage,
    onJobProgress,
    onAlert,
    onResearchUpdate,
    onContentReady,
  };

  const cleanup = useCallback(() => {
    if (reconnectTimer.current) {
      clearTimeout(reconnectTimer.current);
      reconnectTimer.current = null;
    }
    if (heartbeatTimer.current) {
      clearInterval(heartbeatTimer.current);
      heartbeatTimer.current = null;
    }
    if (wsRef.current) {
      wsRef.current.onopen = null;
      wsRef.current.onclose = null;
      wsRef.current.onerror = null;
      wsRef.current.onmessage = null;
      if (
        wsRef.current.readyState === WebSocket.OPEN ||
        wsRef.current.readyState === WebSocket.CONNECTING
      ) {
        wsRef.current.close(1000, "component unmount");
      }
      wsRef.current = null;
    }
  }, []);

  const scheduleReconnect = useCallback(() => {
    if (reconnectAttempts.current >= maxReconnectAttempts) {
      store.getState().setStatus("disconnected");
      store.getState().setError("Max reconnect attempts reached");
      return;
    }
    store.getState().setStatus("reconnecting");
    const delay = Math.min(1000 * 2 ** reconnectAttempts.current, 30_000);
    reconnectTimer.current = setTimeout(() => {
      reconnectAttempts.current += 1;
      connect(); // eslint-disable-line @typescript-eslint/no-use-before-define
    }, delay);
  }, [maxReconnectAttempts]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleMessage = useCallback(
    (raw: MessageEvent) => {
      try {
        const msg = JSON.parse(raw.data as string) as WebSocketMessage;

        // Channel filter
        if (channels && !channels.includes(msg.channel)) return;

        store.getState().setLastMessage(msg);
        callbacksRef.current.onMessage?.(msg);

        // Route to channel-specific handlers
        switch (msg.channel) {
          case "job_progress":
            callbacksRef.current.onJobProgress?.(
              msg as WebSocketMessage<JobProgressPayload>,
            );
            // Auto-invalidate job queries
            queryClient.invalidateQueries({ queryKey: ["ingest", "jobs"] });
            break;
          case "alerts":
            callbacksRef.current.onAlert?.(msg as WebSocketMessage<AlertPayload>);
            queryClient.invalidateQueries({ queryKey: queryKeys.unreadCount });
            break;
          case "research_updates":
            callbacksRef.current.onResearchUpdate?.(
              msg as WebSocketMessage<ResearchUpdatePayload>,
            );
            queryClient.invalidateQueries({ queryKey: queryKeys.researchStatus });
            break;
          case "content_ready":
            callbacksRef.current.onContentReady?.(
              msg as WebSocketMessage<ContentReadyPayload>,
            );
            queryClient.invalidateQueries({ queryKey: ["content", "list"] });
            break;
        }
      } catch {
        // ignore non-JSON frames (e.g. pong)
      }
    },
    [channels, queryClient],
  );

  const connect = useCallback(() => {
    cleanup();
    store.getState().setStatus("connecting");
    store.getState().setError(null);

    // Attach auth token as query param
    const token =
      typeof window !== "undefined" ? localStorage.getItem("techpulse_token") : null;
    const wsUrl = token ? `${url}?token=${encodeURIComponent(token)}` : url;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      store.getState().setStatus("connected");
      reconnectAttempts.current = 0;

      // Subscribe to requested channels
      if (channels) {
        ws.send(JSON.stringify({ action: "subscribe", channels }));
      }

      // Heartbeat ping every 30s
      heartbeatTimer.current = setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({ action: "ping" }));
        }
      }, 30_000);
    };

    ws.onmessage = handleMessage;

    ws.onerror = () => {
      store.getState().setError("WebSocket error");
    };

    ws.onclose = (ev) => {
      if (heartbeatTimer.current) {
        clearInterval(heartbeatTimer.current);
        heartbeatTimer.current = null;
      }
      // Only reconnect if close was not intentional (code 1000)
      if (ev.code !== 1000) {
        scheduleReconnect();
      } else {
        store.getState().setStatus("disconnected");
      }
    };
  }, [url, channels, handleMessage, cleanup, scheduleReconnect]);

  const disconnect = useCallback(() => {
    reconnectAttempts.current = maxReconnectAttempts; // prevent auto-reconnect
    cleanup();
    store.getState().setStatus("disconnected");
  }, [cleanup, maxReconnectAttempts]);

  const send = useCallback((data: Record<string, unknown>) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
    }
  }, []);

  // Auto-connect on mount
  useEffect(() => {
    if (enabled) {
      connect();
    }
    return () => {
      cleanup();
    };
  }, [enabled]); // eslint-disable-line react-hooks/exhaustive-deps

  return {
    status: useWebSocketStore((s) => s.status),
    lastMessage: useWebSocketStore((s) => s.lastMessage),
    error: useWebSocketStore((s) => s.error),
    connect,
    disconnect,
    send,
  };
}
