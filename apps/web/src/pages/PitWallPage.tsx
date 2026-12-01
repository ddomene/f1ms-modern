import React, { useEffect, useState } from "react";
import { Radio, Save, Sliders, Plus, Trash2, Code } from "lucide-react";
import { api } from "../api/client";

interface Props {
  gpId: string | null;
  calendar: any[];
  teams: any[];
  selectedTeamId: string | null;
  onChangeGp: (gpId: string) => void;
  onChangeTeam: (teamId: string) => void;
}

const SETUP_PARAMS = [
  { key: "front_wing_angle", label: "Alerón Delantero" },
  { key: "rear_wing_angle", label: "Alerón Trasero" },
  { key: "camber_stability", label: "Camber / Estabilidad" },
  { key: "suspension_height", label: "Suspensión / Altura" },
  { key: "differential_brakes", label: "Diferencial / Frenos" },
];

function formatStrategyToTxt(strategy: any): string {
  if (!strategy) return "";
  const lines: string[] = [`TEAM ${strategy.team_code || ""}`];
  const seats = Object.keys(strategy.car_plans || {}).sort();
  for (const seat of seats) {
    const p = strategy.car_plans[seat];
    if (!p) continue;
    const s = p.setup || {};
    lines.push(
      `CAR ${seat} ${p.driver_code || `C${seat}`} | START_TYRE ${p.start_compound || "Medium"} ` +
        `| PACE ${p.pace || "Standard"} | ERS ${p.ers || "Neutral"} | ENGINE ${p.engine || "Standard"} ` +
        `| FUEL ${Number(p.fuel_load_kg ?? 105).toFixed(1)} ` +
        `| SETUP ${s.front_wing_angle ?? 50},${s.rear_wing_angle ?? 50},${s.camber_stability ?? 50},${s.suspension_height ?? 50},${s.differential_brakes ?? 50}`
    );
  }
  const orders = strategy.raw_orders || [];
  if (orders.length > 0) {
    lines.push("");
    lines.push("# Órdenes condicionales AST (Muro de Boxes)");
    lines.push(...orders);
  }
  return lines.join("\n");
}

function parseRawTxtToStrategy(raw: string, prevStrategy: any): { strategy?: any; error?: string } {
  const next = {
    ...(prevStrategy || {}),
    car_plans: { ...(prevStrategy?.car_plans || {}) },
    raw_orders: [] as string[],
  };
  const validCompounds = new Set(["Soft", "Medium", "Hard", "Inter", "Wet"]);
  const validPaces = new Set(["Conserve", "Standard", "Push", "Attack"]);
  const validErs = new Set(["Harvest", "Neutral", "Deploy", "Overtake"]);
  const validEngines = new Set(["Safe", "Standard", "Push"]);

  for (const rawLine of raw.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    if (line.toUpperCase().startsWith("TEAM ")) {
      next.team_code = line.slice(5).trim().toUpperCase() || next.team_code;
      continue;
    }
    if (line.toUpperCase().startsWith("CAR ")) {
      const parts = line.split("|").map((p) => p.trim());
      const head = parts[0].split(/\s+/);
      const seat = head[1];
      const drv = head[2];
      if (!seat || (seat !== "1" && seat !== "2")) {
        return { error: `Línea CAR inválida en *str.txt: "${line}"` };
      }
      const existing = next.car_plans[seat] || {
        seat: Number(seat),
        driver_code: drv || `C${seat}`,
        start_compound: "Medium",
        pace: "Standard",
        ers: "Neutral",
        engine: "Standard",
        fuel_load_kg: 105,
        setup: {
          front_wing_angle: 50,
          rear_wing_angle: 50,
          camber_stability: 50,
          suspension_height: 50,
          differential_brakes: 50,
        },
      };
      const updated = {
        ...existing,
        driver_code: drv || existing.driver_code,
        setup: { ...(existing.setup || {}) },
      };
      for (const seg of parts.slice(1)) {
        const [kRaw, ...rest] = seg.split(/\s+/);
        const k = (kRaw || "").toUpperCase();
        const val = rest.join(" ").trim();
        if (k === "START_TYRE") {
          if (!validCompounds.has(val)) return { error: `Compuesto inválido en *str.txt: "${val}"` };
          updated.start_compound = val;
        } else if (k === "PACE") {
          if (!validPaces.has(val)) return { error: `Ritmo PACE inválido en *str.txt: "${val}"` };
          updated.pace = val;
        } else if (k === "ERS") {
          if (!validErs.has(val)) return { error: `Modo ERS inválido en *str.txt: "${val}"` };
          updated.ers = val;
        } else if (k === "ENGINE") {
          if (!validEngines.has(val)) return { error: `Modo ENGINE inválido en *str.txt: "${val}"` };
          updated.engine = val;
        } else if (k === "FUEL") {
          const num = Number(val);
          if (!Number.isFinite(num)) return { error: `Combustible inválido en *str.txt: "${val}"` };
          updated.fuel_load_kg = num;
        } else if (k === "SETUP") {
          const nums = val.split(",").map((n) => Number(n.trim()));
          if (nums.length !== 5 || nums.some((n) => !Number.isFinite(n))) {
            return { error: `SETUP inválido en *str.txt (se esperan 5 números): "${val}"` };
          }
          updated.setup = {
            front_wing_angle: Math.round(nums[0]),
            rear_wing_angle: Math.round(nums[1]),
            camber_stability: Math.round(nums[2]),
            suspension_height: Math.round(nums[3]),
            differential_brakes: Math.round(nums[4]),
          };
        }
      }
      next.car_plans[seat] = updated;
      continue;
    }
    if (line.toUpperCase().startsWith("IF ")) {
      next.raw_orders.push(line);
      continue;
    }
    return { error: `Línea no reconocida en *str.txt al volver a Modo Visual: "${line}"` };
  }
  return { strategy: next };
}

export const PitWallPage: React.FC<Props> = ({
  gpId,
  calendar,
  teams,
  selectedTeamId,
  onChangeGp,
  onChangeTeam,
}) => {
  const [strategy, setStrategy] = useState<any>(null);
  const [rawText, setRawText] = useState("");
  const [rawDirty, setRawDirty] = useState(false);
  const [practiceFeedback, setPracticeFeedback] = useState<any[]>([]);
  const [mode, setMode] = useState<"visual" | "raw">("visual");
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  // Visual AST Rule Builder quick state
  const [astCond, setAstCond] = useState("SAFETY_CAR == TRUE AND LAP >= 14 AND TYRE_WEAR >= 35");
  const [astOnce, setAstOnce] = useState(true);
  const [astAction, setAstAction] = useState("PIT CAR 1 Hard");

  useEffect(() => {
    if (!gpId || !selectedTeamId) return;
    let cancelled = false;
    setErr(null);
    setMsg(null);
    Promise.all([api.getStrategy(gpId, selectedTeamId), api.getGrandPrix(gpId, { includeSnapshots: false })])
      .then(([sData, gpData]) => {
        if (cancelled) return;
        setStrategy(sData.strategy);
        setRawText(sData.raw_text || "");
        setRawDirty(false);
        const team = teams.find((t) => t.id === selectedTeamId);
        const fb = (gpData.practice || []).filter((p: any) => !team || p.team_code === team.code);
        setPracticeFeedback(fb);
      })
      .catch((e) => {
        if (!cancelled) setErr(e.message);
      });
    return () => {
      cancelled = true;
    };
  }, [gpId, selectedTeamId, teams]);

  function updateCarField(seat: string, field: string, value: any) {
    setStrategy((prev: any) => ({
      ...prev,
      car_plans: {
        ...prev.car_plans,
        [seat]: { ...prev.car_plans[seat], [field]: value },
      },
    }));
  }

  function updateSetupField(seat: string, param: string, val: number) {
    setStrategy((prev: any) => ({
      ...prev,
      car_plans: {
        ...prev.car_plans,
        [seat]: {
          ...prev.car_plans[seat],
          setup: { ...prev.car_plans[seat].setup, [param]: val },
        },
      },
    }));
  }

  function addAstRule() {
    const line = `IF ${astCond.trim()} THEN ${astOnce ? "ONCE " : ""}${astAction.trim()}`;
    setStrategy((prev: any) => ({
      ...prev,
      raw_orders: [...(prev.raw_orders || []), line],
    }));
  }

  function removeAstRule(idx: number) {
    setStrategy((prev: any) => ({
      ...prev,
      raw_orders: (prev.raw_orders || []).filter((_: any, i: number) => i !== idx),
    }));
  }

  async function saveStrategy() {
    if (!gpId || !selectedTeamId) return;
    setErr(null);
    setMsg(null);
    try {
      const payload = mode === "raw" ? { raw_text: rawText } : { strategy };
      const res = await api.saveStrategy(gpId, selectedTeamId, payload);
      setStrategy(res.strategy);
      setRawText(res.raw_text);
      setRawDirty(false);
      setMsg("Estrategia *str.txt guardada y validada con secreto pre-sesión.");
    } catch (e: any) {
      setErr(e.message);
    }
  }

  return (
    <div>
      <div className="card" style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Sliders size={20} color="#00d2be" />
          <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Muro de Boxes — Setup (5 Parámetros) y Órdenes AST (*str.txt)</h2>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <select value={gpId || ""} onChange={(e) => onChangeGp(e.target.value)}>
            {calendar.map((c) => (
              <option key={c.id} value={c.id}>R{c.round_number} · {c.gp_name}</option>
            ))}
          </select>
          <select value={selectedTeamId || ""} onChange={(e) => onChangeTeam(e.target.value)}>
            {teams.map((t) => (
              <option key={t.id} value={t.id}>{t.code} · {t.name}</option>
            ))}
          </select>
          <button
            className="btn btn-sm"
            onClick={() => {
              if (mode === "visual" && strategy) {
                setRawText(formatStrategyToTxt(strategy));
                setRawDirty(false);
                setMode("raw");
              } else {
                if (rawDirty) {
                  const parsed = parseRawTxtToStrategy(rawText, strategy);
                  if (parsed.error) {
                    setErr(
                      `${parsed.error}. Corrige el texto o guarda directamente en modo *str.txt antes de volver a Modo Visual.`
                    );
                    return;
                  }
                  if (parsed.strategy) {
                    setStrategy(parsed.strategy);
                    setErr(null);
                    setMsg("Cambios del editor *str.txt sincronizados con el Modo Visual.");
                  }
                  setRawDirty(false);
                }
                setMode("visual");
              }
            }}
          >
            <Code size={14} /> {mode === "visual" ? "Editor *str.txt" : "Modo Visual"}
          </button>
          <button className="btn btn-sm btn-primary" onClick={saveStrategy}>
            <Save size={14} /> Guardar Estrategia
          </button>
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

      {/* Race Engineer Practice Feedback */}
      {practiceFeedback.length > 0 && (
        <div className="grid-2">
          {practiceFeedback.map((fb: any) => (
            <div key={fb.driver_code} className="card" style={{ borderLeft: "4px solid var(--cyan)" }}>
              <div className="card-header">
                <h3 className="card-title">
                  <Radio size={16} color="#00d2be" /> Feedback FP1–FP3: {fb.driver_name} ({fb.engineer_name})
                </h3>
                <span className="badge badge-green">Confianza Setup: {fb.setup_confidence}%</span>
              </div>
              <p style={{ fontSize: "0.84rem", marginTop: 0 }}>{fb.radio_summary}</p>
              <div style={{ display: "grid", gap: 6 }}>
                {(fb.parameters || []).map((p: any) => (
                  <div
                    key={p.parameter}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      fontSize: "0.78rem",
                      padding: "4px 8px",
                      background: "var(--bg-elevated)",
                      borderRadius: 6,
                    }}
                  >
                    <span>{p.engineer_note}</span>
                    <span className="mono badge">{p.suggested_min}–{p.suggested_max}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {strategy && mode === "visual" && (
        <>
          <div className="grid-2">
            {["1", "2"].map((seat) => {
              const plan = strategy.car_plans?.[seat];
              if (!plan) return null;
              return (
                <div key={seat} className="card">
                  <div className="card-header">
                    <h3 className="card-title">Coche #{seat} · {plan.driver_code}</h3>
                    <span className={`tyre-pill tyre-${plan.start_compound}`}>{plan.start_compound[0]}</span>
                  </div>

                  <div className="grid-2" style={{ gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                    <div className="form-field">
                      <label>Compuesto Salida</label>
                      <select
                        value={plan.start_compound}
                        onChange={(e) => updateCarField(seat, "start_compound", e.target.value)}
                      >
                        <option value="Soft">Soft (Rojo)</option>
                        <option value="Medium">Medium (Amarillo)</option>
                        <option value="Hard">Hard (Blanco)</option>
                        <option value="Inter">Inter (Verde)</option>
                        <option value="Wet">Wet (Azul)</option>
                      </select>
                    </div>
                    <div className="form-field">
                      <label>Ritmo (PACE)</label>
                      <select
                        value={plan.pace}
                        onChange={(e) => updateCarField(seat, "pace", e.target.value)}
                      >
                        <option value="Conserve">Conserve</option>
                        <option value="Standard">Standard</option>
                        <option value="Push">Push</option>
                        <option value="Attack">Attack</option>
                      </select>
                    </div>
                    <div className="form-field">
                      <label>Modo ERS</label>
                      <select
                        value={plan.ers}
                        onChange={(e) => updateCarField(seat, "ers", e.target.value)}
                      >
                        <option value="Harvest">Harvest</option>
                        <option value="Neutral">Neutral</option>
                        <option value="Deploy">Deploy</option>
                        <option value="Overtake">Overtake</option>
                      </select>
                    </div>
                    <div className="form-field">
                      <label>Modo de Motor (ENGINE)</label>
                      <select
                        aria-label={`Modo de Motor Coche #${seat}`}
                        value={plan.engine || "Standard"}
                        onChange={(e) => updateCarField(seat, "engine", e.target.value)}
                      >
                        <option value="Safe">Safe (Fiabilidad)</option>
                        <option value="Standard">Standard</option>
                        <option value="Push">Push (Máx. Potencia)</option>
                      </select>
                    </div>
                    <div className="form-field">
                      <label>Combustible (kg)</label>
                      <input
                        type="number"
                        min={20}
                        max={115}
                        value={plan.fuel_load_kg}
                        onChange={(e) => updateCarField(seat, "fuel_load_kg", Number(e.target.value))}
                      />
                    </div>
                  </div>

                  <div style={{ marginTop: 8 }}>
                    {SETUP_PARAMS.map((sp) => (
                      <div key={sp.key} style={{ marginBottom: 8 }}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem" }}>
                          <span>{sp.label}</span>
                          <strong className="mono">{plan.setup?.[sp.key] ?? 50}</strong>
                        </div>
                        <input
                          type="range"
                          min={0}
                          max={100}
                          style={{ width: "100%" }}
                          value={plan.setup?.[sp.key] ?? 50}
                          onChange={(e) => updateSetupField(seat, sp.key, Number(e.target.value))}
                        />
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Visual AST Orders Builder */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">Constructor Visual de Órdenes Condicionales AST</h3>
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center", marginBottom: 12 }}>
              <span className="badge badge-cyan">IF</span>
              <input
                style={{ flex: 2, minWidth: 260 }}
                value={astCond}
                onChange={(e) => setAstCond(e.target.value)}
                placeholder="SAFETY_CAR == TRUE AND LAP >= 14"
              />
              <span className="badge badge-cyan">THEN</span>
              <label style={{ display: "flex", alignItems: "center", gap: 4, fontSize: "0.8rem" }}>
                <input type="checkbox" checked={astOnce} onChange={(e) => setAstOnce(e.target.checked)} /> ONCE
              </label>
              <input
                style={{ flex: 1, minWidth: 170 }}
                value={astAction}
                onChange={(e) => setAstAction(e.target.value)}
                placeholder="PIT CAR 1 Hard"
              />
              <button className="btn btn-sm btn-green" onClick={addAstRule}>
                <Plus size={14} /> Añadir Orden
              </button>
            </div>

            <div style={{ display: "grid", gap: 6 }}>
              {(strategy.raw_orders || []).map((rule: string, idx: number) => (
                <div
                  key={idx}
                  className="mono"
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "7px 10px",
                    background: "var(--bg-elevated)",
                    borderRadius: 6,
                    fontSize: "0.8rem",
                  }}
                >
                  <span>{rule}</span>
                  <button className="btn btn-sm" onClick={() => removeAstRule(idx)}>
                    <Trash2 size={13} />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </>
      )}

      {mode === "raw" && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Editor Directo *str.txt</h3>
          </div>
          <textarea
            aria-label="Editor *str.txt"
            className="mono"
            rows={14}
            style={{ width: "100%" }}
            value={rawText}
            onChange={(e) => {
              setRawText(e.target.value);
              setRawDirty(true);
            }}
          />
        </div>
      )}
    </div>
  );
};
