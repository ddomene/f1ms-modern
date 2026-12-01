import React, { useEffect, useState } from "react";
import { Download, Users, Timer, Shield } from "lucide-react";
import { api } from "../api/client";

interface Props {
  teams: any[];
  selectedTeamId: string | null;
  onChangeTeam: (id: string) => void;
}

export const TeamStaffPitPage: React.FC<Props> = ({ teams, selectedTeamId, onChangeTeam }) => {
  const [team, setTeam] = useState<any>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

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

  async function runPitTraining(focus: string) {
    if (!team) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.trainPitCrew(team.id, focus);
      setMsg(
        `${res.report.summary} (Parada: ${res.report.old_stop_time_s}s → ${res.report.new_stop_time_s}s | Fatiga: ${res.report.new_fatigue}%)`
      );
      setTeam(res.team);
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function downloadTxt() {
    if (!team) return;
    setErr(null);
    try {
      const text = await api.exportTeamTxt(team.id);
      const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${team.code.toLowerCase()}.txt`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  if (!team) return <div className="card">Selecciona una escudería.</div>;

  const tc = team.technical_chief;
  const ha = team.head_of_aero;
  const sd = team.sporting_director;
  const pc = team.pit_crew;

  return (
    <div>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className="team-bar" style={{ background: team.primary_color, height: 26, width: 6 }} />
          <div>
            <h2 style={{ margin: 0, fontSize: "1.2rem" }}>{team.name} ({team.code})</h2>
            <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
              Plantilla de Pilotos, Cuerpo Técnico (7 Roles) y Entrenamiento del Equipo de Boxes
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <select value={team.id} onChange={(e) => onChangeTeam(e.target.value)}>
            {teams.map((t) => (
              <option key={t.id} value={t.id}>{t.code} · {t.name}</option>
            ))}
          </select>
          <button className="btn btn-sm btn-cyan" onClick={downloadTxt}>
            <Download size={14} /> Exportar .txt
          </button>
        </div>
      </div>

      {msg && <div className="alert alert-ok">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      {/* Drivers Table */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title"><Users size={16} color="#00d2be" /> Pilotos (2 Titulares + Reserva)</h3>
        </div>
        <div style={{ overflowX: "auto" }}>
          <table className="f1-table">
            <thead>
              <tr>
                <th>Asiento</th>
                <th>Piloto</th>
                <th>Edad</th>
                <th>Qua</th>
                <th>Pac</th>
                <th>Ovt</th>
                <th>Def</th>
                <th>Tyr</th>
                <th>Wet</th>
                <th>Str</th>
                <th>Con</th>
                <th>Fbk</th>
                <th>Contrato</th>
              </tr>
            </thead>
            <tbody>
              {(team.drivers || []).map((d: any) => (
                <tr key={d.id}>
                  <td>
                    <span className={`badge ${d.seat ? "badge-red" : ""}`}>
                      {d.seat ? `Coche #${d.seat}` : "Reserva"}
                    </span>
                  </td>
                  <td>
                    <strong>#{d.number} {d.name}</strong> ({d.code} · {d.nationality})
                  </td>
                  <td className="mono">{d.age}</td>
                  <td className="mono">{d.qua}</td>
                  <td className="mono">{d.pac}</td>
                  <td className="mono">{d.ovt}</td>
                  <td className="mono">{d.def_rating}</td>
                  <td className="mono">{d.tyr}</td>
                  <td className="mono">{d.wet}</td>
                  <td className="mono">{d.str_start}</td>
                  <td className="mono">{d.con}</td>
                  <td className="mono">{d.fbk}</td>
                  <td className="mono">
                    {d.contract_years}a (
                    {d.salary_usd == null ? "Confidencial" : `$${(d.salary_usd / 1_000_000).toFixed(1)}M`})
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 7-Role Technical Staff */}
      <div className="grid-3">
        <div className="card">
          <span className="badge badge-cyan">Jefe Técnico</span>
          <h3 style={{ margin: "8px 0 4px" }}>{tc.name}</h3>
          <p style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 0 }}>
            Responsable de todo el desarrollo técnico y diseño mecánico de las piezas.
          </p>
          <div className="mono" style={{ fontSize: "0.8rem", display: "grid", gap: 4 }}>
            <div>Chasis: <strong>{tc.chassis_skill}</strong> · Suspensión: <strong>{tc.suspension_skill}</strong></div>
            <div>Integración: <strong>{tc.integration_skill}</strong> · Fiabilidad: <strong>{tc.reliability_skill}</strong></div>
            <div>Liderazgo: <strong>{tc.leadership}</strong></div>
          </div>
        </div>

        <div className="card">
          <span className="badge badge-purple">Jefe de Aerodinámica</span>
          <h3 style={{ margin: "8px 0 4px" }}>{ha.name}</h3>
          <p style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 0 }}>
            Diseño aerodinámico y control de calidad de alerones, fondo plano y pontones.
          </p>
          <div className="mono" style={{ fontSize: "0.8rem", display: "grid", gap: 4 }}>
            <div>Alta Vel.: <strong>{ha.high_speed_aero}</strong> · Baja Vel.: <strong>{ha.low_speed_aero}</strong></div>
            <div>Eficiencia DRS: <strong>{ha.drs_efficiency}</strong> · Aire Sucio: <strong>{ha.dirty_air_control}</strong></div>
            <div>Control Calidad: <strong>{ha.quality_control}</strong></div>
          </div>
        </div>

        <div className="card">
          <span className="badge badge-amber">Director Deportivo</span>
          <h3 style={{ margin: "8px 0 4px" }}>{sd.name}</h3>
          <p style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 0 }}>
            Operaciones desde pista y dirección/entrenamiento del equipo de boxes.
          </p>
          <div className="mono" style={{ fontSize: "0.8rem", display: "grid", gap: 4 }}>
            <div>Ops Boxes: <strong>{sd.pit_ops}</strong> · Estrategia: <strong>{sd.strategy_rules}</strong></div>
            <div>Entrenamiento: <strong>{sd.training_skill}</strong> · Gestión Fatiga: <strong>{sd.fatigue_management}</strong></div>
          </div>
        </div>
      </div>

      {/* 2 Race Engineers */}
      <div className="grid-2">
        {(team.race_engineers || []).map((re: any) => (
          <div key={re.assigned_seat} className="card">
            <div className="card-header">
              <h3 className="card-title">
                <Shield size={16} color="#00d2be" /> Ingeniero de Carrera · Coche #{re.assigned_seat}: {re.name}
              </h3>
              <span className="badge badge-green">Afinidad Piloto: {re.driver_affinity}%</span>
            </div>
            <div className="mono" style={{ fontSize: "0.82rem", display: "flex", gap: 16, flexWrap: "wrap" }}>
              <span>Feedback Setup: <strong>{re.setup_feedback}</strong></span>
              <span>Comunicación: <strong>{re.communication}</strong></span>
              <span>Gestión Carrera: <strong>{re.race_management}</strong></span>
            </div>
            <div className="progress-bar" style={{ marginTop: 8 }}>
              <div className="progress-fill" style={{ width: `${re.driver_affinity}%`, background: "var(--green)" }} />
            </div>
          </div>
        ))}
      </div>

      {/* Pit Crew Operations & Training (Between-GP updtr equivalent) */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">
            <Timer size={17} color="#e10600" /> Entrenamiento del Equipo de Boxes (Dirigido por {sd.name})
          </h3>
          <span className="badge">Enfoque actual: {pc.training_focus}</span>
        </div>
        <div className="grid-3" style={{ marginBottom: 14 }}>
          <div className="kpi-box">
            <div className="kpi-label">Tiempo Base de Parada</div>
            <div className="kpi-value mono" style={{ color: "var(--cyan)" }}>{pc.base_stop_time_s}s</div>
          </div>
          <div className="kpi-box">
            <div className="kpi-label">Tasa de Error en Boxes</div>
            <div className="kpi-value mono" style={{ color: pc.error_rate > 0.06 ? "#f87171" : "var(--green)" }}>
              {(pc.error_rate * 100).toFixed(2)}%
            </div>
          </div>
          <div className="kpi-box">
            <div className="kpi-label">Fatiga de Mecánicos</div>
            <div className="kpi-value mono" style={{ color: pc.fatigue > 65 ? "#f87171" : "var(--amber)" }}>
              {Number(pc.fatigue).toFixed(1)}%
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <button className="btn btn-primary" onClick={() => runPitTraining("SPEED")}>
            Entrenar Velocidad (Gatos y Pistolas)
          </button>
          <button className="btn btn-cyan" onClick={() => runPitTraining("SAFETY")}>
            Entrenar Seguridad (Anti-Errores)
          </button>
          <button className="btn" onClick={() => runPitTraining("BALANCED")}>
            Plan Equilibrado
          </button>
          <button className="btn btn-green" onClick={() => runPitTraining("RECOVERY")}>
            Semana de Descarga / Recuperación
          </button>
        </div>
      </div>
    </div>
  );
};
