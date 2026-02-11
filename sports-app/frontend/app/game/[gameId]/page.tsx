"use client";

import { useEffect, useMemo, useState } from "react";
import { getGame, getOdds, getPrediction, getTeams } from "../../../lib/api";
import { connectWS, subscribe } from "../../../lib/ws";

export default function GamePage({ params }: { params: { gameId: string } }) {
  const gameId = params.gameId;

  const [game, setGame] = useState<any | null>(null);
  const [odds, setOdds] = useState<any | null>(null);
  const [pred, setPred] = useState<any | null>(null);
  const [teamMap, setTeamMap] = useState<Record<string, { name: string; abbrev: string }>>({});

  const key = useMemo(() => `game:${gameId}`, [gameId]);

  useEffect(() => {
    getGame(gameId).then(setGame);
    getOdds(gameId).then(setOdds).catch(() => setOdds(null));
    getPrediction(gameId).then(setPred).catch(() => setPred(null));
  }, [gameId]);

  useEffect(() => {
    if (!game?.league_id) return;
    getTeams(game.league_id).then((teams) => {
      const m: Record<string, { name: string; abbrev: string }> = {};
      for (const t of teams) m[t.id] = { name: t.name, abbrev: t.abbrev };
      setTeamMap(m);
    });
  }, [game?.league_id]);

  useEffect(() => {
    const ws = connectWS((msg) => {
      if (msg.type === "game.delta") setGame((prev: any) => prev ? { ...prev, ...msg.delta } : prev);
      if (msg.type === "odds.update") setOdds(msg.odds);
    });
    ws.onopen = () => subscribe(ws, key);
    return () => ws.close();
  }, [key]);

  if (!game) return <div>Loading…</div>;

  const away = teamMap[game.away_team_id];
  const home = teamMap[game.home_team_id];

  return (
    <div>
      <a href="/">← home</a>
      <h3>
        Game: {(away?.abbrev || "AWY")} @ {(home?.abbrev || "HOM")}
        <span style={{ fontWeight: 400, opacity: 0.75 }}>
          {" "}({away?.name || game.away_team_id} @ {home?.name || game.home_team_id})
        </span>
      </h3>

      <div>Status: {game.status} {game.period ? `P${game.period}` : ""} {game.clock}</div>
      <div style={{ marginTop: 6, fontSize: 18 }}>
        Score: {game.away_score} - {game.home_score}
      </div>

      <hr />

      <h4>Model</h4>
      {pred ? (
        <div>
          <div>Home win: {Math.round(pred.home_win_prob * 100)}%</div>
          <div>Model spread (home): {pred.model_spread_home.toFixed(1)}</div>
          <div>Model total: {pred.model_total.toFixed(1)}</div>
          <div style={{ marginTop: 6, opacity: 0.8 }}>
            Why: {(pred.explanation?.factors || []).join(", ")}
          </div>
        </div>
      ) : <div>No model yet.</div>}

      <hr />

      <h4>Market (Optional)</h4>
      {odds ? (
        <div>
          <div>Book: {odds.sportsbook}</div>
          <div>Spread (home): {Number(odds.spread_home).toFixed(1)}</div>
          <div>Total: {Number(odds.total).toFixed(1)}</div>
        </div>
      ) : (
        <div>
          No odds yet. Add an ODDS_API_KEY in docker-compose.yml for spreads/totals.
        </div>
      )}
    </div>
  );
}
