const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE!;

export function connectWS(onMessage: (data: any) => void) {
  const ws = new WebSocket(`${WS_BASE}/ws`);
  ws.onmessage = (evt) => {
    try { onMessage(JSON.parse(evt.data)); } catch {}
  };
  return ws;
}

export function subscribe(ws: WebSocket, key: string) {
  ws.send(JSON.stringify({ action: "subscribe", key }));
}
