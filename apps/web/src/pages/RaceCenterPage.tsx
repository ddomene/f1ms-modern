import React, { useEffect, useMemo, useRef, useState } from "react";
import { Download, Play, Pause, ShieldCheck, Tv, FileText, Wrench, Zap } from "lucide-react";
import { api, buildReplayWsUrl } from "../api/client";
import { CircuitMap2D } from "../components/CircuitMap2D";
import { PositionChartSVG } from "../components/PositionChartSVG";

type EventFilter = "ALL" | "BATTLES" | "PITS" | "INCIDENTS" | "TELEMETRY";

const EVENT_FILTER_DEFS: { id: EventFilter; label: string; types: Set<string> | null }[] = [
  { id: "ALL", label: "Todos", types: null },
  { id: "BATTLES", label: "Adelantamientos", types: new Set(["OVERTAKE", "DEFENSE"]) },
  { id: "PITS", label: "Boxes", types: new Set(["PIT"]) },
  {
    id: "INCIDENTS",
    label: "Incidentes / SC",
    types: new Set(["DNF", "SC", "VSC", "RED_FLAG", "RESTART", "WEATHER", "PENALTY"]),
  },
  { id: "TELEMETRY", label: "Telemetría / VR", types: new Set(["FASTEST_LAP", "MILESTONE", "AST_ORDER"]) },
];

interface Props {
  gpId: string | null;
  calendar: any[];
  onChangeGp: (gpId: string) => void;
}

const COMPOUND_BG: Record<string, string> = {
  Soft: "#ef4444",
  Medium: "#facc15",
  Hard: "#e2e8f0",
  Inter: "#22c55e",
  Wet: "#3b82f6",
};

function fmtTime(sec: number): string {
  if (!sec || sec <= 0) return "--:--.---";
  const m = Math.floor(sec / 60);
  const rem = sec - m * 60;
  return `${m}:${rem.toFixed(3).padStart(6, "0")}`;
}

export const RaceCenterPage: React.FC<Props> = ({ gpId, calendar, onChangeGp }) => {
  const [gp, setGp] = useState<any>(null);
  const [lapIdx, setLapIdx] = useState<number>(0);
  const [wsRunning, setWsRunning] = useState(false);
  const [speed, setSpeed] = useState("2");
  const [liveSnapshot, setLiveSnapshot] = useState<any>(null);
  const [liveEvents, setLiveEvents] = useState<any[]>([]);
  const [eventFilter, setEventFilter] = useState<EventFilter>("ALL");
  const [auditResult, setAuditResult] = useState<any>(null);
  const [txtVerifyInput, setTxtVerifyInput] = useState("");
  const [txtVerifyResult, setTxtVerifyResult] = useState<any>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!gpId) return;
    let cancelled = false;
    setLoadErr(null);
    setAuditResult(null);
    setTxtVerifyResult(null);
    setLiveSnapshot(null);
    setWsRunning(false);
    wsRef.current?.close();
    api
      .getGrandPrix(gpId)
      .then((data) => {
        if (cancelled) return;
        setGp(data);
        const snaps = data.lap_snapshots || [];
        setLapIdx(snaps.length > 0 ? snaps.length - 1 : 0);
      })
      .catch((ex: any) => {
        if (!cancelled) setLoadErr(ex?.message || "No se pudo cargar el Gran Premio.");
      });
    return () => {
      cancelled = true;
      wsRef.current?.close();
    };
  }, [gpId]);

  function startWsReplay() {
    if (!gpId) return;
    wsRef.current?.close();
    setLiveEvents([]);
    setWsRunning(true);
    const ws = new WebSocket(buildReplayWsUrl(gpId, speed));
    wsRef.current = ws;
    ws.onmessage = (evt) => {
      try {
        const msg = JSON.parse(evt.data);
        if (msg.type === "lap") {
          setLiveSnapshot(msg.snapshot);
          setLapIdx(Math.max(0, (msg.snapshot.lap || 1) - 1));
          if (msg.events?.length) {
            setLiveEvents((prev) => [...msg.events, ...prev].slice(0, 30));
          }
        } else if (msg.type === "complete" || msg.type === "error") {
          setWsRunning(false);
        }
      } catch {
        setWsRunning(false);
      }
    };
    ws.onclose = () => setWsRunning(false);
  }

  function stopWsReplay() {
    wsRef.current?.close();
    setWsRunning(false);
  }

  async function downloadTxt() {
    if (!gpId || !gp) return;
    const text = await api.exportGpTxt(gpId);
    const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `f1ms-r${gp.round_number}-${gp.circuit.slug}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }

  async function runAudit() {
    if (!gpId) return;
    const res = await api.verifyIntegrity(gpId);
    setAuditResult(res);
  }

  async function runVerifyTxt() {
    if (!gpId || !txtVerifyInput.trim()) return;
    const res = await api.verifyTxt(gpId, txtVerifyInput);
    setTxtVerifyResult(res);
  }

  const rawFeedEvents = useMemo(() => {
    if (liveEvents.length > 0) return liveEvents;
    return (gp?.events || []).slice().reverse();
  }, [liveEvents, gp]);

  const filteredEvents = useMemo(() => {
    const def = EVENT_FILTER_DEFS.find((f) => f.id === eventFilter);
    const list = !def || !def.types ? rawFeedEvents : rawFeedEvents.filter((ev: any) => def.types!.has(ev.event_type));
    return list.slice(0, eventFilter === "ALL" ? 20 : 40);
  }, [rawFeedEvents, eventFilter]);

  if (!gp) {
    return (
      <div className="card">
        {loadErr ? (
          <div className="alert alert-error">{loadErr}</div>
        ) : (
          <p style={{ color: "var(--text-muted)" }}>
            Selecciona un Gran Premio del calendario para abrir el Race Center.
          </p>
        )}
      </div>
    );
  }

  const snaps = gp.lap_snapshots || [];
  const activeSnap = liveSnapshot || snaps[lapIdx] || null;
  const totalLaps = snaps.length || gp.circuit.laps;

  return (
    <div>
      {/* GP Selector Header */}
      <div className="card" style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <Tv size={22} color="#e10600" />
          <div>
            <h2 style={{ margin: 0, fontSize: "1.2rem" }}>
              R{gp.round_number} · {gp.gp_name}
            </h2>
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
              {gp.circuit.name} ({gp.circuit.country}) · {gp.circuit.laps} vueltas · Clima: {gp.weather_summary || "Pendiente"}
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <select value={gp.id} onChange={(e) => onChangeGp(e.target.value)}>
            {calendar.map((c) => (
              <option key={c.id} value={c.id}>
                R{c.round_number} - {c.gp_name} ({c.status})
              </option>
            ))}
          </select>
          {gp.status === "FINISHED" && (
            <>
              <button className="btn btn-sm btn-cyan" onClick={runAudit}>
                <ShieldCheck size={14} /> Auditar Sello SHA-256
              </button>
              <button className="btn btn-sm" onClick={downloadTxt}>
                <Download size={14} /> Descargar .txt
              </button>
            </>
          )}
        </div>
      </div>

      {auditResult && (
        <div className={`alert ${auditResult.verified ? "alert-ok" : "alert-error"}`} role="status" aria-live="polite">
          <strong>
            {auditResult.verified ? "CERTIFICADO VERIFICADO — SIMULACIÓN ÚNICA" : "ALERTA DE INTEGRIDAD"}
          </strong>{" "}
          · Sello: <span className="mono">{auditResult.security_seal}</span> · Cadena previa:{" "}
          <span className="mono">{auditResult.prev_chain_hash}</span> · Re-simulaciones bloqueadas:{" "}
          <strong>{auditResult.blocked_resim_attempts}</strong>
        </div>
      )}

      {gp.status !== "FINISHED" ? (
        <div className="card">
          <h3 className="card-title">Estado actual: {gp.status}</h3>
          <p style={{ color: "var(--text-muted)" }}>
            La carrera aún no ha sido simulada. Puedes revisar abajo los resultados parciales de Entrenamientos Libres o Clasificación si ya fueron ejecutados.
          </p>
        </div>
      ) : (
        <>
          {/* Live 2D Map + Timing Tower */}
          <div className="grid-2" style={{ alignItems: "start" }}>
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Mapa 2D y Replay WebSocket en Directo</h3>
                <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                  <select value={speed} onChange={(e) => setSpeed(e.target.value)}>
                    <option value="1">1x</option>
                    <option value="2">2x</option>
                    <option value="5">5x</option>
                    <option value="instant">Instant</option>
                  </select>
                  {!wsRunning ? (
                    <button className="btn btn-sm btn-primary" onClick={startWsReplay}>
                      <Play size={13} /> Replay Vivo
                    </button>
                  ) : (
                    <button className="btn btn-sm" onClick={stopWsReplay}>
                      <Pause size={13} /> Pausar
                    </button>
                  )}
                </div>
              </div>

              <CircuitMap2D
                circuitName={gp.circuit.name}
                svgPoints={gp.circuit.svg_points}
                cars={activeSnap?.cars || []}
                flag={activeSnap?.flag || "GREEN"}
                weather={activeSnap?.weather || "DRY"}
                lap={activeSnap?.lap || totalLaps}
                totalLaps={totalLaps}
                sectorLandmarks={gp.circuit.sector_landmarks}
              />

              {snaps.length > 0 && (
                <div style={{ marginTop: 10 }}>
                  <label style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
                    Selector manual de vuelta: <strong className="mono">Vuelta {lapIdx + 1} / {snaps.length}</strong>
                  </label>
                  <input
                    type="range"
                    min={0}
                    max={snaps.length - 1}
                    value={lapIdx}
                    onChange={(e) => {
                      setLiveSnapshot(null);
                      setLapIdx(Number(e.target.value));
                    }}
                    style={{ width: "100%", marginTop: 4 }}
                  />
                </div>
              )}

              {/* Event Feed Category Filter Pills */}
              <div className="filter-pills" style={{ marginTop: 12 }} role="group" aria-label="Filtrar eventos de carrera">
                {EVENT_FILTER_DEFS.map((f) => {
                  const count = !f.types
                    ? rawFeedEvents.length
                    : rawFeedEvents.filter((ev: any) => f.types!.has(ev.event_type)).length;
                  return (
                    <button
                      key={f.id}
                      type="button"
                      className={`filter-pill ${eventFilter === f.id ? "active" : ""}`}
                      onClick={() => setEventFilter(f.id)}
                    >
                      <span>{f.label}</span>
                      <span className="mono" style={{ opacity: 0.8 }}>
                        {count}
                      </span>
                    </button>
                  );
                })}
              </div>

              {/* Live / Recent Race Events Ticker */}
              <div style={{ marginTop: 8, maxHeight: 210, overflowY: "auto", fontSize: "0.8rem" }}>
                {filteredEvents.length === 0 ? (
                  <div style={{ padding: "10px 8px", color: "var(--text-muted)" }}>
                    Sin eventos registrados en esta categoría.
                  </div>
                ) : (
                  filteredEvents.map((ev: any, i: number) => (
                    <div
                      key={`${ev.lap}-${ev.event_type}-${i}`}
                      style={{
                        padding: "5px 8px",
                        borderBottom: "1px solid var(--border)",
                        display: "flex",
                        gap: 8,
                        alignItems: "flex-start",
                      }}
                    >
                      <span className="mono badge">{`V${ev.lap}`}</span>
                      <span>{ev.message}</span>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* TV Timing Tower */}
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Timing Tower TV — Vuelta {activeSnap?.lap || totalLaps}</h3>
                {gp.fastest_lap_driver && (
                  <span className="badge badge-purple">
                    VR: {gp.fastest_lap_driver} ({fmtTime(Number(gp.fastest_lap_time_s || 0))})
                  </span>
                )}
              </div>
              <div style={{ overflowX: "auto" }}>
                <table className="f1-table">
                  <thead>
                    <tr>
                      <th>Pos</th>
                      <th>Piloto</th>
                      <th>Gap</th>
                      <th>Última</th>
                      <th>S1/S2/S3</th>
                      <th>Goma</th>
                      <th>Desg.</th>
                      <th>Pits</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(activeSnap?.cars || []).map((c: any) => (
                      <tr key={c.driver_code}>
                        <td className="mono"><strong>{c.position}</strong></td>
                        <td>
                          <span className="team-bar" style={{ background: c.team_color }} />
                          <strong>{c.driver_code}</strong>
                        </td>
                        <td className="mono">
                          {c.status === "DNF"
                            ? "OUT"
                            : c.position === 1
                            ? "LEADER"
                            : `+${c.gap_to_leader_s.toFixed(2)}s`}
                        </td>
                        <td className="mono">{fmtTime(c.last_lap_s)}</td>
                        <td className="mono" style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>
                          {c.sector1_s.toFixed(1)}/{c.sector2_s.toFixed(1)}/{c.sector3_s.toFixed(1)}
                        </td>
                        <td>
                          <span className={`tyre-pill tyre-${c.compound}`}>{c.compound[0]}</span>
                        </td>
                        <td className="mono">{c.tyre_wear}%</td>
                        <td className="mono">{c.pits}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Lap-by-Lap Position Evolution Chart */}
          <PositionChartSVG snapshots={snaps} classification={gp.race_classification || []} />

          {/* Stints Graphic & Official Classification */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">Clasificación Oficial y Telemetría de Stints</h3>
              {gp.driver_of_the_day && (
                <span className="badge badge-amber">Piloto del Día: {gp.driver_of_the_day}</span>
              )}
            </div>
            <div style={{ overflowX: "auto" }}>
              <table className="f1-table">
                <thead>
                  <tr>
                    <th>Pos</th>
                    <th>Grid</th>
                    <th>Piloto</th>
                    <th>Tiempo / Gap</th>
                    <th>VR</th>
                    <th>Pts</th>
                    <th>Rat</th>
                    <th style={{ minWidth: 220 }}>Stints y Compuestos</th>
                  </tr>
                </thead>
                <tbody>
                  {(gp.race_classification || []).map((r: any) => (
                    <tr key={r.driver_code}>
                      <td className="mono"><strong>P{r.position}</strong></td>
                      <td className="mono" style={{ color: r.positions_gained > 0 ? "var(--green)" : r.positions_gained < 0 ? "#f87171" : "var(--text-muted)" }}>
                        P{r.grid_position} ({r.positions_gained >= 0 ? `+${r.positions_gained}` : r.positions_gained})
                      </td>
                      <td>
                        <span className="team-bar" style={{ background: r.team_color }} />
                        <strong>{r.driver_name}</strong> ({r.team_code})
                      </td>
                      <td className="mono">
                        {r.status !== "FINISHED"
                          ? `DNF (${r.dnf_reason || "Out"})`
                          : r.position === 1
                          ? fmtTime(r.total_time_s)
                          : r.laps_down && r.laps_down > 0
                          ? r.laps_down === 1
                            ? "+1 Vuelta"
                            : `+${r.laps_down} Vueltas`
                          : `+${r.gap_to_leader_s.toFixed(3)}s`}
                      </td>
                      <td className="mono" style={{ color: r.fastest_lap ? "var(--purple)" : undefined }}>
                        {fmtTime(r.best_lap_s)}
                      </td>
                      <td className="mono"><strong>{r.points}</strong></td>
                      <td className="mono">{r.rating.toFixed(1)}</td>
                      <td>
                        <div className="stint-track">
                          {(r.stints || []).map((st: any, idx: number) => {
                            const span = Math.max(1, (st.end_lap || totalLaps) - (st.start_lap || 1) + 1);
                            const widthPct = Math.max(8, (span / totalLaps) * 100);
                            return (
                              <div
                                key={idx}
                                className="stint-seg"
                                style={{
                                  width: `${widthPct}%`,
                                  background: COMPOUND_BG[st.compound] || "#94a3b8",
                                }}
                                title={`${st.compound}: V${st.start_lap}-V${st.end_lap}`}
                              >
                                {st.compound[0]}
                              </div>
                            );
                          })}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Sprint Classification (shown on Sprint weekends) */}
          {gp.sprint && gp.sprint.length > 0 && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">
                  <Zap size={17} color="#a855f7" /> Clasificación Carrera Sprint
                </h3>
                <span className="badge badge-purple">FIN DE SEMANA SPRINT</span>
              </div>
              <div style={{ overflowX: "auto" }}>
                <table className="f1-table">
                  <thead>
                    <tr>
                      <th>Pos</th>
                      <th>Grid</th>
                      <th>Piloto</th>
                      <th>Tiempo / Gap</th>
                      <th>Pts Sprint</th>
                      <th>Estado</th>
                    </tr>
                  </thead>
                  <tbody>
                    {gp.sprint.map((sr: any) => (
                      <tr key={sr.driver_code}>
                        <td className="mono"><strong>P{sr.position}</strong></td>
                        <td className="mono">P{sr.grid_position}</td>
                        <td>
                          <span className="team-bar" style={{ background: sr.team_color }} />
                          <strong>{sr.driver_name}</strong> ({sr.team_code})
                        </td>
                        <td className="mono">
                          {sr.status !== "FINISHED"
                            ? `DNF (${sr.dnf_reason || "Out"})`
                            : sr.position === 1
                            ? fmtTime(sr.total_time_s)
                            : `+${Number(sr.gap_to_leader_s || 0).toFixed(3)}s`}
                        </td>
                        <td className="mono"><strong>{sr.points}</strong></td>
                        <td>
                          <span className={`badge ${sr.status === "FINISHED" ? "badge-green" : "badge-red"}`}>
                            {sr.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Pit Stops Telemetry Table */}
          {gp.pit_stops && gp.pit_stops.length > 0 && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">
                  <Wrench size={17} color="#f59e0b" /> Telemetría Detallada de Paradas en Boxes ({gp.pit_stops.length})
                </h3>
              </div>
              <div style={{ overflowX: "auto" }}>
                <table className="f1-table">
                  <thead>
                    <tr>
                      <th>Vuelta</th>
                      <th>Piloto</th>
                      <th>Escudería</th>
                      <th>Cambio de Goma</th>
                      <th>Estacionaria</th>
                      <th>Pérdida Pit Lane</th>
                      <th>Repostaje</th>
                      <th>Incidencia</th>
                    </tr>
                  </thead>
                  <tbody>
                    {gp.pit_stops.map((ps: any, idx: number) => (
                      <tr key={`${ps.lap}-${ps.driver_code}-${idx}`}>
                        <td className="mono"><strong>V{ps.lap}</strong></td>
                        <td className="mono"><strong>{ps.driver_code}</strong></td>
                        <td className="mono">{ps.team_code}</td>
                        <td>
                          <span className={`tyre-pill tyre-${ps.from_compound}`}>{ps.from_compound[0]}</span>
                          <span style={{ margin: "0 6px", color: "var(--text-muted)" }}>→</span>
                          <span className={`tyre-pill tyre-${ps.to_compound}`}>{ps.to_compound[0]}</span>
                        </td>
                        <td className="mono" style={{ color: ps.error_occurred ? "#f87171" : "var(--cyan)" }}>
                          {Number(ps.stationary_time_s).toFixed(2)}s
                        </td>
                        <td className="mono">{Number(ps.total_loss_s).toFixed(2)}s</td>
                        <td className="mono">
                          {ps.fuel_added_kg > 0 ? `+${Number(ps.fuel_added_kg).toFixed(1)} kg` : "—"}
                        </td>
                        <td style={{ fontSize: "0.78rem" }}>
                          {ps.error_occurred ? (
                            <span className="badge badge-red">{ps.error_reason || "Error en boxes"}</span>
                          ) : (
                            <span className="badge badge-green">Limpia</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Editorial Chronicle */}
          {gp.chronicle && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">
                  <FileText size={17} color="#00d2be" /> Crónica Editorial del Gran Premio
                </h3>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {(gp.chronicle.tags || []).map((t: string) => (
                    <span key={t} className="badge badge-cyan">{t}</span>
                  ))}
                </div>
              </div>
              <h4 style={{ margin: "0 0 12px", color: "#ffffff", fontSize: "1.08rem" }}>
                {gp.chronicle.headline}
              </h4>
              <div className="grid-2">
                {(gp.chronicle.sections || []).map((sec: any) => (
                  <div key={sec.title} className="kpi-box">
                    <div className="kpi-label" style={{ color: "var(--cyan)", marginBottom: 6 }}>
                      {sec.title}
                    </div>
                    <p style={{ margin: 0, fontSize: "0.86rem", lineHeight: 1.5 }}>{sec.body}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Verify pasted .txt report */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">
                <ShieldCheck size={17} color="#22c55e" /> Verificador de Reporte .txt (Antifraude)
              </h3>
            </div>
            <div style={{ display: "flex", gap: 10, alignItems: "flex-start", flexWrap: "wrap" }}>
              <textarea
                rows={3}
                style={{ flex: 1, minWidth: 280 }}
                placeholder="Pega aquí un reporte .txt exportado de este GP para verificar que no fue alterado..."
                value={txtVerifyInput}
                onChange={(e) => setTxtVerifyInput(e.target.value)}
              />
              <button className="btn btn-green" onClick={runVerifyTxt}>
                Verificar .txt
              </button>
            </div>
            {txtVerifyResult && (
              <div className={`alert ${txtVerifyResult.authentic ? "alert-ok" : "alert-error"}`} style={{ marginTop: 10 }}>
                {txtVerifyResult.message}
              </div>
            )}
          </div>
        </>
      )}

      {/* Qualifying Table (shown once QUALY_DONE or FINISHED) */}
      {gp.qualifying && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Clasificación (Q1 / Q2 / Q3) — Clima: {gp.qualifying.weather}</h3>
          </div>
          {(gp.qualifying.commentary || []).length > 0 && (
            <div style={{ display: "grid", gap: 6, marginBottom: 14 }}>
              {gp.qualifying.commentary.map((line: string, idx: number) => (
                <div
                  key={idx}
                  style={{
                    fontSize: "0.82rem",
                    padding: "6px 10px",
                    background: "var(--bg-elevated)",
                    borderLeft: line.includes("PÚRPURA")
                      ? "3px solid var(--purple)"
                      : line.includes("POLE")
                      ? "3px solid var(--f1-red)"
                      : "3px solid var(--cyan)",
                    borderRadius: 6,
                  }}
                >
                  {line}
                </div>
              ))}
            </div>
          )}
          <table className="f1-table">
            <thead>
              <tr>
                <th>Qual</th>
                <th>Parrilla</th>
                <th>Piloto</th>
                <th>Q1</th>
                <th>Q2</th>
                <th>Q3</th>
                <th>Sanción</th>
              </tr>
            </thead>
            <tbody>
              {(gp.qualifying.entries || []).map((e: any) => (
                <tr key={e.driver_code}>
                  <td className="mono">Q{e.position}</td>
                  <td className="mono"><strong>P{e.grid_position}</strong></td>
                  <td>
                    <span className="team-bar" style={{ background: e.team_color }} />
                    <strong>{e.driver_code}</strong> {e.driver_name}
                  </td>
                  <td className="mono">{fmtTime(e.q1_time_s)}</td>
                  <td className="mono">{e.q2_time_s ? fmtTime(e.q2_time_s) : "—"}</td>
                  <td className="mono">{e.q3_time_s ? fmtTime(e.q3_time_s) : "—"}</td>
                  <td className="mono" style={{ color: e.grid_penalty ? "#f87171" : "var(--text-muted)" }}>
                    {e.grid_penalty ? `+${e.grid_penalty} plazas` : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
