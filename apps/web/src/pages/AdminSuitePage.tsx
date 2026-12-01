import React, { useCallback, useEffect, useState } from "react";
import {
  Globe,
  RefreshCw,
  Shield,
  Upload,
  CheckCircle2,
  MapPin,
  Sliders,
  PlusCircle,
  Archive,
  Users,
} from "lucide-react";
import { api, CircuitItem, UserInfo } from "../api/client";

interface Props {
  champId: string | null;
  championship: any | null;
  calendar: any[];
  teams: any[];
  onCreatedChampionship: (champId: string) => Promise<void>;
  onRefresh: () => Promise<void>;
}

const ERA_OPTIONS = [
  { value: "F1_2024_2026", label: "F1 2024–2026 (Moderno · Efecto Suelo + Cost Cap)" },
  { value: "F1_2010S", label: "F1 2010s (Híbridos V6 · DRS + Vuelta Rápida)" },
  { value: "F1_2000S", label: "F1 2000s (V10/V8 · Repostaje, sin DRS)" },
  { value: "F1_1990S", label: "F1 1990s (Clásico · 10-6-4-3-2-1 + Repostaje)" },
];

export const AdminSuitePage: React.FC<Props> = ({
  champId,
  championship,
  calendar,
  teams,
  onCreatedChampionship,
  onRefresh,
}) => {
  const [circuits, setCircuits] = useState<CircuitItem[]>([]);
  const [circuitCatFilter, setCircuitCatFilter] = useState<string>("ALL");
  const [circuitSearch, setCircuitSearch] = useState<string>("");
  const [customCircuitCat, setCustomCircuitCat] = useState<string>("ALL");
  const [users, setUsers] = useState<UserInfo[]>([]);
  const [history, setHistory] = useState<any[]>([]);

  // Season Importer state
  const [seasonYear, setSeasonYear] = useState(2025);
  const [seasonName, setSeasonName] = useState("Mundial F1 2025");
  const [offlineOnly, setOfflineOnly] = useState(true);
  const [maxRounds, setMaxRounds] = useState(12);

  // Custom Championship Creator state
  const [customName, setCustomName] = useState("Copa F1MS Personalizada");
  const [customYear, setCustomYear] = useState(2026);
  const [customEra, setCustomEra] = useState("F1_2024_2026");
  const [customCircuits, setCustomCircuits] = useState<string[]>([
    "bahrain",
    "silverstone",
    "monaco",
    "spa",
    "monza",
    "interlagos",
  ]);
  const [customSprints, setCustomSprints] = useState<string[]>(["spa", "interlagos"]);

  // FIA Rules Editor state
  const [rulesEra, setRulesEra] = useState("F1_2024_2026");
  const [rulesFastestLap, setRulesFastestLap] = useState(true);
  const [rulesTwoDry, setRulesTwoDry] = useState(true);
  const [rulesDrs, setRulesDrs] = useState(true);
  const [rulesRefueling, setRulesRefueling] = useState(false);
  const [rulesCostCap, setRulesCostCap] = useState(135_000_000);

  // Rollover, Import .txt, Validation & Users state
  const [regSeverity, setRegSeverity] = useState(0.15);
  const [importTxt, setImportTxt] = useState("");
  const [dryRun, setDryRun] = useState<any>(null);
  const [valGpId, setValGpId] = useState(calendar[0]?.id || "");
  const [validationRows, setValidationRows] = useState<any[]>([]);
  const [newUser, setNewUser] = useState({
    username: "",
    email: "",
    password: "",
    role: "MANAGER",
    team_id: "",
  });
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const loadAdminMetadata = useCallback(async () => {
    try {
      const [cList, uList] = await Promise.all([api.listCircuits(), api.listUsers()]);
      setCircuits(cList);
      setUsers(uList);
    } catch {
      // ignore initial metadata failure if unauthenticated in tests
    }
  }, []);

  const loadHistory = useCallback(async (cid: string) => {
    try {
      setHistory(await api.championshipHistory(cid));
    } catch {
      setHistory([]);
    }
  }, []);

  useEffect(() => {
    loadAdminMetadata();
  }, [loadAdminMetadata]);

  useEffect(() => {
    if (champId) loadHistory(champId);
    else setHistory([]);
  }, [champId, loadHistory]);

  useEffect(() => {
    if (calendar.length && !calendar.some((c) => c.id === valGpId)) {
      setValGpId(calendar[0].id);
    }
  }, [calendar, valGpId]);

  useEffect(() => {
    if (!championship) return;
    const r = championship.rules || {};
    setRulesEra(championship.era || "F1_2024_2026");
    setRulesFastestLap(Boolean(r.fastest_lap_point ?? true));
    setRulesTwoDry(Boolean(r.require_two_dry_compounds ?? true));
    setRulesDrs(Boolean(r.drs_enabled ?? true));
    setRulesRefueling(Boolean(r.refueling_enabled ?? false));
    setRulesCostCap(Number(r.cost_cap_usd ?? 135_000_000));
  }, [championship]);

  function toggleCustomCircuit(slug: string) {
    setCustomCircuits((prev) =>
      prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug]
    );
    setCustomSprints((prev) => prev.filter((s) => s !== slug));
  }

  function toggleCustomSprint(slug: string) {
    setCustomSprints((prev) =>
      prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug]
    );
  }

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

  async function handleCreateCustomChampionship(e: React.FormEvent) {
    e.preventDefault();
    if (customCircuits.length === 0) {
      setErr("Selecciona al menos un circuito para el campeonato personalizado.");
      return;
    }
    setBusy(true);
    setMsg(null);
    setErr(null);
    try {
      const res = await api.createChampionship({
        name: customName,
        season_year: customYear,
        era: customEra,
        circuit_slugs: customCircuits,
        sprint_slugs: customSprints,
      });
      setMsg(
        `Campeonato personalizado "${res.name}" creado con ${customCircuits.length} GPs. Recuerda importar las escuderías desde .txt antes de simular.`
      );
      await onCreatedChampionship(res.id);
    } catch (ex: any) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleSaveRules(e: React.FormEvent) {
    e.preventDefault();
    if (!champId) return;
    setMsg(null);
    setErr(null);
    try {
      await api.updateRules(champId, {
        era: rulesEra,
        fastest_lap_point: rulesFastestLap,
        require_two_dry_compounds: rulesTwoDry,
        drs_enabled: rulesDrs,
        refueling_enabled: rulesRefueling,
        cost_cap_usd: rulesCostCap,
      });
      setMsg("Reglamento FIA y Era actualizados correctamente para el campeonato activo.");
      await onRefresh();
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  async function handleRollover() {
    if (!champId) return;
    setMsg(null);
    setErr(null);
    try {
      const res = await api.rolloverSeason(champId, regSeverity);
      setMsg(
        `¡Salto de temporada ejecutado! Temporada anterior archivada. Nueva temporada: ${res.new_season_year}.`
      );
      await Promise.all([onRefresh(), loadHistory(champId)]);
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
    setMsg(null);
    setErr(null);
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
      await api.createUser({
        ...newUser,
        team_id: newUser.role === "MANAGER" ? newUser.team_id || null : null,
      });
      setMsg(`Usuario ${newUser.username} (${newUser.role}) creado.`);
      setNewUser({ username: "", email: "", password: "", role: "MANAGER", team_id: "" });
      setUsers(await api.listUsers());
    } catch (ex: any) {
      setErr(ex.message);
    }
  }

  const teamNameById = new Map(teams.map((t) => [t.id, `${t.code} · ${t.name}`]));

  return (
    <div>
      {msg && <div className="alert alert-ok">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      {/* Jolpica-F1 & Offline Season Importer */}
      <form className="card" onSubmit={handleImportSeason}>
        <div className="card-header">
          <h3 className="card-title">
            <Globe size={17} color="#00d2be" /> Importador de Temporadas Reales e Históricas (Jolpica-F1 + Presets Offline)
          </h3>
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
            <input
              type="number"
              min={3}
              max={24}
              value={maxRounds}
              onChange={(e) => setMaxRounds(Number(e.target.value))}
            />
          </div>
          <div className="form-field" style={{ justifyContent: "flex-end" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={offlineOnly}
                onChange={(e) => setOfflineOnly(e.target.checked)}
              />
              Usar Preset Offline rápido (2025 / 2005 / 1998)
            </label>
            <button type="submit" className="btn btn-primary" disabled={busy}>
              {busy ? "Importando..." : "Importar Temporada"}
            </button>
          </div>
        </div>
      </form>

      <div className="grid-2">
        {/* Custom Championship Creator */}
        <form className="card" onSubmit={handleCreateCustomChampionship}>
          <div className="card-header">
            <h3 className="card-title">
              <PlusCircle size={16} color="#00d2be" /> Crear Campeonato a Medida
            </h3>
            <span className="badge badge-cyan">{customCircuits.length} GPs</span>
          </div>
          <div className="grid-2" style={{ gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div className="form-field">
              <label>Nombre del Campeonato</label>
              <input
                required
                minLength={3}
                value={customName}
                onChange={(e) => setCustomName(e.target.value)}
              />
            </div>
            <div className="form-field">
              <label>Año</label>
              <input
                type="number"
                min={1950}
                max={2100}
                value={customYear}
                onChange={(e) => setCustomYear(Number(e.target.value))}
              />
            </div>
          </div>
          <div className="form-field">
            <label>Preset de Era Histórica</label>
            <select value={customEra} onChange={(e) => setCustomEra(e.target.value)}>
              {ERA_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 6 }}>
            <select
              aria-label="Filtrar circuitos del campeonato personalizado"
              value={customCircuitCat}
              onChange={(e) => setCustomCircuitCat(e.target.value)}
            >
              <option value="ALL">Todos ({circuits.length})</option>
              <option value="F1_CURRENT">Calendario 2025–2026</option>
              <option value="F1_2000_2025">Históricos F1 2000–2025</option>
              <option value="GRADE_1_NON_F1">FIA Grado 1 (Sin GP 2000–2026)</option>
              <option value="OVAL_NA">Óvalos EE. UU. / Canadá (Indy 500 + Oval)</option>
            </select>
          </div>
          <div style={{ maxHeight: 170, overflowY: "auto", display: "grid", gap: 4, marginBottom: 10 }}>
            {circuits
              .filter((c) => customCircuitCat === "ALL" || c.category === customCircuitCat)
              .map((c) => {
              const selected = customCircuits.includes(c.slug);
              const sprint = customSprints.includes(c.slug);
              return (
                <div
                  key={c.slug}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    fontSize: "0.78rem",
                    padding: "4px 8px",
                    background: "var(--bg-elevated)",
                    borderRadius: 6,
                  }}
                >
                  <label style={{ display: "flex", alignItems: "center", gap: 6, cursor: "pointer" }}>
                    <input
                      type="checkbox"
                      checked={selected}
                      onChange={() => toggleCustomCircuit(c.slug)}
                    />
                    <strong>{c.name}</strong> ({c.country})
                    {c.category === "GRADE_1_NON_F1" && (
                      <span className="badge badge-amber" style={{ fontSize: "0.66rem" }}>FIA G1</span>
                    )}
                    {c.category === "OVAL_NA" && (
                      <span className="badge badge-purple" style={{ fontSize: "0.66rem" }}>Óvalo NA</span>
                    )}
                  </label>
                  {selected && (
                    <label style={{ display: "flex", alignItems: "center", gap: 4, color: "var(--purple)" }}>
                      <input
                        type="checkbox"
                        checked={sprint}
                        onChange={() => toggleCustomSprint(c.slug)}
                      />
                      Sprint
                    </label>
                  )}
                </div>
              );
            })}
          </div>
          <button type="submit" className="btn btn-cyan" disabled={busy}>
            Crear Campeonato Personalizado
          </button>
        </form>

        {/* Active Championship FIA Rules & Era Editor */}
        <form className="card" onSubmit={handleSaveRules}>
          <div className="card-header">
            <h3 className="card-title">
              <Sliders size={16} color="#f59e0b" /> Editor de Reglamento FIA y Era Activa
            </h3>
          </div>
          <div className="form-field">
            <label>Era del Campeonato</label>
            <select
              aria-label="Era del Campeonato"
              value={rulesEra}
              onChange={(e) => setRulesEra(e.target.value)}
            >
              {ERA_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
          <div className="form-field">
            <label>Cost Cap FIA (USD)</label>
            <input
              type="number"
              min={50_000_000}
              max={500_000_000}
              step={5_000_000}
              value={rulesCostCap}
              onChange={(e) => setRulesCostCap(Number(e.target.value))}
            />
          </div>
          <div style={{ display: "grid", gap: 8, marginBottom: 12, fontSize: "0.84rem" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={rulesFastestLap}
                onChange={(e) => setRulesFastestLap(e.target.checked)}
              />
              Punto extra por Vuelta Rápida (Top 10)
            </label>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={rulesTwoDry}
                onChange={(e) => setRulesTwoDry(e.target.checked)}
              />
              Obligatorio usar 2 compuestos secos en carrera seca
            </label>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={rulesDrs}
                onChange={(e) => setRulesDrs(e.target.checked)}
              />
              DRS habilitado en zonas activas
            </label>
            <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={rulesRefueling}
                onChange={(e) => setRulesRefueling(e.target.checked)}
              />
              Repostaje en boxes permitido (Eras históricas)
            </label>
          </div>
          <button type="submit" className="btn btn-primary" disabled={!champId}>
            Guardar Reglamento FIA
          </button>
        </form>
      </div>

      <div className="grid-2">
        {/* Global Strategy Validator & Auto-Fix */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <CheckCircle2 size={16} color="#22c55e" /> Validador de Estrategias (*str.txt) y Auto-Fix
            </h3>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
            <select value={valGpId} onChange={(e) => setValGpId(e.target.value)}>
              {calendar.map((c) => (
                <option key={c.id} value={c.id}>
                  R{c.round_number} · {c.gp_name}
                </option>
              ))}
            </select>
            <button className="btn btn-sm btn-cyan" onClick={runValidateStrategies}>
              Comprobar Parrilla
            </button>
            <button className="btn btn-sm btn-green" onClick={runAutofixStrategies}>
              Auto-Fix / Generar KO
            </button>
          </div>
          {validationRows.length > 0 && (
            <table className="f1-table">
              <thead>
                <tr>
                  <th>Escudería</th>
                  <th>Estado</th>
                  <th>Detalle</th>
                </tr>
              </thead>
              <tbody>
                {validationRows.map((r) => (
                  <tr key={r.team_id}>
                    <td>
                      <strong>{r.team_code}</strong> {r.team_name}
                    </td>
                    <td>
                      <span
                        className={`badge ${
                          r.status === "OK" ? "badge-green" : r.status === "KO" ? "badge-amber" : "badge-red"
                        }`}
                      >
                        {r.status}
                      </span>
                    </td>
                    <td style={{ fontSize: "0.78rem" }}>
                      {[...r.errors, ...r.warnings].join(" · ") || "Reglamentaria"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Season Rollover (Rerater + Regulation Change + Archive) */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <RefreshCw size={16} color="#f59e0b" /> Cierre de Temporada (Archivo + Rerater + Reglamento)
            </h3>
          </div>
          <p style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: 0 }}>
            Archiva el palmarés WDC/WCC de la temporada actual, aplica progresión/regresión por edad,
            liquida premios WCC, limpia estrategias y pool antiguo, y aplica el cambio de reglamento.
          </p>
          <div className="form-field">
            <label>
              Severidad del Cambio de Reglamento:{" "}
              <strong className="mono">{Math.round(regSeverity * 100)}%</strong>
            </label>
            <input
              type="range"
              min={0.05}
              max={0.35}
              step={0.05}
              value={regSeverity}
              onChange={(e) => setRegSeverity(Number(e.target.value))}
            />
          </div>
          <button className="btn btn-primary" disabled={!champId} onClick={handleRollover}>
            Ejecutar Salto de Temporada
          </button>

          {history.length > 0 && (
            <div style={{ marginTop: 14 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.82rem", marginBottom: 6 }}>
                <Archive size={14} color="#00d2be" />
                <strong>Historial de Temporadas Archivadas ({history.length})</strong>
              </div>
              <table className="f1-table">
                <thead>
                  <tr>
                    <th>Año</th>
                    <th>Campeón Pilotos</th>
                    <th>Campeón Constructores</th>
                    <th>GPs</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="mono"><strong>{h.season_year}</strong></td>
                      <td>{h.champion_driver_name || "—"}</td>
                      <td>{h.champion_team_name || "—"}</td>
                      <td className="mono">
                        {h.completed_rounds}/{h.total_rounds}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="grid-2">
        {/* .txt Team Importer */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Upload size={16} color="#00d2be" /> Importar Escudería desde .txt (Dry-Run)
            </h3>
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
            <button className="btn btn-sm" onClick={handleDryRun}>
              Diagnóstico Dry-Run
            </button>
            <button
              className="btn btn-sm btn-green"
              disabled={!dryRun?.valid || !champId}
              onClick={handleCommitTeam}
            >
              Confirmar Alta
            </button>
          </div>
          {dryRun && (
            <div className={`alert ${dryRun.valid ? "alert-ok" : "alert-error"}`} style={{ marginTop: 8 }}>
              {dryRun.valid
                ? `Válido: ${dryRun.team_name} (${dryRun.team_code}) — ${dryRun.drivers_detected} pilotos detectados.`
                : `Errores: ${dryRun.errors.join("; ")}`}
            </div>
          )}
        </div>

        {/* Create User (with Role Selector) & Registered Users List */}
        <div className="card">
          <form onSubmit={handleCreateUser}>
            <div className="card-header">
              <h3 className="card-title">
                <Shield size={16} color="#e10600" /> Alta de Usuarios y Team Principals (RBAC)
              </h3>
            </div>
            <div className="grid-2" style={{ gridTemplateColumns: "1fr 1fr", gap: 8 }}>
              <div className="form-field">
                <label>Usuario</label>
                <input
                  required
                  value={newUser.username}
                  onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
                />
              </div>
              <div className="form-field">
                <label>Email</label>
                <input
                  required
                  type="email"
                  value={newUser.email}
                  onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                />
              </div>
              <div className="form-field">
                <label>Contraseña (8+)</label>
                <input
                  required
                  type="password"
                  minLength={8}
                  value={newUser.password}
                  onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                />
              </div>
              <div className="form-field">
                <label>Rol RBAC</label>
                <select
                  aria-label="Rol RBAC"
                  value={newUser.role}
                  onChange={(e) => setNewUser({ ...newUser, role: e.target.value })}
                >
                  <option value="MANAGER">MANAGER (Team Principal)</option>
                  <option value="VIEWER">VIEWER (Espectador)</option>
                  <option value="ADMIN">ADMIN (Dirección FIA)</option>
                </select>
              </div>
              <div className="form-field" style={{ gridColumn: "1 / -1" }}>
                <label>Escudería Asignada (solo para MANAGER)</label>
                <select
                  disabled={newUser.role !== "MANAGER"}
                  value={newUser.team_id}
                  onChange={(e) => setNewUser({ ...newUser, team_id: e.target.value })}
                >
                  <option value="">Sin escudería</option>
                  {teams.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.code} · {t.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <button type="submit" className="btn btn-cyan">
              Crear Usuario
            </button>
          </form>

          {users.length > 0 && (
            <div style={{ marginTop: 14 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.82rem", marginBottom: 6 }}>
                <Users size={14} color="#00d2be" />
                <strong>Usuarios Registrados ({users.length})</strong>
              </div>
              <table className="f1-table">
                <thead>
                  <tr>
                    <th>Usuario</th>
                    <th>Rol</th>
                    <th>Escudería</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td>
                        <strong>{u.username}</strong>{" "}
                        <span style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>{u.email}</span>
                      </td>
                      <td>
                        <span
                          className={`badge ${
                            u.role === "ADMIN" ? "badge-red" : u.role === "MANAGER" ? "badge-cyan" : ""
                          }`}
                        >
                          {u.role}
                        </span>
                      </td>
                      <td style={{ fontSize: "0.78rem" }}>
                        {u.team_id ? teamNameById.get(u.team_id) || u.team_id : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Real Circuits Catalog Preview */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
          <h3 className="card-title">
            <MapPin size={16} color="#00d2be" /> Catálogo Real de Circuitos ({circuits.length} trazados 2D · F1 2000–2026 + FIA Grado 1 + Óvalos NA)
          </h3>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <select
              aria-label="Filtrar catálogo de circuitos"
              value={circuitCatFilter}
              onChange={(e) => setCircuitCatFilter(e.target.value)}
            >
              <option value="ALL">Todas las categorías ({circuits.length})</option>
              <option value="F1_CURRENT">
                Calendario F1 2025–2026 ({circuits.filter((c) => c.category === "F1_CURRENT").length})
              </option>
              <option value="F1_2000_2025">
                Históricos F1 2000–2025 ({circuits.filter((c) => c.category === "F1_2000_2025").length})
              </option>
              <option value="GRADE_1_NON_F1">
                FIA Grado 1 sin GP 2000–2026 ({circuits.filter((c) => c.category === "GRADE_1_NON_F1").length})
              </option>
              <option value="OVAL_NA">
                Óvalos EE. UU. / Canadá ({circuits.filter((c) => c.category === "OVAL_NA").length})
              </option>
            </select>
            <input
              placeholder="Buscar circuito o país..."
              value={circuitSearch}
              onChange={(e) => setCircuitSearch(e.target.value)}
              style={{ minWidth: 190 }}
            />
          </div>
        </div>
        <div className="grid-4">
          {circuits
            .filter((c) => circuitCatFilter === "ALL" || c.category === circuitCatFilter)
            .filter((c) => {
              const q = circuitSearch.trim().toLowerCase();
              return !q || c.name.toLowerCase().includes(q) || c.country.toLowerCase().includes(q) || c.slug.includes(q);
            })
            .map((c) => (
              <div key={c.slug} className="kpi-box">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, marginBottom: 4 }}>
                  <span
                    className={`badge ${
                      c.category === "F1_CURRENT"
                        ? "badge-green"
                        : c.category === "GRADE_1_NON_F1"
                        ? "badge-amber"
                        : c.category === "OVAL_NA"
                        ? "badge-purple"
                        : "badge-cyan"
                    }`}
                    style={{ fontSize: "0.66rem" }}
                  >
                    {c.category === "F1_CURRENT"
                      ? "F1 2025–2026"
                      : c.category === "GRADE_1_NON_F1"
                      ? c.fia_grade || "FIA Grade 1"
                      : c.category === "OVAL_NA"
                      ? c.fia_grade || "Óvalo NA"
                      : "F1 2000–2025"}
                  </span>
                  {c.f1_years && (
                    <span style={{ fontSize: "0.66rem", color: "var(--text-muted)" }}>{c.f1_years}</span>
                  )}
                </div>
                <div style={{ fontWeight: 700, fontSize: "0.86rem" }}>{c.name}</div>
                <div style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>
                  {c.country} · {c.laps}v · {c.lap_length_km}km · DRS {c.drs_zones}
                </div>
                <div className="mono" style={{ fontSize: "0.72rem", marginTop: 4, color: "var(--cyan)" }}>
                  Abrasión {c.tyre_abrasion} · Lluvia {Math.round(c.rain_probability * 100)}% · SC{" "}
                  {Math.round(c.sc_probability * 100)}%
                </div>
              </div>
            ))}
        </div>
      </div>
    </div>
  );
};
