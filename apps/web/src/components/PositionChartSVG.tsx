import React, { useMemo, useState } from "react";
import { TrendingUp } from "lucide-react";

interface Props {
  snapshots: any[];
  classification: any[];
}

interface DriverSeries {
  code: string;
  name: string;
  teamCode: string;
  color: string;
  finalPos: number;
  startPos: number;
  dnfLap: number | null;
  points: { lap: number; pos: number }[];
}

export const PositionChartSVG: React.FC<Props> = ({ snapshots, classification }) => {
  const [focusedDriver, setFocusedDriver] = useState<string | null>(null);

  const { series, maxLap, maxPos } = useMemo(() => {
    if (!snapshots || snapshots.length < 2) {
      return { series: [] as DriverSeries[], maxLap: 0, maxPos: 20 };
    }
    const metaByCode = new Map<string, any>();
    for (const r of classification || []) {
      metaByCode.set(r.driver_code, r);
    }

    const byCode = new Map<string, DriverSeries>();
    let highestPos = 10;

    for (const snap of snapshots) {
      const lap = Number(snap.lap || 0);
      for (const car of snap.cars || []) {
        const code = String(car.driver_code);
        const pos = Number(car.position || 20);
        if (pos > highestPos) highestPos = pos;

        let entry = byCode.get(code);
        if (!entry) {
          const meta = metaByCode.get(code);
          entry = {
            code,
            name: meta?.driver_name || code,
            teamCode: meta?.team_code || "",
            color: car.team_color || meta?.team_color || "#94a3b8",
            finalPos: Number(meta?.position || pos),
            startPos: Number(meta?.grid_position || pos),
            dnfLap: null,
            points: [],
          };
          byCode.set(code, entry);
        }
        if (car.status === "RUNNING") {
          entry.points.push({ lap, pos });
        } else if (entry.dnfLap === null) {
          entry.dnfLap = lap;
        }
      }
    }

    const list = Array.from(byCode.values()).sort((a, b) => a.finalPos - b.finalPos);
    const totalLaps = Number(snapshots[snapshots.length - 1]?.lap || snapshots.length);
    return { series: list, maxLap: Math.max(2, totalLaps), maxPos: Math.max(2, highestPos) };
  }, [snapshots, classification]);

  if (series.length === 0) return null;

  const width = 920;
  const height = 350;
  const padL = 44;
  const padR = 72;
  const padT = 20;
  const padB = 34;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const xForLap = (lap: number) => padL + ((lap - 1) / Math.max(1, maxLap - 1)) * plotW;
  const yForPos = (pos: number) => padT + ((pos - 1) / Math.max(1, maxPos - 1)) * plotH;

  const yTicks = Array.from({ length: maxPos }, (_, i) => i + 1).filter(
    (p) => p === 1 || p === maxPos || p % 5 === 0
  );
  const lapStep = maxLap > 100 ? 25 : maxLap > 45 ? 10 : maxLap > 20 ? 5 : 2;
  const xTicks: number[] = [1];
  for (let l = lapStep; l < maxLap; l += lapStep) xTicks.push(l);
  if (xTicks[xTicks.length - 1] !== maxLap) xTicks.push(maxLap);

  const focused = focusedDriver ? series.find((s) => s.code === focusedDriver) || null : null;

  return (
    <div className="card">
      <div className="card-header">
        <h3 className="card-title">
          <TrendingUp size={17} color="#00d2be" /> Evolución de Posiciones Vuelta a Vuelta (P1–P{maxPos})
        </h3>
        <div style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.78rem", color: "var(--text-muted)" }}>
          {focused ? (
            <>
              <span className="badge badge-cyan">
                {focused.code} ({focused.teamCode}) · Parrilla P{focused.startPos} → Meta P{focused.finalPos}
                {focused.dnfLap ? ` · DNF V${focused.dnfLap}` : ""}
              </span>
              <button className="btn btn-sm" onClick={() => setFocusedDriver(null)}>
                Ver todos
              </button>
            </>
          ) : (
            <span>Haz clic en un piloto o línea para resaltar su trazada</span>
          )}
        </div>
      </div>

      <div style={{ width: "100%", overflowX: "auto" }}>
        <svg
          viewBox={`0 0 ${width} ${height}`}
          role="img"
          aria-label="Gráfica de evolución de posiciones vuelta a vuelta"
          style={{ width: "100%", minWidth: 620, height: "auto", display: "block" }}
        >
          {/* Horizontal Position Grid */}
          {yTicks.map((pos) => {
            const y = yForPos(pos);
            return (
              <g key={`y-${pos}`}>
                <line
                  x1={padL}
                  y1={y}
                  x2={width - padR}
                  y2={y}
                  stroke={pos === 10 ? "rgba(0, 210, 190, 0.25)" : "rgba(148, 163, 184, 0.14)"}
                  strokeDasharray={pos === 10 ? "4 4" : undefined}
                />
                <text x={padL - 8} y={y + 4} textAnchor="end" fill="#94a3b8" fontSize="11" className="mono">
                  P{pos}
                </text>
              </g>
            );
          })}

          {/* Vertical Lap Ticks */}
          {xTicks.map((lap) => {
            const x = xForLap(lap);
            return (
              <g key={`x-${lap}`}>
                <line x1={x} y1={padT} x2={x} y2={height - padB} stroke="rgba(148, 163, 184, 0.08)" />
                <text x={x} y={height - 10} textAnchor="middle" fill="#94a3b8" fontSize="11" className="mono">
                  V{lap}
                </text>
              </g>
            );
          })}

          {/* Driver Position Traces */}
          {series.map((drv) => {
            if (drv.points.length === 0) return null;
            const isFocus = focusedDriver === drv.code;
            const dimmed = focusedDriver !== null && !isFocus;
            const d = drv.points
              .map((pt, i) => `${i === 0 ? "M" : "L"} ${xForLap(pt.lap).toFixed(1)} ${yForPos(pt.pos).toFixed(1)}`)
              .join(" ");
            const lastPt = drv.points[drv.points.length - 1];
            const endX = xForLap(lastPt.lap);
            const endY = yForPos(lastPt.pos);

            return (
              <g
                key={drv.code}
                style={{ cursor: "pointer" }}
                onClick={() => setFocusedDriver((prev) => (prev === drv.code ? null : drv.code))}
              >
                <path
                  d={d}
                  fill="none"
                  stroke={drv.color}
                  strokeWidth={isFocus ? 3.5 : 1.9}
                  strokeOpacity={dimmed ? 0.18 : 0.92}
                  strokeLinejoin="round"
                  strokeLinecap="round"
                />
                {drv.dnfLap !== null ? (
                  <g transform={`translate(${endX}, ${endY})`} opacity={dimmed ? 0.25 : 1}>
                    <circle r="4.5" fill="#090b10" stroke="#ef4444" strokeWidth="2" />
                    <text x="8" y="3.5" fill="#f87171" fontSize="9.5" fontWeight="700" className="mono">
                      {drv.code}×
                    </text>
                  </g>
                ) : (
                  <g opacity={dimmed ? 0.22 : 1}>
                    <circle cx={endX} cy={endY} r={isFocus ? 4 : 2.6} fill={drv.color} />
                    <text
                      x={width - padR + 8}
                      y={yForPos(drv.finalPos) + 3.5}
                      fill={isFocus ? "#ffffff" : "#cbd5e1"}
                      fontSize="10"
                      fontWeight={isFocus ? "800" : "600"}
                      className="mono"
                    >
                      P{drv.finalPos} {drv.code}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Interactive Driver Legend Pills */}
      <div className="filter-pills" style={{ marginTop: 10 }}>
        {series.map((drv) => {
          const active = focusedDriver === drv.code;
          return (
            <button
              key={drv.code}
              type="button"
              className={`filter-pill ${active ? "active" : ""}`}
              onClick={() => setFocusedDriver((prev) => (prev === drv.code ? null : drv.code))}
            >
              <span
                style={{
                  width: 8,
                  height: 8,
                  borderRadius: "50%",
                  background: drv.color,
                  display: "inline-block",
                }}
              />
              <span className="mono">
                P{drv.finalPos} {drv.code}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
