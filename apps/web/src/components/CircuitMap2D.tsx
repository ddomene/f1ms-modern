import React, { useMemo } from "react";

interface CarMarker {
  driver_code: string;
  team_color: string;
  position: number;
  track_progress: number;
  status: string;
  compound: string;
}

interface CircuitMap2DProps {
  circuitName: string;
  svgPoints: [number, number][];
  cars: CarMarker[];
  flag: string;
  weather: string;
  lap: number;
  totalLaps: number;
  sectorLandmarks?: string[];
}

function clamp(val: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, val));
}

function sampleClosedCatmullRom(
  points: [number, number][],
  samplesPerSegment = 14
): [number, number][] {
  if (!points || points.length < 3) return points || [];
  const n = points.length;
  const out: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const p0 = points[(i - 1 + n) % n];
    const p1 = points[i];
    const p2 = points[(i + 1) % n];
    const p3 = points[(i + 2) % n];
    for (let s = 0; s < samplesPerSegment; s++) {
      const t = s / samplesPerSegment;
      const t2 = t * t;
      const t3 = t2 * t;
      const x =
        0.5 *
        (2 * p1[0] +
          (-p0[0] + p2[0]) * t +
          (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
          (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
      const y =
        0.5 *
        (2 * p1[1] +
          (-p0[1] + p2[1]) * t +
          (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
          (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
      out.push([clamp(x, 24, 976), clamp(y, 24, 536)]);
    }
  }
  return out;
}

function buildPolylineMetrics(points: [number, number][]) {
  if (!points || points.length < 2) {
    return { closed: [] as [number, number][], cumLengths: [0], total: 0 };
  }
  const closed = [...points, points[0]];
  const cumLengths = [0];
  let total = 0;
  for (let i = 0; i < closed.length - 1; i++) {
    const len = Math.hypot(closed[i + 1][0] - closed[i][0], closed[i + 1][1] - closed[i][1]);
    total += len;
    cumLengths.push(total);
  }
  return { closed, cumLengths, total };
}

function pointAtFraction(
  closed: [number, number][],
  cumLengths: number[],
  total: number,
  progress: number
): [number, number] {
  if (closed.length < 2 || total <= 0) return closed[0] || [500, 300];
  const dist = (((progress % 1) + 1) % 1) * total;
  for (let i = 0; i < cumLengths.length - 1; i++) {
    if (dist <= cumLengths[i + 1] || i === cumLengths.length - 2) {
      const segLen = cumLengths[i + 1] - cumLengths[i];
      const ratio = segLen > 0 ? (dist - cumLengths[i]) / segLen : 0;
      return [
        closed[i][0] + (closed[i + 1][0] - closed[i][0]) * ratio,
        closed[i][1] + (closed[i + 1][1] - closed[i][1]) * ratio,
      ];
    }
  }
  return closed[0];
}

function buildArcSubpath(
  closed: [number, number][],
  cumLengths: number[],
  total: number,
  startFrac: number,
  endFrac: number,
  steps = 44
): string {
  if (closed.length < 2 || total <= 0) return "";
  const cmds: string[] = [];
  for (let i = 0; i <= steps; i++) {
    const frac = startFrac + ((endFrac - startFrac) * i) / steps;
    const [x, y] = pointAtFraction(closed, cumLengths, total, frac);
    cmds.push(`${i === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`);
  }
  return cmds.join(" ");
}

export const CircuitMap2D: React.FC<CircuitMap2DProps> = ({
  circuitName,
  svgPoints,
  cars,
  flag,
  weather,
  lap,
  totalLaps,
  sectorLandmarks,
}) => {
  const trackGeom = useMemo(() => {
    const smooth = sampleClosedCatmullRom(svgPoints, 14);
    const { closed, cumLengths, total } = buildPolylineMetrics(smooth);
    const fullPath =
      smooth.length >= 2
        ? smooth.map(([x, y], idx) => `${idx === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`).join(" ") + " Z"
        : "";
    const s1Path = buildArcSubpath(closed, cumLengths, total, 0, 1 / 3);
    const s2Path = buildArcSubpath(closed, cumLengths, total, 1 / 3, 2 / 3);
    const s3Path = buildArcSubpath(closed, cumLengths, total, 2 / 3, 1);
    const s2Marker = pointAtFraction(closed, cumLengths, total, 1 / 3);
    const s3Marker = pointAtFraction(closed, cumLengths, total, 2 / 3);
    return { closed, cumLengths, total, fullPath, s1Path, s2Path, s3Path, s2Marker, s3Marker };
  }, [svgPoints]);

  const flagColor =
    flag === "SC" || flag === "VSC"
      ? "#facc15"
      : flag === "RED"
      ? "#ef4444"
      : "#22c55e";

  const startPt = svgPoints[0] || [140, 460];
  const landmarks = sectorLandmarks && sectorLandmarks.length === 3 ? sectorLandmarks : null;

  return (
    <div className="track-svg-box">
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: 8,
          fontSize: "0.8rem",
        }}
      >
        <div>
          <strong>{circuitName}</strong>{" "}
          <span className="mono" style={{ color: "var(--text-muted)", marginLeft: 8 }}>
            LAP {lap}/{totalLaps}
          </span>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <span className="badge" style={{ borderColor: flagColor, color: flagColor }}>
            ● {flag}
          </span>
          <span className="badge badge-cyan">{weather}</span>
        </div>
      </div>

      <svg viewBox="0 0 1000 560" style={{ width: "100%", height: "auto", maxHeight: 330 }}>
        {/* Outer circuit glow */}
        <path
          d={trackGeom.fullPath}
          fill="none"
          stroke={flag === "SC" ? "rgba(250, 204, 21, 0.25)" : "rgba(0, 210, 190, 0.14)"}
          strokeWidth="26"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        {/* Asphalt track */}
        <path
          d={trackGeom.fullPath}
          fill="none"
          stroke="#1e293b"
          strokeWidth="16"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        {/* Colored S1 / S2 / S3 Sector Racing Lines */}
        <path
          d={trackGeom.s1Path}
          fill="none"
          stroke="#ef4444"
          strokeWidth="3.2"
          strokeOpacity="0.88"
          strokeLinecap="round"
        />
        <path
          d={trackGeom.s2Path}
          fill="none"
          stroke="#00d2be"
          strokeWidth="3.2"
          strokeOpacity="0.88"
          strokeLinecap="round"
        />
        <path
          d={trackGeom.s3Path}
          fill="none"
          stroke="#a855f7"
          strokeWidth="3.2"
          strokeOpacity="0.88"
          strokeLinecap="round"
        />

        {/* Sector Boundary Markers */}
        {trackGeom.total > 0 && (
          <>
            <circle cx={trackGeom.s2Marker[0]} cy={trackGeom.s2Marker[1]} r="5" fill="#00d2be" stroke="#090b10" strokeWidth="2" />
            <circle cx={trackGeom.s3Marker[0]} cy={trackGeom.s3Marker[1]} r="5" fill="#a855f7" stroke="#090b10" strokeWidth="2" />
          </>
        )}

        {/* Start/Finish marker */}
        <circle cx={startPt[0]} cy={startPt[1]} r="9" fill="#ffffff" stroke="#e10600" strokeWidth="3" />
        <text
          x={startPt[0] + 14}
          y={startPt[1] + 4}
          fill="#f8fafc"
          fontSize="16"
          fontWeight="800"
        >
          META
        </text>

        {/* Live Car Markers */}
        {cars
          .filter((c) => c.status === "RUNNING")
          .slice()
          .reverse()
          .map((car) => {
            const [cx, cy] = pointAtFraction(
              trackGeom.closed,
              trackGeom.cumLengths,
              trackGeom.total,
              car.track_progress
            );
            const isTop3 = car.position <= 3;
            return (
              <g key={car.driver_code} transform={`translate(${cx}, ${cy})`}>
                <circle
                  r={isTop3 ? 13 : 10}
                  fill={car.team_color || "#e10600"}
                  stroke="#090b10"
                  strokeWidth="2.5"
                />
                <text
                  y="4"
                  textAnchor="middle"
                  fill="#ffffff"
                  fontSize="9.5"
                  fontWeight="900"
                >
                  {car.position}
                </text>
                {car.position <= 8 && (
                  <text
                    x="15"
                    y="4"
                    fill="#f1f5f9"
                    fontSize="12"
                    fontWeight="700"
                    style={{ paintOrder: "stroke", stroke: "#090b10", strokeWidth: 3 }}
                  >
                    {car.driver_code}
                  </text>
                )}
              </g>
            );
          })}
      </svg>

      {/* S1 / S2 / S3 Sector Legend & Circuit Corner Landmarks */}
      <div className="sector-legend">
        <span>
          <span className="sector-dot" style={{ background: "#ef4444" }} />
          <strong>S1:</strong> {landmarks ? landmarks[0] : "Sector 1"}
        </span>
        <span>
          <span className="sector-dot" style={{ background: "#00d2be" }} />
          <strong>S2:</strong> {landmarks ? landmarks[1] : "Sector 2"}
        </span>
        <span>
          <span className="sector-dot" style={{ background: "#a855f7" }} />
          <strong>S3:</strong> {landmarks ? landmarks[2] : "Sector 3"}
        </span>
      </div>
    </div>
  );
};
