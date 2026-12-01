import React, { useEffect, useState } from "react";
import { Cpu, Flame, Wrench, Zap, AlertTriangle } from "lucide-react";
import { api } from "../api/client";

interface Props {
  teams: any[];
  selectedTeamId: string | null;
  costCapUsd: number;
  onChangeTeam: (id: string) => void;
  onRefresh: () => Promise<void>;
}

const CAR_PARTS = [
  { key: "front_wing", label: "Alerón Delantero", lead: "Jefe Aero" },
  { key: "rear_wing", label: "Alerón Trasero", lead: "Jefe Aero" },
  { key: "floor", label: "Fondo Plano", lead: "Jefe Aero" },
  { key: "sidepods", label: "Pontones", lead: "Jefe Aero" },
  { key: "chassis", label: "Chasis", lead: "Jefe Técnico" },
  { key: "suspension", label: "Suspensión", lead: "Jefe Técnico" },
];

const PU_PARTS = [
  { key: "ice", label: "Motor ICE" },
  { key: "turbo", label: "Turbo / MGU-H" },
  { key: "ers", label: "ERS / Batería" },
  { key: "gearbox", label: "Caja de Cambios" },
];

export const FactoryRDPage: React.FC<Props> = ({
  teams,
  selectedTeamId,
  costCapUsd,
  onChangeTeam,
  onRefresh,
}) => {
  const [team, setTeam] = useState<any>(null);
  const [targetCategory, setTargetCategory] = useState<"CAR" | "POWER_UNIT">("CAR");
  const [partName, setPartName] = useState("floor");
  const [kind, setKind] = useState<"DESIGN" | "MANUFACTURE" | "RESEARCH">("DESIGN");
  const [engineers, setEngineers] = useState(8);
  const [atrHours, setAtrHours] = useState(12);
  const [cfdRuns, setCfdRuns] = useState(4);
  const [intensive, setIntensive] = useState(false);
  const [installSeat, setInstallSeat] = useState(1);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function loadTeam(tid: string) {
    const data = await api.getTeam(tid);
    setTeam(data);
  }

  useEffect(() => {
    if (!selectedTeamId) return;
    let cancelled = false;
    setErr(null);
    api
      .getTeam(selectedTeamId)
      .then((data) => {
        if (!cancelled) setTeam(data);
      })
      .catch((e) => {
        if (!cancelled) setErr(e.message);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedTeamId]);

  useEffect(() => {
    if (!team) return;
    const worksOnly = new Set(["ice", "turbo", "ers", "gearbox"]);
    if (targetCategory === "POWER_UNIT" && !team.power_unit?.is_works_manufacturer && worksOnly.has(partName)) {
      setPartName("ers_mapping");
    }
  }, [team, targetCategory, partName]);

  async function submitProject(e: React.FormEvent) {
    e.preventDefault();
    if (!team) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.developPart(team.id, {
        target_category: targetCategory,
        part_name: partName,
        kind,
        engineers_assigned: engineers,
        atr_hours: atrHours,
        cfd_runs: cfdRuns,
        intensive,
      });
      setMsg(res.outcome.message);
      await loadTeam(team.id);
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function installPu(component: string) {
    if (!team) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.installPuUnit(team.id, installSeat, component);
      setMsg(res.message);
      await loadTeam(team.id);
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  if (!team) return <div className="card">Selecciona una escudería para gestionar su fábrica e I+D.</div>;

  const isRedacted = Boolean(team.private_redacted || team.budget_usd == null);
  const capPct = isRedacted
    ? 0
    : Math.min(100, Math.round((Number(team.cost_cap_spent_usd || 0) / Math.max(1, costCapUsd)) * 100));
  const pu = team.power_unit;
  const car = team.car;
  const eng = team.engineering;
  const seatWearMap = pu.car_wear?.[String(installSeat)] || pu.wear || {};
  const seatUnitsMap = pu.car_units_used?.[String(installSeat)] || pu.units_used || {};

  return (
    <div>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Cpu size={20} color="#00d2be" />
          <div>
            <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Fábrica & I+D — {team.name}</h2>
            <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
              Jefe Técnico: <strong>{team.technical_chief.name}</strong> · Jefe Aero: <strong>{team.head_of_aero.name}</strong>
            </div>
          </div>
        </div>
        <select value={team.id} onChange={(e) => onChangeTeam(e.target.value)}>
          {teams.map((t) => (
            <option key={t.id} value={t.id}>{t.code} · {t.name}</option>
          ))}
        </select>
      </div>

      {/* Top KPIs */}
      <div className="grid-4" style={{ marginBottom: 16 }}>
        <div className="kpi-box">
          <div className="kpi-label">Presupuesto Disponible</div>
          <div className="kpi-value mono" style={{ color: "var(--green)" }}>
            {isRedacted ? "Confidencial" : `$${(Number(team.budget_usd) / 1_000_000).toFixed(2)}M`}
          </div>
        </div>
        <div className="kpi-box">
          <div className="kpi-label">Cost Cap FIA ({isRedacted ? "—" : `${capPct}%`})</div>
          <div className="kpi-value mono">
            {isRedacted
              ? "Confidencial"
              : `$${(Number(team.cost_cap_spent_usd) / 1_000_000).toFixed(1)}M / $${(costCapUsd / 1_000_000).toFixed(0)}M`}
          </div>
          <div className="progress-bar" style={{ marginTop: 6 }}>
            <div className="progress-fill" style={{ width: `${capPct}%`, background: capPct > 85 ? "var(--f1-red)" : "var(--cyan)" }} />
          </div>
        </div>
        <div className="kpi-box">
          <div className="kpi-label">Túnel Viento (ATR) / CFD</div>
          <div className="kpi-value mono" style={{ color: "var(--cyan)" }}>
            {isRedacted || eng.atr_hours_remaining == null
              ? "Confidencial"
              : `${eng.atr_hours_remaining}h · ${eng.cfd_runs_remaining} CFD`}
          </div>
        </div>
        <div className="kpi-box">
          <div className="kpi-label">Equipo Ingeniería / Motorista</div>
          <div className="kpi-value" style={{ fontSize: "1rem" }}>
            {eng.engineers_count} ing. ·{" "}
            <span className={`badge ${pu.is_works_manufacturer ? "badge-cyan" : "badge-amber"}`}>
              {pu.supplier_name} {pu.is_works_manufacturer ? "WORKS" : "CLIENTE"}
            </span>
          </div>
        </div>
      </div>

      {msg && (
        <div className="alert alert-ok" role="status" aria-live="polite">
          {msg}
        </div>
      )}
      {err && (
        <div className="alert alert-error" role="alert" aria-live="assertive">
          {err}
        </div>
      )}

      {/* Pending R&D Pipeline (Lead-time delivery) */}
      {!isRedacted && (team.pending_upgrades || []).length > 0 && (
        <div className="card" style={{ borderLeft: "4px solid var(--amber)" }}>
          <div className="card-header">
            <h3 className="card-title">
              <Flame size={16} color="#f59e0b" /> Mejoras en Camino en Fábrica ({team.pending_upgrades.length})
            </h3>
            <span className="badge badge-amber">Instalación automática tras completar GPs</span>
          </div>
          <table className="f1-table">
            <thead>
              <tr>
                <th>Tipo</th>
                <th>Departamento</th>
                <th>Pieza</th>
                <th>Ganancia Proyectada</th>
                <th>Entrega Estimada</th>
              </tr>
            </thead>
            <tbody>
              {team.pending_upgrades.map((up: any) => (
                <tr key={up.id}>
                  <td><span className="badge badge-cyan">{up.kind}</span></td>
                  <td className="mono">{up.target_category}</td>
                  <td className="mono">
                    <strong>{up.part_name}</strong>{" "}
                    {up.kind === "DESIGN" && up.target_category === "CAR" && (
                      <span className="badge">Spec-{up.new_spec_version}</span>
                    )}
                  </td>
                  <td className="mono" style={{ color: "var(--green)" }}>
                    +{Number(up.rating_gain).toFixed(2)} pts
                  </td>
                  <td>
                    <span className="badge badge-amber">
                      Llega en {up.gps_remaining} {up.gps_remaining === 1 ? "GP" : "GPs"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="grid-2">
        {/* 6 Car Parts */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Wrench size={16} color="#00d2be" /> 6 Piezas del Monoplaza (Media {team.car_overall})</h3>
          </div>
          <div style={{ display: "grid", gap: 10 }}>
            {CAR_PARTS.map((p) => {
              const val = Number(car[p.key] || 75);
              const spec = car.spec_versions?.[p.key] || 1;
              const resBonus = Number(car.next_season_research?.[p.key] || 0);
              return (
                <div key={p.key} className="kpi-box">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
                    <span>
                      <strong>{p.label}</strong>{" "}
                      <span className="badge">Spec-{spec}</span>{" "}
                      <span style={{ fontSize: "0.72rem", color: "var(--text-muted)" }}>({p.lead})</span>
                    </span>
                    <span className="mono">
                      <strong>{val.toFixed(1)}</strong>
                      {resBonus > 0 && <span style={{ color: "var(--cyan)", marginLeft: 8 }}>+{resBonus.toFixed(1)} Inv.</span>}
                    </span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${val}%`, background: "linear-gradient(90deg, #0ea5e9, #00d2be)" }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* 4 Power Unit Parts + Pool Wear */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Zap size={16} color="#f59e0b" /> Unidad de Potencia ({pu.supplier_name})</h3>
            <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.78rem" }}>
              Instalar en:
              <select value={installSeat} onChange={(e) => setInstallSeat(Number(e.target.value))}>
                <option value={1}>Coche #1</option>
                <option value={2}>Coche #2</option>
              </select>
            </div>
          </div>

          <div style={{ display: "grid", gap: 10 }}>
            {PU_PARTS.map((p) => {
              const rating = Number(pu[p.key] || 75);
              const wear = Number(seatWearMap[p.key] ?? 0);
              const used = Number(seatUnitsMap[p.key] ?? 1);
              return (
                <div key={p.key} className="kpi-box">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
                    <div>
                      <strong>{p.label}</strong>{" "}
                      <span className="mono badge">Nivel {rating.toFixed(1)}</span>{" "}
                      <span className="mono badge">Unidad #{used}</span>
                    </div>
                    <button className="btn btn-sm" onClick={() => installPu(p.key)}>
                      Nueva Unidad
                    </button>
                  </div>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.74rem", color: "var(--text-muted)", marginBottom: 4 }}>
                    <span>Desgaste actual</span>
                    <span className="mono" style={{ color: wear > 65 ? "#f87171" : "var(--text-main)" }}>{wear.toFixed(1)}%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${wear}%`, background: wear > 65 ? "var(--f1-red)" : "var(--amber)" }} />
                  </div>
                </div>
              );
            })}

            <div className="kpi-box" style={{ display: "flex", justifyContent: "space-between", fontSize: "0.82rem" }}>
              <span>Refrigeración: <strong className="mono">{pu.cooling_package}</strong></span>
              <span>Mapas ERS: <strong className="mono">{pu.ers_mapping}</strong></span>
              <span>Fiabilidad: <strong className="mono">{pu.reliability}</strong></span>
            </div>

            {Object.keys(team.pending_grid_penalties || {}).length > 0 && (
              <div className="alert alert-error" style={{ margin: 0, display: "flex", alignItems: "center", gap: 8 }}>
                <AlertTriangle size={16} />
                Sanciones en parrilla pendientes para próximo GP:{" "}
                <strong className="mono">{JSON.stringify(team.pending_grid_penalties)}</strong>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* New R&D Project Form */}
      <form className="card" onSubmit={submitProject}>
        <div className="card-header">
          <h3 className="card-title"><Flame size={16} color="#e10600" /> Lanzar Proyecto de Ingeniería (Diseño / Fabricación / Investigación)</h3>
        </div>
        <div className="grid-4">
          <div className="form-field">
            <label>Departamento</label>
            <select
              value={targetCategory}
              onChange={(e) => {
                const cat = e.target.value as "CAR" | "POWER_UNIT";
                setTargetCategory(cat);
                setPartName(cat === "CAR" ? "floor" : pu.is_works_manufacturer ? "ice" : "ers_mapping");
              }}
            >
              <option value="CAR">Chasis y Aerodinámica (6 piezas)</option>
              <option value="POWER_UNIT">Unidad de Potencia</option>
            </select>
          </div>
          <div className="form-field">
            <label>Pieza / Paquete</label>
            <select value={partName} onChange={(e) => setPartName(e.target.value)}>
              {targetCategory === "CAR" ? (
                CAR_PARTS.map((p) => <option key={p.key} value={p.key}>{p.label}</option>)
              ) : (
                <>
                  {pu.is_works_manufacturer && PU_PARTS.map((p) => <option key={p.key} value={p.key}>{p.label} (Works)</option>)}
                  <option value="ers_mapping">Mapas ERS (Works/Cliente)</option>
                  <option value="cooling_package">Refrigeración UP (Works/Cliente)</option>
                  <option value="reliability">Paquete de Fiabilidad (Works/Cliente)</option>
                </>
              )}
            </select>
          </div>
          <div className="form-field">
            <label>Tipo de Proyecto</label>
            <select value={kind} onChange={(e) => setKind(e.target.value as any)}>
              <option value="DESIGN">Diseño (mejora temporada actual)</option>
              <option value="MANUFACTURE">Fabricación (control calidad/lote)</option>
              <option value="RESEARCH">Investigación (coche próximo año)</option>
            </select>
          </div>
          <div className="form-field">
            <label>Ingenieros (máx. {eng.engineers_count})</label>
            <input type="number" min={1} max={eng.engineers_count} value={engineers} onChange={(e) => setEngineers(Number(e.target.value))} />
          </div>
          <div className="form-field">
            <label>Horas Túnel Viento (ATR)</label>
            <input type="number" min={0} max={eng.atr_hours_remaining} value={atrHours} onChange={(e) => setAtrHours(Number(e.target.value))} />
          </div>
          <div className="form-field">
            <label>Simulaciones CFD</label>
            <input type="number" min={0} max={eng.cfd_runs_remaining} value={cfdRuns} onChange={(e) => setCfdRuns(Number(e.target.value))} />
          </div>
          <div className="form-field" style={{ justifyContent: "flex-end" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input type="checkbox" checked={intensive} onChange={(e) => setIntensive(e.target.checked)} />
              Desarrollo Intensivo (+35% coste, +25% ganancia)
            </label>
          </div>
          <div className="form-field" style={{ justifyContent: "flex-end" }}>
            <button type="submit" className="btn btn-primary">Ejecutar Proyecto I+D</button>
          </div>
        </div>
      </form>

      {/* Logs */}
      {(team.dev_logs || []).length > 0 && (
        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>Historial Reciente de Fábrica</h3>
          <table className="f1-table">
            <thead>
              <tr>
                <th>Tipo</th>
                <th>Pieza</th>
                <th>Coste</th>
                <th>ATR / CFD</th>
                <th>Resultado</th>
              </tr>
            </thead>
            <tbody>
              {team.dev_logs.map((lg: any) => (
                <tr key={lg.id}>
                  <td><span className="badge badge-cyan">{lg.kind}</span></td>
                  <td className="mono">{lg.part_name}</td>
                  <td className="mono">${(lg.cost_usd / 1_000_000).toFixed(2)}M</td>
                  <td className="mono">{lg.atr_spent}h / {lg.cfd_spent}</td>
                  <td>{lg.summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
