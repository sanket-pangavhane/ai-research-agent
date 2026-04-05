import { useCallback, useEffect, useRef, useState } from "react";

const WS_BASE = (import.meta.env.VITE_API_URL ?? "http://localhost:8000")
  .replace("http://", "ws://")
  .replace("https://", "wss://");

export interface WsEvent {
  event: "status" | "agent_progress" | "completed" | "failed";
  data: Record<string, unknown>;
}

export function useWebSocket(reportId: string | null) {
  const [events, setEvents] = useState<WsEvent[]>([]);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (!reportId) return;
    const token = localStorage.getItem("access_token");
    if (!token) return;

    const ws = new WebSocket(`${WS_BASE}/ws/${reportId}?token=${token}`);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onerror = () => setConnected(false);
    ws.onmessage = (e) => {
      try {
        const parsed: WsEvent = JSON.parse(e.data);
        setEvents((prev) => [...prev, parsed]);
      } catch {
        // ignore malformed messages
      }
    };
  }, [reportId]);

  useEffect(() => {
    connect();
    return () => {
      wsRef.current?.close();
    };
  }, [connect]);

  const reset = useCallback(() => setEvents([]), []);

  return { events, connected, reset };
}
