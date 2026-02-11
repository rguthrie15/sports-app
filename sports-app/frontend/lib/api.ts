const API_BASE = process.env.NEXT_PUBLIC_API_BASE!;

export async function getLeagues() {
  const r = await fetch(`${API_BASE}/v1/leagues`, { cache: "no-store" });
  return r.json();
}

export async function getTeams(league: string) {
  const r = await fetch(`${API_BASE}/v1/teams?league=${league}`, { cache: "no-store" });
  return r.json();
}

export async function getGames(league: string, day: string) {
  const r = await fetch(`${API_BASE}/v1/games?league=${league}&day=${day}`, { cache: "no-store" });
  return r.json();
}

export async function getGame(gameId: string) {
  const r = await fetch(`${API_BASE}/v1/games/${gameId}`, { cache: "no-store" });
  return r.json();
}

export async function getPrediction(gameId: string) {
  const r = await fetch(`${API_BASE}/v1/games/${gameId}/prediction`, { cache: "no-store" });
  return r.json();
}

export async function getOdds(gameId: string) {
  const r = await fetch(`${API_BASE}/v1/games/${gameId}/odds/latest`, { cache: "no-store" });
  return r.json();
}
