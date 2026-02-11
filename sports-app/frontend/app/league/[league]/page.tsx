"use client";

import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { getGames, getPrediction, getTeams } from "../../../lib/api";
import { connectWS, subscribe } from "../../../lib/ws";

export default function LeaguePage({ params }: { params: { league: string } }) {
  const search = useSearchParams();
  const day = search.get("day") || new Date().toISOString().slice(0,10);
  const league = params.league;

  const [games, setGames] = useState<any[]>([]);
  const [preds, setPreds] = useState<Record<string, any>>({});
  const [teamMap, setTeamMap] = useState<Record<string, { name: string; abbrev: string }>>({});

  const leagueKey = useMemo(() => `league:${league}:${day}`, [league, day]);

  useEffect(() => {
    getTeams(league).then((teams) => {
      const m: Record<string, { name: string; abbrev: string }> = {};
      for (const t of teams) m[t.id] = { name: t.name, abbrev: t.abbrev };
      setTeamMap(m);
    });
  }, [league]);

  useEffect(() => {
    getGames(league, day).then(setGames);
  }, [league, day]);

  useEffect(() => {
    (async () => {
      const next: Record<string, any> = {};
      for (const g of games) {
        try { next[g.id] = await getPrediction(g.id); } catch {}
      }
      setPreds(next);
    })();
  }, [games]);

  useEffect(() => {
    const ws = connectWS((msg) => {
      if (msg.type === "game.upsert" && msg.game?.league_id === league) {
        setGames(prev => {
          const idx = prev.findIndex(p => p.id === msg.game.id);
          if (idx >= 0) {
            const copy = [...prev];
            copy[idx] = { ...copy[idx], ...msg.game };
            return copy;
          }
          return [msg.game, ...prev];
        });
        if (msg.prediction) {
          setPreds(prev => ({ ...prev, [msg.game.id]: { ...prev[msg.game.id], ...msg.prediction } }));
        }
      }
    });
    ws.onopen = () => subscribe(ws, leagueKey);
    return () => ws.close();
  }, [leagueKey, league]);

  return (
    <div>
      <h3>{league} — {day}</h3>
      <a href="/">← back</a>

      <div style={{ marginTop: 16, display: "grid", gap: 10 }}>
        {games.map(g => {
          const p = preds[g.id];
          const away = teamMap[g.away_team_id];
          const home = teamMap[g.home_team_id];

          return (
            <a key={g.id} href={`/game/${g.id}`} style={{ border: "1px solid #ddd", padding: 10 }}>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <b>
                  {(away?.abbrev || "AWY")} @ {(home?.abbrev || "HOM")}{" "}
                  <span style={{ fontWeight: 400, opacity: 0.75 }}>
                    ({away?.name || g.away_team_id} @ {home?.name || g.home_team_id})
                  </span>
                </b>
                <span>{g.status} {g.period ? `P${g.period}` : ""} {g.clock}</span>
              </div>
              <div style={{ marginTop: 6 }}>
                Score: {g.away_score} - {g.home_score}
              </div>
              {p && (
                <div style={{ marginTop: 6, opacity: 0.9 }}>
                  Model: Home {Math.round((p.home_win_prob) * 100)}% | Spread {Number(p.model_spread_home).toFixed(1)} | Total {Number(p.model_total).toFixed(1)}
                </div>
              )}
            </a>
          );
        })}
      </div>
    </div>
  );
}
