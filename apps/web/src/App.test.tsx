import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "./App";
import { CircuitMap2D } from "./components/CircuitMap2D";

describe("F1MS Modern Web Portal", () => {
  it("renders /setup-admin gatekeeper when setup is required", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({ needs_setup: true }),
      })
    );
    render(<App />);
    expect(await screen.findByText(/Primer Arranque/i)).toBeInTheDocument();
    expect(screen.getByText(/Bloqueo Permanente 404/i)).toBeInTheDocument();
  });

  it("renders 2D SVG circuit map with live car markers", () => {
    render(
      <CircuitMap2D
        circuitName="Autodromo Nazionale Monza"
        svgPoints={[
          [140, 470],
          [620, 470],
          [870, 300],
          [460, 160],
          [170, 300],
        ]}
        cars={[
          {
            driver_code: "VER",
            team_color: "#1e3a8a",
            position: 1,
            track_progress: 0.25,
            status: "RUNNING",
            compound: "Medium",
          },
          {
            driver_code: "LEC",
            team_color: "#dc0000",
            position: 2,
            track_progress: 0.22,
            status: "RUNNING",
            compound: "Soft",
          },
        ]}
        flag="GREEN"
        weather="DRY"
        lap={12}
        totalLaps={53}
      />
    );
    expect(screen.getByText("Autodromo Nazionale Monza")).toBeInTheDocument();
    expect(screen.getByText("VER")).toBeInTheDocument();
    expect(screen.getByText("LEC")).toBeInTheDocument();
  });
});
