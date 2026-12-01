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
}

function interpolateOnPolyline(points: [number, number][], progress: number): [number, number] {
  if (!points || points.length < 2) return [500, 300];
  const closed = [...points, points[0]];
  const segLengths: number[] = [];
  let total = 0;
  for (let i = 0; i < closed.length - 1; i++) {
    const dx = closed[i + 1][0] - closed[i][0];
    const dy = closed[i + 1][1] - closed[i][1];
    const len = Math.hypot(dx, dy);
    segLengths.push(len);
    total += len;
  }
  if (total <= 0) return points[0];
  let dist = (((progress % 1) + 1) % 1) * total;
  for (let i = 0; i < segLengths.length; i++) {
    if (dist <= segLengths[i] || i === segLengths.length - 1) {
      const ratio = segLengths[i] > 0 ? dist / segLengths[i] : 0;
      return [
        closed[i][0] + (closed[i + 1][0] - closed[i][0]) * ratio,
        closed[i][1] + (closed[i + 1][1] - closed[i][1]) * ratio,
      ];
    }
    dist -= segLengths[i];
  }
  return points[0];
}

export const CircuitMap2D: React.FC<CircuitMap2DProps> = ({
  circuitName,
  svgPoints,
  cars,
  flag,
  weather,
  lap,
  totalLaps,
}) => {
  const pathD = useMemo(() => {
    if (!svgPoints || svgPoints.length < 2) return "";
    return (
      svgPoints.map(([x, y], idx) => `${idx === 0 ? "M" : "L"} ${x} ${y}`).join(" ") + " Z"
    );
  }, [svgPoints]);

  const flagColor =
    flag === "SC" || flag === "VSC"
      ? "#facc15"
      : flag === "RED"
      ? "#ef4444"
      : "#22c55e";

  const startPt = svgPoints[0] || [140, 460];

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
          d={pathD}
          fill="none"
          stroke={flag === "SC" ? "rgba(250, 204, 21, 0.25)" : "rgba(0, 210, 190, 0.16)"}
          strokeWidth="26"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        {/* Asphalt track */}
        <path
          d={pathD}
          fill="none"
          stroke="#263248"
          strokeWidth="15"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        {/* Racing line */}
        <path
          d={pathD}
          fill="none"
          stroke="#64748b"
          strokeWidth="2.5"
          strokeDasharray="8 6"
          strokeLinejoin="round"
        />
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
            const [cx, cy] = interpolateOnPolyline(svgPoints, car.track_progress);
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
    </div>
  );
};
