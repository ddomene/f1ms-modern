import React, { useEffect, useState } from "react";
import { Globe, RefreshCw, Shield, Upload, CheckCircle2, MapPin } from "lucide-react";
import { api, CircuitItem } from "../api/client";

interface Props {
  champId: string | null;
  calendar: any[];
  teams: any[];
  onCreatedChampionship: (champId: string) => Promise<void>;
  onRefresh: () => Promise<void>;
}

export const AdminSuitePage: React.FC<Props> = ({
  champId,
  calendar,
  teams,
  onCreatedChampionship,
  onRefresh,
}) => {
  const [circuits, setCircuits] = useState<CircuitItem[]>([]);
  const [seasonYear, setSeasonYear] = useState(2025);
  const [seasonName, setSeasonName] = useState("Mundial F1 2025");
  const [offlineOnly, setOfflineOnly] = useState(true);
  const [maxRounds, setMaxRounds] = useState(12);
  const [regSeverity, setRegSeverity] = useState(0.15);
  const [importTxt, setImportTxt] = useState("");
  const [dryRun, setDryRun] = useState<any>(null);
  const [valGpId, setValGpId] = useState(calendar[0]?.id || "");
  const [validationRows, setValidationRows] = useState<any[]>([]);
  const [newUser, setNewUser] = useState({ username: "", email: "", password: "", role: "MANAGER", team_id: "" });
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.listCircuits().then(setCircuits).catch(() => {});
  }, []);

  useEffect(() => {
    if (calendar.length && !valGpId) setValGpId(calendar[0].id);
  }, [calendar, valGpId]);

  async function handleImportSeason(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    setErr(null);
    try {
      const res = await api.importSeason({
        season_year: seasonYear,
        name: seasonName,
        offline_only: offlineOnly,
        max_rounds: maxRounds,
      });
      setMsg(
        `Temporada "${res.name}" importada vía ${res.source} (${res.teams_created} escuderías, ${res.rounds_created} GPs).`
      );
      await onCreatedChampionship(res.id);
    } catch (ex: any) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleRollover() {
    if (!champId) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.rolloverSeason(champId, regSeverity);
      setMsg(`¡Salto de temporada ejecutado! Nueva temporada: ${res.new_season_year}. Premios WCC, ATR y Cambio de Reglamento aplicados.`);
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function runValidateStrategies() {
    if (!valGpId) return;
    setValidationRows(await api.validateStrategies(valGpId));
  }

  async function runAutofixStrategies() {
    if (!valGpId) return;
    const res = await api.autofixStrategies(valGpId);
    setMsg(`Auto-Fix completado: ${res.fixed_or_generated} estrategia(s) reparadas o generadas.`);
    await runValidateStrategies();
  }

  async function handleDryRun() {
    setDryRun(await api.importTeamDryRun(importTxt));
  }

  async function handleCommitTeam() {
    if (!champId) return;
    try {
      const res = await api.importTeamCommit(champId, importTxt);
      setMsg(`Escudería ${res.name} (${res.code}) importada correctamente.`);
      setDryRun(null);
      setImportTxt("");
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function handleCreateUser(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    setErr(null);
    try {
      await api.createUser({ ...newUser, team_id: newUser.team_id || null });
      setMsg(`Usuario ${newUser.username} (${newUser.role}) creado.`);
      setNewUser({ username: "", email: "", password: "", role: "MANAGER", team_id: "" });
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  return (
    <div>
      {msg && <div className="alert alert-ok">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      {/* Jolpica-F1 & Offline Season Importer */}
      <form className="card" onSubmit={handleImportSeason}>
        <div className="card-header">
          <h3 className="card-title"><Globe size={17} color="#00d2be" /> Importador de Temporadas Reales e Históricas (Jolpica-F1 + Presets Offline)</h3>
        </div>
        <div className="grid-4">
          <div className="form-field">
            <label>Año de Temporada (1950–2026)</label>
            <input
              type="number"
              min={1950}
              max={2026}
              value={seasonYear}
              onChange={(e) => {
                const yr = Number(e.target.value);
                setSeasonYear(yr);
                setSeasonName(`Mundial F1 ${yr}`);
              }}
            />
          </div>
          <div className="form-field">
            <label>Nombre del Campeonato</label>
            <input value={seasonName} onChange={(e) => setSeasonName(e.target.value)} />
          </div>
          <div className="form-field">
            <label>Nº de Grandes Premios</label>
            <input type="number" min={3} max={24} value={maxRounds} onChange={(e) => setMaxRounds(Number(e.target.value))} />
          </div>
          <div className="form-field" style={{ justifyContent: "flex-end" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input type="checkbox" checked={offlineOnly} onChange={(e) => setOfflineOnly(e.target.checked)} />
              Usar Preset Offline rápido (2025 / 2005 / 1998)
            </label>
            <button type="submit" className="btn btn-primary" disabled={busy}>
              {busy ? "Importando..." : "Importar Temporada"}
            </button>
          </div>
        </div>
      </form>

      <div className="grid-2">
        {/* Global Strategy Validator & Auto-Fix */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><CheckCircle2 size={16} color="#22c55e" /> Validador de Estrategias (*str.txt) y Auto-Fix</h3>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
            <select value={valGpId} onChange={(e) => setValGpId(e.target.value)}>
              {calendar.map((c) => <option key={c.id} value={c.id}>R{c.round_number} · {c.gp_name}</option>)}
            </select>
            <button className="btn btn-sm btn-cyan" onClick={runValidateStrategies}>Comprobar Parrilla</button>
            <button className="btn btn-sm btn-green" onClick={runAutofixStrategies}>Auto-Fix / Generar KO</button>
          </div>
          {validationRows.length > 0 && (
            <table className="f1-table">
              <thead>
                <tr><th>Escudería</th><th>Estado</th><th>Detalle</th></tr>
              </thead>
              <tbody>
                {validationRows.map((r) => (
                  <tr key={r.team_id}>
                    <td><strong>{r.team_code}</strong> {r.team_name}</td>
                    <td>
                      <span className={`badge ${r.status === "OK" ? "badge-green" : r.status === "KO" ? "badge-amber" : "badge-red"}`}>
                        {r.status}
                      </span>
                    </td>
                    <td style={{ fontSize: "0.78rem" }}>{[...r.errors, ...r.warnings].join(" · ") || "Reglamentaria"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Season Rollover (Rerater + Regulation Change) */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><RefreshCw size={16} color="#f59e0b" /> Cierre de Temporada (Rerater + Cambio de Reglamento)</h3>
          </div>
          <p style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: 0 }}>
            Aplica progresión/regresión por edad a pilotos, liquida premios WCC, resetea Cost Cap y escala deslizante ATR, y aplica la penalización de cambio de reglamento amortiguada por la Investigación de cada fábrica.
          </p>
          <div className="form-field">
            <label>Severidad del Cambio de Reglamento: <strong className="mono">{Math.round(regSeverity * 100)}%</strong></label>
            <input type="range" min={0.05} max={0.35} step={0.05} value={regSeverity} onChange={(e) => setRegSeverity(Number(e.target.value))} />
          </div>
          <button className="btn btn-primary" disabled={!champId} onClick={handleRollover}>
            Ejecutar Salto de Temporada
          </button>
        </div>
      </div>

      <div className="grid-2">
        {/* .txt Team Importer */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Upload size={16} color="#00d2be" /> Importar Escudería desde .txt (Dry-Run)</h3>
          </div>
          <textarea
            rows={5}
            className="mono"
            style={{ width: "100%", marginBottom: 8 }}
            placeholder="Pega aquí el contenido .txt exportado de una escudería F1MS..."
            value={importTxt}
            onChange={(e) => setImportTxt(e.target.value)}
          />
          <div style={{ display: "flex", gap: 8 }}>
            <button className="btn btn-sm" onClick={handleDryRun}>Diagnóstico Dry-Run</button>
            <button className="btn btn-sm btn-green" disabled={!dryRun?.valid || !champId} onClick={handleCommitTeam}>Confirmar Alta</button>
          </div>
          {dryRun && (
            <div className={`alert ${dryRun.valid ? "alert-ok" : "alert-error"}`} style={{ marginTop: 8 }}>
              {dryRun.valid
                ? `Válido: ${dryRun.team_name} (${dryRun.team_code}) — ${dryRun.drivers_detected} pilotos detectados.`
                : `Errores: ${dryRun.errors.join("; ")}`}
            </div>
          )}
        </div>

        {/* Create Manager / Viewer */}
        <form className="card" onSubmit={handleCreateUser}>
          <div className="card-header">
            <h3 className="card-title"><Shield size={16} color="#e10600" /> Alta de Team Principals (Managers) y Usuarios</h3>
          </div>
          <div className="grid-2" style={{ gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div className="form-field">
              <label>Usuario</label>
              <input required value={newUser.username} onChange={(e) => setNewUser({ ...newUser, username: e.target.value })} />
            </div>
            <div className="form-field">
              <label>Email</label>
              <input required type="email" value={newUser.email} onChange={(e) => setNewUser({ ...newUser, email: e.target.value })} />
            </div>
            <div className="form-field">
              <label>Contraseña (8+)</label>
              <input required type="password" minLength={8} value={newUser.password} onChange={(e) => setNewUser({ ...newUser, password: e.target.value })} />
            </div>
            <div className="form-field">
              <label>Escudería Asignada</label>
              <select value={newUser.team_id} onChange={(e) => setNewUser({ ...newUser, team_id: e.target.value })}>
                <option value="">Sin escudería (Admin/Viewer)</option>
                {teams.map((t) => <option key={t.id} value={t.id}>{t.code} · {t.name}</option>)}
              </select>
            </div>
          </div>
          <button type="submit" className="btn btn-cyan">Crear Usuario</button>
        </form>
      </div>

      {/* Real Circuits Catalog Preview */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title"><MapPin size={16} color="#00d2be" /> Catálogo Real de Circuitos ({circuits.length} trazados 2D incluidos)</h3>
        </div>
        <div className="grid-4">
          {circuits.map((c) => (
            <div key={c.slug} className="kpi-box">
              <div style={{ fontWeight: 700, fontSize: "0.86rem" }}>{c.name}</div>
              <div style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>
                {c.country} · {c.laps}v · {c.lap_length_km}km · DRS {c.drs_zones}
              </div>
              <div className="mono" style={{ fontSize: "0.72rem", marginTop: 4, color: "var(--cyan)" }}>
                Abrasión {c.tyre_abrasion} · Lluvia {Math.round(c.rain_probability * 100)}% · SC {Math.round(c.sc_probability * 100)}%
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
