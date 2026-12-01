import React, { useEffect, useRef, useState } from "react";
import { Flag, Play, Trophy, Tv, Wrench, ShieldCheck, FastForward } from "lucide-react";
import { api, CommentaryDensity, UserInfo } from "../api/client";

interface Props {
  overview: any;
  user: UserInfo | null;
  onSelectGp: (gpId: string, tab: "race-center" | "pit-wall") => void;
  onRefresh: () => Promise<void>;
}

export const ChampionshipDashboard: React.FC<Props> = ({
  overview,
  user,
  onSelectGp,
  onRefresh,
}) => {
  const [busyGp, setBusyGp] = useState<string | null>(null);
  const [commentaryDensity, setCommentaryDensity] = useState<CommentaryDensity>("BALANCED");
  const [execMode, setExecMode] = useState<"sync" | "async">("sync");
  const [activeJob, setActiveJob] = useState<{ jobId: string; gpId: string; status: string } | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const pollTimerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (pollTimerRef.current !== null) {
        window.clearTimeout(pollTimerRef.current);
      }
    };
  }, []);

  if (!overview) {
    return (
      <div className="card">
        <p style={{ color: "var(--text-muted)" }}>
          No hay ningún campeonato creado todavía. Ve a <strong>Admin · Campeonato</strong> para importar una temporada real (Jolpica-F1 o preset 2025/2005/1998) o crear tu mundial a medida.
        </p>
      </div>
    );
  }

  const { championship: ch, wdc, wcc, calendar } = overview;
  const pct = ch.total_rounds > 0 ? Math.round((ch.completed_rounds / ch.total_rounds) * 100) : 0;
  const leader = wdc[0];
  const leaderTeam = wcc[0];

  function scheduleJobPoll(jobId: string, gpId: string, modeLabel: string) {
    pollTimerRef.current = window.setTimeout(async () => {
      try {
        const st = await api.getSimulationJob(jobId);
        const statusStr = String(st.status || "queued");
        if (statusStr === "complete") {
          setActiveJob(null);
          setBusyGp(null);
          const seal = st.result?.security_seal ? ` Sello Antifraude: ${st.result.security_seal}` : "";
          setMsg(`¡Gran Premio completado por Worker ARQ (narrativa ${modeLabel})!${seal}`);
          await onRefresh();
          return;
        }
        if (statusStr === "failed" || statusStr === "not_found") {
          setActiveJob(null);
          setBusyGp(null);
          setErr(`La tarea ARQ ${jobId} finalizó con estado "${statusStr}".`);
          return;
        }
        setActiveJob({ jobId, gpId, status: statusStr });
        scheduleJobPoll(jobId, gpId, modeLabel);
      } catch (e: any) {
        setActiveJob(null);
        setBusyGp(null);
        setErr(e?.message || "No se pudo consultar el estado del job ARQ.");
      }
    }, 1200);
  }

  async function runAction(gpId: string, action: "practice" | "qualifying" | "race") {
    setBusyGp(gpId);
    setErr(null);
    setMsg(null);
    let keepBusy = false;
    try {
      if (action === "practice") {
        await api.simulatePractice(gpId);
        setMsg("Entrenamientos Libres (FP1–FP3) simulados. Los 2 Ingenieros de Carrera ya tienen feedback de setup.");
        await onRefresh();
      } else if (action === "qualifying") {
        await api.simulateQualifying(gpId);
        setMsg("Clasificación Q1 / Q2 / Q3 completada y parrilla oficial generada.");
        await onRefresh();
      } else if (execMode === "async") {
        const modeLabel = commentaryDensity === "EXHAUSTIVE" ? "Exhaustiva" : "Equilibrada";
        const enq = await api.simulateRaceAsync(gpId, commentaryDensity);
        const jobId = String(enq.job_id || "");
        setActiveJob({ jobId, gpId, status: String(enq.status || "queued") });
        setMsg(`Simulación encolada en Worker ARQ (Job ${jobId}, narrativa ${modeLabel}). Esperando resultado...`);
        keepBusy = true;
        scheduleJobPoll(jobId, gpId, modeLabel);
      } else {
        const res = await api.simulateRace(gpId, commentaryDensity);
        const modeLabel = commentaryDensity === "EXHAUSTIVE" ? "Exhaustiva" : "Equilibrada";
        setMsg(`¡Gran Premio finalizado (narrativa ${modeLabel})! Sello Antifraude: ${res.security_seal}`);
        await onRefresh();
      }
    } catch (e: any) {
      setErr(e.message || "Error simulando sesión");
    } finally {
      if (!keepBusy) setBusyGp(null);
    }
  }

  return (
    <div>
      <div className="hero-banner">
        <div>
          <div style={{ display: "flex", gap: 8, marginBottom: 6, flexWrap: "wrap" }}>
            <span className="badge badge-red">{ch.era}</span>
            <span className="badge badge-cyan">Temporada {ch.season_year}</span>
            <span className="badge">
              Progreso: {ch.completed_rounds}/{ch.total_rounds} GPs ({pct}%)
            </span>
          </div>
          <h2 style={{ margin: "0 0 6px", fontSize: "1.45rem" }}>{ch.name}</h2>
          <div className="progress-bar" style={{ width: 280 }}>
            <div
              className="progress-fill"
              style={{ width: `${pct}%`, background: "linear-gradient(90deg, var(--f1-red), var(--cyan))" }}
            />
          </div>
        </div>

        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          {leader && (
            <div className="kpi-box">
              <div className="kpi-label">Líder Mundial Pilotos (WDC)</div>
              <div className="kpi-value" style={{ fontSize: "1.05rem" }}>
                <span className="team-bar" style={{ background: leader.team_color }} />
                {leader.driver_name}{" "}
                <span className="mono" style={{ color: "var(--cyan)" }}>
                  {leader.points} pts
                </span>
              </div>
            </div>
          )}
          {leaderTeam && (
            <div className="kpi-box">
              <div className="kpi-label">Líder Constructores (WCC)</div>
              <div className="kpi-value" style={{ fontSize: "1.05rem" }}>
                <span className="team-bar" style={{ background: leaderTeam.primary_color }} />
                {leaderTeam.team_name}{" "}
                <span className="mono" style={{ color: "var(--amber)" }}>
                  {leaderTeam.points} pts
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {msg && (
        <div className="alert alert-ok" role="status" aria-live="polite">
          {msg}
          {activeJob && (
            <span className="badge badge-cyan" style={{ marginLeft: 8 }}>
              ARQ: {activeJob.status.toUpperCase()}
            </span>
          )}
        </div>
      )}
      {err && (
        <div className="alert alert-error" role="alert" aria-live="assertive">
          {err}
        </div>
      )}

      <div className="grid-2">
        {/* WDC */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Trophy size={17} color="#f59e0b" /> Mundial de Pilotos (WDC)
            </h3>
          </div>
          <table className="f1-table">
            <thead>
              <tr>
                <th>Pos</th>
                <th>Piloto</th>
                <th>Escudería</th>
                <th>Vic</th>
                <th>Pod</th>
                <th>Poles</th>
                <th>VR</th>
                <th>Pts</th>
              </tr>
            </thead>
            <tbody>
              {wdc.map((d: any) => (
                <tr key={d.driver_code}>
                  <td className="mono"><strong>{d.position}</strong></td>
                  <td>
                    <span className="team-bar" style={{ background: d.team_color }} />
                    <strong>{d.driver_code}</strong>{" "}
                    <span style={{ color: "var(--text-muted)" }}>{d.driver_name}</span>
                  </td>
                  <td className="mono">{d.team_code}</td>
                  <td className="mono">{d.wins}</td>
                  <td className="mono">{d.podiums}</td>
                  <td className="mono">{d.poles}</td>
                  <td className="mono" style={{ color: d.fastest_laps ? "var(--purple)" : "var(--text-muted)" }}>
                    {d.fastest_laps}
                  </td>
                  <td className="mono"><strong>{d.points}</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* WCC */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Flag size={17} color="#00d2be" /> Mundial de Constructores (WCC)
            </h3>
          </div>
          <table className="f1-table">
            <thead>
              <tr>
                <th>Pos</th>
                <th>Escudería</th>
                <th>Motor</th>
                <th>Coche</th>
                <th>UP</th>
                <th>Vic</th>
                <th>Pts</th>
              </tr>
            </thead>
            <tbody>
              {wcc.map((t: any) => (
                <tr key={t.team_code}>
                  <td className="mono"><strong>{t.position}</strong></td>
                  <td>
                    <span className="team-bar" style={{ background: t.primary_color }} />
                    <strong>{t.team_name}</strong>
                  </td>
                  <td>
                    <span className={`badge ${t.is_works ? "badge-cyan" : ""}`}>
                      {t.supplier} {t.is_works ? "(Works)" : "(Cliente)"}
                    </span>
                  </td>
                  <td className="mono">{t.car_overall}</td>
                  <td className="mono">{t.pu_power}</td>
                  <td className="mono">{t.wins}</td>
                  <td className="mono"><strong>{t.points}</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Calendar */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 10 }}>
          <h3 className="card-title">
            <FastForward size={17} color="#e10600" /> Calendario de Grandes Premios
          </h3>
          {user?.role === "ADMIN" && (
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
              <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.8rem", color: "var(--text-muted)" }}>
                <span>Narrativa:</span>
                <select
                  aria-label="Densidad narrativa del GP"
                  value={commentaryDensity}
                  onChange={(e) => setCommentaryDensity(e.target.value as CommentaryDensity)}
                >
                  <option value="BALANCED">Equilibrada (Directo ágil + Top 10)</option>
                  <option value="EXHAUSTIVE">Exhaustiva (Toda la parrilla y paradas)</option>
                </select>
              </label>
              <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.8rem", color: "var(--text-muted)" }}>
                <span>Ejecución:</span>
                <select
                  aria-label="Modo de ejecución del GP"
                  value={execMode}
                  onChange={(e) => setExecMode(e.target.value as "sync" | "async")}
                >
                  <option value="sync">Síncrono (Directo)</option>
                  <option value="async">2.º Plano (Worker ARQ)</option>
                </select>
              </label>
            </div>
          )}
        </div>
        <table className="f1-table">
          <thead>
            <tr>
              <th>Rd</th>
              <th>Gran Premio y Circuito</th>
              <th>Formato</th>
              <th>Estado</th>
              <th>Ganador / Clima</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {calendar.map((gp: any) => (
              <tr key={gp.id}>
                <td className="mono"><strong>R{gp.round_number}</strong></td>
                <td>
                  <strong>{gp.gp_name}</strong>
                  <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
                    {gp.circuit_name} · {gp.laps} vueltas
                  </div>
                </td>
                <td>
                  {gp.is_sprint ? (
                    <span className="badge badge-purple">SPRINT</span>
                  ) : (
                    <span className="badge">ESTÁNDAR</span>
                  )}
                </td>
                <td>
                  <span
                    className={`badge ${
                      gp.status === "FINISHED"
                        ? "badge-green"
                        : gp.status === "QUALY_DONE"
                        ? "badge-amber"
                        : gp.status === "PRACTICE_DONE"
                        ? "badge-cyan"
                        : ""
                    }`}
                  >
                    {gp.status}
                  </span>
                </td>
                <td>
                  {gp.winner ? (
                    <div>
                      <span className="team-bar" style={{ background: gp.winner.team_color }} />
                      <strong>{gp.winner.driver_name}</strong> ({gp.winner.team_code})
                      <div style={{ fontSize: "0.72rem", color: "var(--text-muted)" }}>
                        {gp.weather_summary} · <ShieldCheck size={12} style={{ verticalAlign: "middle" }} /> {gp.security_seal}
                      </div>
                    </div>
                  ) : (
                    <span style={{ color: "var(--text-muted)" }}>Pendiente</span>
                  )}
                </td>
                <td>
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    <button
                      className="btn btn-sm"
                      onClick={() => onSelectGp(gp.id, "pit-wall")}
                    >
                      <Wrench size={13} /> Muro
                    </button>
                    <button
                      className="btn btn-sm btn-cyan"
                      onClick={() => onSelectGp(gp.id, "race-center")}
                    >
                      <Tv size={13} /> Race Center
                    </button>
                    {user?.role === "ADMIN" && gp.status !== "FINISHED" && (
                      <>
                        {(gp.status === "SCHEDULED" || gp.status === "PRACTICE_DONE") && (
                          <button
                            className="btn btn-sm"
                            disabled={busyGp === gp.id}
                            onClick={() => runAction(gp.id, "practice")}
                          >
                            {gp.status === "PRACTICE_DONE" ? "Re-simular Libres" : "Libres"}
                          </button>
                        )}
                        {gp.status !== "QUALY_DONE" && (
                          <button
                            className="btn btn-sm"
                            disabled={busyGp === gp.id}
                            onClick={() => runAction(gp.id, "qualifying")}
                          >
                            Qualy
                          </button>
                        )}
                        <button
                          className="btn btn-sm btn-primary"
                          disabled={busyGp === gp.id}
                          onClick={() => runAction(gp.id, "race")}
                        >
                          <Play size={13} /> {busyGp === gp.id ? "Simulando..." : "Simular GP"}
                        </button>
                      </>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
