"use client";

import { useEffect, useState } from "react";
import { getLeagues } from "../lib/api";

export default function Home() {
  const [leagues, setLeagues] = useState<any[]>([]);
  const [day, setDay] = useState<string>(() => new Date().toISOString().slice(0,10));

  useEffect(() => { getLeagues().then(setLeagues); }, []);

  return (
    <div>
      <div style={{ marginBottom: 12 }}>
        <label>Date: </label>
        <input value={day} onChange={(e) => setDay(e.target.value)} type="date" />
      </div>

      <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
        {leagues.map(l => (
          <a key={l.id} href={`/league/${l.id}?day=${day}`} style={{ padding: 10, border: "1px solid #ddd" }}>
            {l.name}
          </a>
        ))}
      </div>
    </div>
  );
}
