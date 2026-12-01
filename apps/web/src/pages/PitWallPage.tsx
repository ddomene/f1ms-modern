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
    setErr(null);
    setMsg(null);
    Promise.all([api.getStrategy(gpId, selectedTeamId), api.getGrandPrix(gpId)])
      .then(([sData, gpData]) => {
        setStrategy(sData.strategy);
        setRawText(sData.raw_text || "");
        const team = teams.find((t) => t.id === selectedTeamId);
        const fb = (gpData.practice || []).filter((p: any) => !team || p.team_code === team.code);
        setPracticeFeedback(fb);
      })
      .catch((e) => setErr(e.message));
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
          <button className="btn btn-sm" onClick={() => setMode(mode === "visual" ? "raw" : "visual")}>
            <Code size={14} /> {mode === "visual" ? "Editor *str.txt" : "Modo Visual"}
          </button>
          <button className="btn btn-sm btn-primary" onClick={saveStrategy}>
            <Save size={14} /> Guardar Estrategia
          </button>
        </div>
      </div>

      {msg && <div className="alert alert-ok">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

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
            className="mono"
            rows={14}
            style={{ width: "100%" }}
            value={rawText}
            onChange={(e) => setRawText(e.target.value)}
          />
        </div>
      )}
    </div>
  );
};
