import React, { useEffect, useState } from "react";
import { DollarSign, Search, UserPlus } from "lucide-react";
import { api, UserInfo } from "../api/client";

interface Props {
  champId: string | null;
  teams: any[];
  selectedTeamId: string | null;
  user: UserInfo | null;
  onChangeTeam: (id: string) => void;
  onRefresh: () => Promise<void>;
}

export const ScoutingFinancePage: React.FC<Props> = ({
  champId,
  teams,
  selectedTeamId,
  user,
  onChangeTeam,
  onRefresh,
}) => {
  const [team, setTeam] = useState<any>(null);
  const [pool, setPool] = useState<any[]>([]);
  const [filterCat, setFilterCat] = useState("ALL");
  const [targetSeat, setTargetSeat] = useState(2);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function loadAll() {
    if (!champId || !selectedTeamId) return;
    setErr(null);
    const t = await api.getTeam(selectedTeamId);
    setTeam(t);
    if (!user) {
      setPool([]);
      return;
    }
    const scoutTeamParam = user.role === "ADMIN" ? selectedTeamId : undefined;
    const p = await api.listScouting(champId, scoutTeamParam);
    setPool(p);
  }

  useEffect(() => {
    if (!champId || !selectedTeamId) return;
    let cancelled = false;
    setMsg(null);
    setErr(null);
    (async () => {
      try {
        const t = await api.getTeam(selectedTeamId);
        if (cancelled) return;
        setTeam(t);
        if (!user) {
          setPool([]);
          return;
        }
        const scoutTeamParam = user.role === "ADMIN" ? selectedTeamId : undefined;
        const p = await api.listScouting(champId, scoutTeamParam);
        if (!cancelled) setPool(p);
      } catch (e: any) {
        if (!cancelled) setErr(e.message);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [champId, selectedTeamId, user]);

  async function handleScout(candId: string) {
    if (!selectedTeamId) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.scoutCandidate(selectedTeamId, candId);
      setMsg(res.message);
      await loadAll();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function handleHire(candId: string) {
    if (!selectedTeamId) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.hireCandidate(selectedTeamId, candId, targetSeat);
      setMsg(res.message);
      await loadAll();
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  const filtered = pool.filter((c) => filterCat === "ALL" || c.category === filterCat);

  return (
    <div>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Search size={20} color="#00d2be" />
          <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Equipo de Perfilado (Scouting), Mercado y Finanzas</h2>
        </div>
        <select value={selectedTeamId || ""} onChange={(e) => onChangeTeam(e.target.value)}>
          {teams.map((t) => (
            <option key={t.id} value={t.id}>{t.code} · {t.name}</option>
          ))}
        </select>
      </div>

      {msg && <div className="alert alert-ok">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      {/* Sponsors & Finances */}
      {team && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><DollarSign size={16} color="#22c55e" /> Finanzas y Patrocinadores ({team.name})</h3>
            <span className="mono badge badge-green">
              Tesorería:{" "}
              {team.private_redacted || team.budget_usd == null
                ? "Confidencial"
                : `$${(Number(team.budget_usd) / 1_000_000).toFixed(2)}M`}
            </span>
          </div>
          <div className="grid-3">
            {(team.sponsors || []).map((sp: any, idx: number) => (
              <div key={idx} className="kpi-box">
                <div className="kpi-label">Patrocinador Oficial</div>
                <div style={{ fontWeight: 700, marginTop: 4 }}>{sp.name}</div>
                <div className="mono" style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 4 }}>
                  Fijo por GP: ${(sp.per_gp_payout_usd / 1_000_000).toFixed(2)}M · Objetivo: <strong>{sp.objective_type}</strong> (+${(sp.objective_bonus_usd / 1_000_000).toFixed(2)}M)
                </div>
              </div>
            ))}
            <div className="kpi-box">
              <div className="kpi-label">Equipo de Perfilado</div>
              <div style={{ fontWeight: 700, marginTop: 4 }}>{team.scouting.scouts_count} Ojeadores Activos</div>
              <div className="mono" style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 4 }}>
                Alcance {team.scouting.reach} · Precisión {team.scouting.accuracy} · Negociación {team.scouting.negotiation}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Scouting Market */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Mercado de Pilotos y Personal Técnico</h3>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <select value={filterCat} onChange={(e) => setFilterCat(e.target.value)}>
              <option value="ALL">Todos los perfiles</option>
              <option value="DRIVER">Pilotos (F2 / F3 / Libres)</option>
              <option value="TECHNICAL_CHIEF">Jefes Técnicos</option>
              <option value="HEAD_OF_AERO">Jefes de Aerodinámica</option>
              <option value="SPORTING_DIRECTOR">Directores Deportivos</option>
              <option value="RACE_ENGINEER">Ingenieros de Carrera</option>
            </select>
            <select value={targetSeat} onChange={(e) => setTargetSeat(Number(e.target.value))}>
              <option value={1}>Fichar para Coche #1</option>
              <option value={2}>Fichar para Coche #2</option>
              <option value={0}>Fichar como Reserva</option>
            </select>
          </div>
        </div>

        {!user ? (
          <p style={{ color: "var(--text-muted)", margin: 0 }}>
            Inicia sesión como Team Principal o Administrador para consultar el mercado de perfilado, ojear candidatos y ejecutar fichajes.
          </p>
        ) : (
        <table className="f1-table">
          <thead>
            <tr>
              <th>Rol / Serie</th>
              <th>Nombre</th>
              <th>Edad</th>
              <th>Est. OVR</th>
              <th>Real / Pot.</th>
              <th>Demanda</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((c) => (
              <tr key={c.id}>
                <td>
                  <span className="badge badge-cyan">{c.category}</span>{" "}
                  <span style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>{c.series}</span>
                </td>
                <td><strong>{c.name}</strong> ({c.nationality})</td>
                <td className="mono">{c.age}</td>
                <td className="mono">~{c.estimated_overall}</td>
                <td className="mono">
                  {c.scouted ? (
                    <strong style={{ color: "var(--green)" }}>{c.true_overall} / {c.potential}</strong>
                  ) : (
                    <span style={{ color: "var(--text-muted)" }}>Oculto</span>
                  )}
                </td>
                <td className="mono">${(c.salary_demand_usd / 1_000_000).toFixed(2)}M</td>
                <td>
                  <div style={{ display: "flex", gap: 6 }}>
                    {!c.scouted && (
                      <button className="btn btn-sm" onClick={() => handleScout(c.id)}>
                        <Search size={13} /> Ojear ($0.15M)
                      </button>
                    )}
                    <button className="btn btn-sm btn-green" onClick={() => handleHire(c.id)}>
                      <UserPlus size={13} /> Fichar
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        )}
      </div>
    </div>
  );
};
