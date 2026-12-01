import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import App from "./App";
import { api, clearStoredTokens, setStoredTokens } from "./api/client";
import { CircuitMap2D } from "./components/CircuitMap2D";
import { AdminSuitePage } from "./pages/AdminSuitePage";
import { ChampionshipDashboard } from "./pages/ChampionshipDashboard";
import { FactoryRDPage } from "./pages/FactoryRDPage";
import { PitWallPage } from "./pages/PitWallPage";
import { RaceCenterPage } from "./pages/RaceCenterPage";
import { ScoutingFinancePage } from "./pages/ScoutingFinancePage";

function jsonResponse(body: any, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: new Headers({ "content-type": "application/json" }),
    json: async () => body,
    text: async () => JSON.stringify(body),
  };
}

describe("F1MS Modern Web Portal", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    clearStoredTokens();
  });

  it("renders /setup-admin gatekeeper when setup is required", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ needs_setup: true })));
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

  it("renders Sprint classification and Pit Stops telemetry in RaceCenterPage", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse({
          id: "gp-1",
          round_number: 1,
          gp_name: "GP de Bélgica",
          status: "FINISHED",
          weather_summary: "Seco",
          is_sprint: true,
          circuit: {
            slug: "spa",
            name: "Spa-Francorchamps",
            country: "Belgium",
            laps: 44,
            svg_points: [
              [100, 400],
              [500, 200],
              [800, 400],
            ],
          },
          lap_snapshots: [
            {
              lap: 44,
              flag: "GREEN",
              weather: "DRY",
              cars: [
                {
                  driver_code: "NOR",
                  team_color: "#ff8000",
                  position: 1,
                  track_progress: 0.9,
                  status: "RUNNING",
                  compound: "Hard",
                  gap_to_leader_s: 0,
                  last_lap_s: 106.2,
                  sector1_s: 31.1,
                  sector2_s: 45.2,
                  sector3_s: 29.9,
                  tyre_wear: 45,
                  pits: 1,
                },
              ],
            },
          ],
          race_classification: [
            {
              position: 1,
              grid_position: 2,
              positions_gained: 1,
              driver_code: "NOR",
              driver_name: "Lando Norris",
              team_code: "MCL",
              team_color: "#ff8000",
              total_time_s: 4680.123,
              gap_to_leader_s: 0,
              best_lap_s: 105.4,
              points: 25,
              rating: 9.2,
              status: "FINISHED",
              stints: [{ compound: "Medium", start_lap: 1, end_lap: 20 }],
            },
          ],
          sprint: [
            {
              position: 1,
              grid_position: 1,
              driver_code: "VER",
              driver_name: "Max Verstappen",
              team_code: "RBR",
              team_color: "#1e3a8a",
              total_time_s: 1520.5,
              gap_to_leader_s: 0,
              points: 8,
              status: "FINISHED",
            },
          ],
          pit_stops: [
            {
              lap: 20,
              driver_code: "NOR",
              team_code: "MCL",
              from_compound: "Medium",
              to_compound: "Hard",
              stationary_time_s: 2.34,
              total_loss_s: 22.1,
              fuel_added_kg: 0,
              error_occurred: true,
              error_reason: "tuerca atascada en la rueda delantera derecha",
            },
          ],
          events: [],
        })
      )
    );

    render(
      <RaceCenterPage
        gpId="gp-1"
        calendar={[{ id: "gp-1", round_number: 1, gp_name: "GP de Bélgica", status: "FINISHED" }]}
        onChangeGp={() => {}}
      />
    );

    expect(await screen.findByText(/Clasificación Carrera Sprint/i)).toBeInTheDocument();
    expect(screen.getByText(/Max Verstappen/i)).toBeInTheDocument();
    expect(screen.getByText(/Telemetría Detallada de Paradas en Boxes/i)).toBeInTheDocument();
    expect(screen.getByText(/tuerca atascada en la rueda delantera derecha/i)).toBeInTheDocument();
  });

  it("allows selecting ENGINE mode in PitWallPage and persists it on save", async () => {
    const fetchMock = vi.fn((url: string, opts?: RequestInit) => {
      if (url.includes("/strategy/") && (!opts?.method || opts.method === "GET")) {
        return Promise.resolve(
          jsonResponse({
            submitted: true,
            raw_text: "TEAM MCL",
            strategy: {
              team_code: "MCL",
              car_plans: {
                "1": {
                  seat: 1,
                  driver_code: "NOR",
                  start_compound: "Medium",
                  pace: "Standard",
                  ers: "Neutral",
                  engine: "Standard",
                  fuel_load_kg: 104,
                  setup: {
                    front_wing_angle: 60,
                    rear_wing_angle: 60,
                    camber_stability: 55,
                    suspension_height: 55,
                    differential_brakes: 55,
                  },
                },
              },
              raw_orders: [],
            },
          })
        );
      }
      if (url.includes("/strategy/") && opts?.method === "PUT") {
        const body = JSON.parse(String(opts.body));
        return Promise.resolve(jsonResponse({ status: "OK", strategy: body.strategy, raw_text: "TEAM MCL" }));
      }
      return Promise.resolve(jsonResponse({ id: "gp-1", practice: [] }));
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <PitWallPage
        gpId="gp-1"
        calendar={[{ id: "gp-1", round_number: 1, gp_name: "GP Bahrein" }]}
        teams={[{ id: "t-mcl", code: "MCL", name: "McLaren" }]}
        selectedTeamId="t-mcl"
        onChangeGp={() => {}}
        onChangeTeam={() => {}}
      />
    );

    const engineSelect = await screen.findByLabelText("Modo de Motor Coche #1");
    expect((engineSelect as HTMLSelectElement).value).toBe("Standard");
    fireEvent.change(engineSelect, { target: { value: "Push" } });
    fireEvent.click(screen.getByText(/Guardar Estrategia/i));

    await waitFor(() => {
      const putCall = fetchMock.mock.calls.find((c) => c[1]?.method === "PUT");
      expect(putCall).toBeTruthy();
      const sent = JSON.parse(String(putCall![1]!.body));
      expect(sent.strategy.car_plans["1"].engine).toBe("Push");
    });
  });

  it("renders AdminSuitePage RBAC role selector, users list, custom championship, rules editor & history", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url === "/api/circuits") {
          return Promise.resolve(
            jsonResponse([
              {
                id: "bahrain",
                slug: "bahrain",
                name: "Bahrain International Circuit",
                country: "Bahrain",
                laps: 57,
                lap_length_km: 5.4,
                tyre_abrasion: 1.35,
                rain_probability: 0.04,
                sc_probability: 0.4,
                drs_zones: 3,
              },
            ])
          );
        }
        if (url === "/api/auth/users") {
          return Promise.resolve(
            jsonResponse([
              { id: "u1", username: "fia_boss", email: "boss@f1ms.local", role: "ADMIN", team_id: null },
              { id: "u2", username: "mcl_tp", email: "mcl@f1ms.local", role: "MANAGER", team_id: "t-mcl" },
            ])
          );
        }
        if (url.includes("/history")) {
          return Promise.resolve(
            jsonResponse([
              {
                id: "arc-1",
                season_year: 2024,
                champion_driver_name: "Max Verstappen",
                champion_team_name: "Oracle Red Bull Racing",
                completed_rounds: 24,
                total_rounds: 24,
              },
            ])
          );
        }
        return Promise.resolve(jsonResponse({}));
      })
    );

    render(
      <AdminSuitePage
        champId="c-1"
        championship={{
          id: "c-1",
          era: "F1_2024_2026",
          rules: { cost_cap_usd: 135000000, fastest_lap_point: true, drs_enabled: true },
        }}
        calendar={[{ id: "gp-1", round_number: 1, gp_name: "GP Bahrein" }]}
        teams={[{ id: "t-mcl", code: "MCL", name: "McLaren" }]}
        onCreatedChampionship={async () => {}}
        onRefresh={async () => {}}
      />
    );

    expect(await screen.findByText(/Crear Campeonato a Medida/i)).toBeInTheDocument();
    expect(screen.getByText(/Editor de Reglamento FIA y Era Activa/i)).toBeInTheDocument();
    expect(screen.getByLabelText("Rol RBAC")).toBeInTheDocument();
    expect(await screen.findByText("fia_boss")).toBeInTheDocument();
    expect(await screen.findByText(/Historial de Temporadas Archivadas/i)).toBeInTheDocument();
    expect(screen.getByText("Max Verstappen")).toBeInTheDocument();
  });

  it("automatically refreshes JWT on HTTP 401 and retries original request", async () => {
    setStoredTokens("expired-access", "valid-refresh");
    let meCalls = 0;
    const fetchMock = vi.fn((url: string, opts?: RequestInit) => {
      if (url === "/api/auth/me") {
        meCalls += 1;
        if (meCalls === 1) {
          return Promise.resolve(jsonResponse({ detail: "Token expirado" }, 401));
        }
        expect((opts?.headers as Record<string, string>)["Authorization"]).toBe("Bearer fresh-access");
        return Promise.resolve(
          jsonResponse({ id: "u1", username: "boss", email: "boss@f1ms.local", role: "ADMIN", team_id: null })
        );
      }
      if (url === "/api/auth/refresh") {
        return Promise.resolve(jsonResponse({ access_token: "fresh-access", refresh_token: "fresh-refresh" }));
      }
      return Promise.resolve(jsonResponse({}));
    });
    vi.stubGlobal("fetch", fetchMock);

    const me = await api.me();
    expect(me.username).toBe("boss");
    expect(meCalls).toBe(2);
    expect(localStorage.getItem("f1ms_access_token")).toBe("fresh-access");
    expect(localStorage.getItem("f1ms_refresh_token")).toBe("fresh-refresh");
  });

  it("syncs visual slider/select changes into raw *str.txt editor in PitWallPage", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url.includes("/strategy/")) {
          return Promise.resolve(
            jsonResponse({
              submitted: true,
              raw_text: "TEAM MCL\nCAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,60,55,55,55",
              strategy: {
                team_code: "MCL",
                car_plans: {
                  "1": {
                    seat: 1,
                    driver_code: "NOR",
                    start_compound: "Medium",
                    pace: "Standard",
                    ers: "Neutral",
                    engine: "Standard",
                    fuel_load_kg: 104,
                    setup: {
                      front_wing_angle: 60,
                      rear_wing_angle: 60,
                      camber_stability: 55,
                      suspension_height: 55,
                      differential_brakes: 55,
                    },
                  },
                },
                raw_orders: [],
              },
            })
          );
        }
        return Promise.resolve(jsonResponse({ id: "gp-1", practice: [] }));
      })
    );

    render(
      <PitWallPage
        gpId="gp-1"
        calendar={[{ id: "gp-1", round_number: 1, gp_name: "GP Bahrein" }]}
        teams={[{ id: "t-mcl", code: "MCL", name: "McLaren" }]}
        selectedTeamId="t-mcl"
        onChangeGp={() => {}}
        onChangeTeam={() => {}}
      />
    );

    const engineSelect = await screen.findByLabelText("Modo de Motor Coche #1");
    fireEvent.change(engineSelect, { target: { value: "Push" } });
    fireEvent.click(screen.getByText(/Editor \*str\.txt/i));

    const textarea = await screen.findByRole("textbox");
    expect((textarea as HTMLTextAreaElement).value).toContain("ENGINE Push");
  });

  it("exposes circuits beyond index 16 (e.g. Interlagos) in AdminSuitePage and handles logged-out ScoutingFinancePage", async () => {
    const manyCircuits = Array.from({ length: 22 }, (_, i) => ({
      id: i === 20 ? "interlagos" : `circ-${i}`,
      slug: i === 20 ? "interlagos" : `circ-${i}`,
      name: i === 20 ? "Autódromo José Carlos Pace" : `Circuit ${i}`,
      country: i === 20 ? "Brazil" : "Country",
      laps: 71,
      lap_length_km: 4.3,
      tyre_abrasion: 1.0,
      rain_probability: 0.4,
      sc_probability: 0.5,
      drs_zones: 2,
    }));
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url === "/api/circuits") return Promise.resolve(jsonResponse(manyCircuits));
        if (url === "/api/auth/users") return Promise.resolve(jsonResponse([]));
        if (url.includes("/history")) return Promise.resolve(jsonResponse([]));
        if (url.startsWith("/api/teams/")) {
          return Promise.resolve(
            jsonResponse({
              id: "t-mcl",
              code: "MCL",
              name: "McLaren",
              budget_usd: 50_000_000,
              sponsors: [],
              scouting: { scouts_count: 4, reach: 80, accuracy: 80, negotiation: 80 },
            })
          );
        }
        return Promise.resolve(jsonResponse({}));
      })
    );

    render(
      <AdminSuitePage
        champId="c-1"
        championship={null}
        calendar={[]}
        teams={[]}
        onCreatedChampionship={async () => {}}
        onRefresh={async () => {}}
      />
    );
    expect((await screen.findAllByText(/Autódromo José Carlos Pace/i)).length).toBeGreaterThanOrEqual(2);

    render(
      <ScoutingFinancePage
        champId="c-1"
        teams={[{ id: "t-mcl", code: "MCL", name: "McLaren" }]}
        selectedTeamId="t-mcl"
        user={null}
        onChangeTeam={() => {}}
        onRefresh={async () => {}}
      />
    );
    expect(await screen.findByText(/Inicia sesión como Team Principal/i)).toBeInTheDocument();
  });

  it("filters circuits catalog by FIA Grade 1 and North American Oval categories in AdminSuitePage", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url === "/api/circuits") {
          return Promise.resolve(
            jsonResponse([
              {
                id: "madring",
                slug: "madring",
                name: "Madring (Circuito de Madrid – IFEMA)",
                country: "Spain",
                laps: 57,
                lap_length_km: 5.414,
                tyre_abrasion: 1.08,
                rain_probability: 0.14,
                sc_probability: 0.62,
                drs_zones: 2,
                fia_grade: "Grade 1",
                category: "F1_CURRENT",
                f1_years: "2026+",
              },
              {
                id: "motorland-aragon",
                slug: "motorland-aragon",
                name: "MotorLand Aragón (Alcañiz)",
                country: "Spain",
                laps: 58,
                lap_length_km: 5.345,
                tyre_abrasion: 1.22,
                rain_probability: 0.14,
                sc_probability: 0.38,
                drs_zones: 2,
                fia_grade: "Grade 1",
                category: "GRADE_1_NON_F1",
                f1_years: "Sin GP oficial (FIA Grade 1)",
              },
              {
                id: "indianapolis-oval",
                slug: "indianapolis-oval",
                name: "Indianapolis Motor Speedway (Oval · Indy 500)",
                country: "USA",
                laps: 200,
                lap_length_km: 4.023,
                tyre_abrasion: 1.18,
                rain_probability: 0.0,
                sc_probability: 0.72,
                drs_zones: 0,
                fia_grade: "Oval (F1 1950–1960 · IndyCar)",
                category: "OVAL_NA",
                f1_years: "1950–1960 (Indy 500 · Mundial F1)",
              },
            ])
          );
        }
        if (url === "/api/auth/users") return Promise.resolve(jsonResponse([]));
        if (url.includes("/history")) return Promise.resolve(jsonResponse([]));
        return Promise.resolve(jsonResponse({}));
      })
    );

    render(
      <AdminSuitePage
        champId="c-1"
        championship={null}
        calendar={[]}
        teams={[]}
        onCreatedChampionship={async () => {}}
        onRefresh={async () => {}}
      />
    );

    expect((await screen.findAllByText(/MotorLand Aragón/i)).length).toBeGreaterThanOrEqual(1);
    const filter = screen.getByLabelText("Filtrar catálogo de circuitos");
    fireEvent.change(filter, { target: { value: "GRADE_1_NON_F1" } });
    expect(screen.getAllByText(/MotorLand Aragón/i).length).toBeGreaterThanOrEqual(2);
    // Madring remains in custom creator (unfiltered) but is filtered out from the catalog grid (only 1 occurrence left)
    expect(screen.getAllByText(/Madring/i).length).toBe(1);

    // Filter by North American Ovals (OVAL_NA)
    fireEvent.change(filter, { target: { value: "OVAL_NA" } });
    expect(screen.getAllByText(/Indy 500/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByText(/MotorLand Aragón/i).length).toBe(1);
  });

  it("syncs PitWall raw *str.txt edits back to visual mode and resets FactoryRD works part on customer switch", async () => {
    const fetchMock = vi.fn((url: string) => {
      if (url.includes("/strategy/")) {
        return Promise.resolve(
          jsonResponse({
            submitted: true,
            raw_text: "TEAM MCL\nCAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,60,55,55,55",
            strategy: {
              team_code: "MCL",
              car_plans: {
                "1": {
                  seat: 1,
                  driver_code: "NOR",
                  start_compound: "Medium",
                  pace: "Standard",
                  ers: "Neutral",
                  engine: "Standard",
                  fuel_load_kg: 104,
                  setup: {
                    front_wing_angle: 60,
                    rear_wing_angle: 60,
                    camber_stability: 55,
                    suspension_height: 55,
                    differential_brakes: 55,
                  },
                },
              },
              raw_orders: [],
            },
          })
        );
      }
      if (url === "/api/teams/t-fer") {
        return Promise.resolve(
          jsonResponse({
            id: "t-fer",
            code: "FER",
            name: "Ferrari",
            budget_usd: 55_000_000,
            cost_cap_spent_usd: 10_000_000,
            car_overall: 86,
            technical_chief: { name: "TC" },
            head_of_aero: { name: "HA" },
            engineering: { engineers_count: 20, atr_hours_remaining: 80, cfd_runs_remaining: 30 },
            car: { front_wing: 86, rear_wing: 86, floor: 86, sidepods: 86, chassis: 86, suspension: 86 },
            power_unit: {
              supplier_name: "Ferrari",
              is_works_manufacturer: true,
              ice: 88,
              turbo: 87,
              ers: 86,
              gearbox: 86,
              cooling_package: 82,
              ers_mapping: 82,
              reliability: 84,
              wear: { ice: 10, turbo: 10, ers: 10, gearbox: 10 },
              units_used: { ice: 1, turbo: 1, ers: 1, gearbox: 1 },
            },
            dev_logs: [],
          })
        );
      }
      if (url === "/api/teams/t-mcl") {
        return Promise.resolve(
          jsonResponse({
            id: "t-mcl",
            code: "MCL",
            name: "McLaren",
            private_redacted: true,
            budget_usd: null,
            cost_cap_spent_usd: null,
            car_overall: 88,
            technical_chief: { name: "TC2" },
            head_of_aero: { name: "HA2" },
            engineering: { engineers_count: 20, atr_hours_remaining: null, cfd_runs_remaining: null },
            car: { front_wing: 88, rear_wing: 88, floor: 88, sidepods: 88, chassis: 88, suspension: 88 },
            power_unit: {
              supplier_name: "Mercedes",
              is_works_manufacturer: false,
              ice: 87,
              turbo: 86,
              ers: 87,
              gearbox: 86,
              cooling_package: 84,
              ers_mapping: 84,
              reliability: 85,
              wear: { ice: 15, turbo: 12, ers: 10, gearbox: 11 },
              units_used: { ice: 1, turbo: 1, ers: 1, gearbox: 1 },
            },
            dev_logs: [],
          })
        );
      }
      return Promise.resolve(jsonResponse({ id: "gp-1", practice: [] }));
    });
    vi.stubGlobal("fetch", fetchMock);

    // 1. PitWall raw -> visual sync preserves edited ENGINE Push
    render(
      <PitWallPage
        gpId="gp-1"
        calendar={[{ id: "gp-1", round_number: 1, gp_name: "GP Bahrein" }]}
        teams={[{ id: "t-mcl", code: "MCL", name: "McLaren" }]}
        selectedTeamId="t-mcl"
        onChangeGp={() => {}}
        onChangeTeam={() => {}}
      />
    );
    await screen.findByLabelText("Modo de Motor Coche #1");
    fireEvent.click(screen.getByText(/Editor \*str\.txt/i));
    const textarea = screen.getByLabelText("Editor *str.txt");
    fireEvent.change(textarea, {
      target: {
        value:
          "TEAM MCL\nCAR 1 NOR | START_TYRE Soft | PACE Push | ERS Deploy | ENGINE Push | FUEL 102.0 | SETUP 62,64,55,55,55",
      },
    });
    fireEvent.click(screen.getByText(/Modo Visual/i));
    const engSelect = (await screen.findByLabelText("Modo de Motor Coche #1")) as HTMLSelectElement;
    expect(engSelect.value).toBe("Push");

    // 2. FactoryRDPage resets works-only PU part ("ice") to "ers_mapping" when switching to Customer team & displays Confidencial
    const { rerender } = render(
      <FactoryRDPage
        teams={[
          { id: "t-fer", code: "FER", name: "Ferrari" },
          { id: "t-mcl", code: "MCL", name: "McLaren" },
        ]}
        selectedTeamId="t-fer"
        costCapUsd={135_000_000}
        onChangeTeam={() => {}}
        onRefresh={async () => {}}
      />
    );
    await screen.findByText(/Fábrica & I\+D — Ferrari/i);
    const selects = screen.getAllByRole("combobox");
    // Department select -> POWER_UNIT (default partName becomes "ice" on Works Ferrari)
    const deptSelect = selects.find((el) => el.innerHTML.includes("POWER_UNIT")) as HTMLSelectElement;
    fireEvent.change(deptSelect, { target: { value: "POWER_UNIT" } });

    rerender(
      <FactoryRDPage
        teams={[
          { id: "t-fer", code: "FER", name: "Ferrari" },
          { id: "t-mcl", code: "MCL", name: "McLaren" },
        ]}
        selectedTeamId="t-mcl"
        costCapUsd={135_000_000}
        onChangeTeam={() => {}}
        onRefresh={async () => {}}
      />
    );
    await screen.findByText(/Fábrica & I\+D — McLaren/i);
    expect(screen.getAllByText(/Confidencial/i).length).toBeGreaterThanOrEqual(2);
    const partSelect = screen
      .getAllByRole("combobox")
      .find((el) => el.innerHTML.includes("ers_mapping")) as HTMLSelectElement;
    await waitFor(() => {
      expect(partSelect.value).toBe("ers_mapping");
    });
  });

  it("lets ADMIN select EXHAUSTIVE commentary density before simulating a GP in ChampionshipDashboard", async () => {
    const fetchMock = vi.fn((url: string, opts?: RequestInit) => {
      if (url.includes("/simulate-race") && opts?.method === "POST") {
        return Promise.resolve(jsonResponse({ id: "gp-1", status: "FINISHED", security_seal: "F1MS-SEAL-TEST" }));
      }
      return Promise.resolve(jsonResponse({}));
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <ChampionshipDashboard
        overview={{
          championship: { id: "c-1", name: "Mundial 2026", era: "F1_2024_2026", season_year: 2026, completed_rounds: 0, total_rounds: 1 },
          wdc: [],
          wcc: [],
          calendar: [
            { id: "gp-1", round_number: 1, gp_name: "GP de Bahréin", circuit_name: "Sakhir", laps: 57, is_sprint: false, status: "SCHEDULED" },
          ],
        }}
        user={{ id: "u-1", username: "fia_admin", email: "a@b.c", role: "ADMIN", team_id: null }}
        onSelectGp={() => {}}
        onRefresh={async () => {}}
      />
    );

    const densitySelect = screen.getByLabelText("Densidad narrativa del GP");
    fireEvent.change(densitySelect, { target: { value: "EXHAUSTIVE" } });
    fireEvent.click(screen.getByText(/Simular GP/i));

    await waitFor(() => {
      const simCall = fetchMock.mock.calls.find((c) => String(c[0]).includes("/simulate-race"));
      expect(simCall).toBeTruthy();
      expect(JSON.parse(String(simCall![1]!.body))).toEqual({ commentary_density: "EXHAUSTIVE" });
    });
  });

  it("supports Wave 1-3 UX: RaceCenter filters + PositionChart + landmarks, PitWall lite GP fetch, ARQ async mode & pending R&D table", async () => {
    const fetchMock = vi.fn((url: string, opts?: RequestInit) => {
      if (url === "/api/grand-prix/gp-fin") {
        return Promise.resolve(
          jsonResponse({
            id: "gp-fin",
            round_number: 1,
            gp_name: "GP de Italia",
            status: "FINISHED",
            weather_summary: "Seco",
            fastest_lap_driver: "LEC",
            fastest_lap_time_s: "81.234",
            driver_of_the_day: "LEC",
            circuit: {
              slug: "monza",
              name: "Monza",
              country: "Italy",
              laps: 53,
              svg_points: [
                [140, 470],
                [620, 470],
                [870, 300],
                [460, 160],
                [170, 300],
              ],
              sector_landmarks: ["Chicane de Rettifilo", "Curvas de Lesmo", "Parabólica Alboreto"],
            },
            events: [
              { lap: 4, sector: 1, event_type: "OVERTAKE", message: "LEC supera a VER en Rettifilo" },
              { lap: 18, sector: 3, event_type: "PIT", message: "BOXES: VER entra a montar Hard" },
              { lap: 31, sector: 2, event_type: "FASTEST_LAP", message: "VUELTA RÁPIDA: LEC marca 1:21.234" },
            ],
            lap_snapshots: [
              {
                lap: 1,
                weather: "DRY",
                flag: "GREEN",
                cars: [
                  { driver_code: "VER", team_color: "#3671c6", position: 1, track_progress: 0.2, status: "RUNNING", compound: "Medium", gap_to_leader_s: 0, last_lap_s: 82.1, sector1_s: 27.1, sector2_s: 28.0, sector3_s: 27.0, tyre_wear: 5, pits: 0 },
                  { driver_code: "LEC", team_color: "#e8002d", position: 2, track_progress: 0.18, status: "RUNNING", compound: "Medium", gap_to_leader_s: 0.8, last_lap_s: 82.5, sector1_s: 27.3, sector2_s: 28.1, sector3_s: 27.1, tyre_wear: 5, pits: 0 },
                ],
              },
              {
                lap: 2,
                weather: "DRY",
                flag: "GREEN",
                cars: [
                  { driver_code: "LEC", team_color: "#e8002d", position: 1, track_progress: 0.4, status: "RUNNING", compound: "Medium", gap_to_leader_s: 0, last_lap_s: 81.2, sector1_s: 26.8, sector2_s: 27.6, sector3_s: 26.8, tyre_wear: 9, pits: 0 },
                  { driver_code: "VER", team_color: "#3671c6", position: 2, track_progress: 0.37, status: "RUNNING", compound: "Medium", gap_to_leader_s: 1.2, last_lap_s: 82.6, sector1_s: 27.2, sector2_s: 28.2, sector3_s: 27.2, tyre_wear: 10, pits: 0 },
                ],
              },
            ],
            race_classification: [
              { position: 1, grid_position: 2, positions_gained: 1, driver_code: "LEC", driver_name: "Charles Leclerc", team_code: "FER", team_color: "#e8002d", total_time_s: 4300, gap_to_leader_s: 0, laps_down: 0, best_lap_s: 81.234, points: 25, fastest_lap: true, rating: 9.2, status: "FINISHED", stints: [] },
              { position: 2, grid_position: 1, positions_gained: -1, driver_code: "VER", driver_name: "Max Verstappen", team_code: "RBR", team_color: "#3671c6", total_time_s: 4390, gap_to_leader_s: 90, laps_down: 1, best_lap_s: 82.1, points: 18, fastest_lap: false, rating: 7.4, status: "FINISHED", stints: [] },
            ],
            pit_stops: [],
            chronicle: null,
            qualifying: null,
          })
        );
      }
      if (url.includes("/simulate-race-async") && opts?.method === "POST") {
        return Promise.resolve(jsonResponse({ job_id: "job-arq-99", status: "queued" }));
      }
      if (url.includes("/jobs/job-arq-99")) {
        return Promise.resolve(jsonResponse({ job_id: "job-arq-99", status: "complete", result: { security_seal: "F1MS-ARQ-OK" } }));
      }
      if (url === "/api/teams/t-fer-pipe") {
        return Promise.resolve(
          jsonResponse({
            id: "t-fer-pipe",
            code: "FER",
            name: "Ferrari",
            budget_usd: 50_000_000,
            cost_cap_spent_usd: 12_000_000,
            car_overall: 86,
            technical_chief: { name: "TC" },
            head_of_aero: { name: "HA" },
            engineering: { engineers_count: 20, atr_hours_remaining: 80, cfd_runs_remaining: 30 },
            car: { front_wing: 86, rear_wing: 86, floor: 86, sidepods: 86, chassis: 86, suspension: 86 },
            power_unit: { supplier_name: "Ferrari", is_works_manufacturer: true, ice: 88, turbo: 87, ers: 86, gearbox: 86, cooling_package: 82, ers_mapping: 82, reliability: 84, wear: { ice: 0, turbo: 0, ers: 0, gearbox: 0 }, units_used: { ice: 1, turbo: 1, ers: 1, gearbox: 1 } },
            pending_upgrades: [
              { id: "up-1", target_category: "CAR", part_name: "floor", kind: "DESIGN", rating_gain: 2.35, new_spec_version: 2, gps_remaining: 2 },
            ],
            dev_logs: [],
          })
        );
      }
      if (url.includes("/strategy/")) {
        return Promise.resolve(jsonResponse({ submitted: true, raw_text: "", strategy: { team_code: "FER", car_plans: {}, raw_orders: [] } }));
      }
      return Promise.resolve(jsonResponse({ id: "gp-fin", practice: [] }));
    });
    vi.stubGlobal("fetch", fetchMock);

    // 1. RaceCenterPage: sector landmarks + PositionChartSVG + event feed filter pills + lapped "+1 Vuelta"
    render(<RaceCenterPage gpId="gp-fin" calendar={[{ id: "gp-fin", round_number: 1, gp_name: "GP de Italia", status: "FINISHED" }]} onChangeGp={() => {}} />);
    expect(await screen.findByText(/Chicane de Rettifilo/i)).toBeInTheDocument();
    expect(screen.getByText(/Evolución de Posiciones Vuelta a Vuelta/i)).toBeInTheDocument();
    expect(screen.getByText("+1 Vuelta")).toBeInTheDocument();

    // Filter events down to Boxes only
    fireEvent.click(screen.getByRole("button", { name: /Boxes/i }));
    expect(screen.getByText(/BOXES: VER entra a montar Hard/i)).toBeInTheDocument();
    expect(screen.queryByText(/LEC supera a VER en Rettifilo/i)).not.toBeInTheDocument();

    // 2. PitWallPage calls lightweight ?include_snapshots=false endpoint
    render(
      <PitWallPage
        gpId="gp-fin"
        calendar={[{ id: "gp-fin", round_number: 1, gp_name: "GP de Italia" }]}
        teams={[{ id: "t-fer-pipe", code: "FER", name: "Ferrari" }]}
        selectedTeamId="t-fer-pipe"
        onChangeGp={() => {}}
        onChangeTeam={() => {}}
      />
    );
    await waitFor(() => {
      expect(fetchMock.mock.calls.some((c) => String(c[0]) === "/api/grand-prix/gp-fin?include_snapshots=false")).toBe(true);
    });

    // 3. ChampionshipDashboard ARQ async mode calls /simulate-race-async
    render(
      <ChampionshipDashboard
        overview={{
          championship: { id: "c-1", name: "Mundial 2026", era: "F1_2024_2026", season_year: 2026, completed_rounds: 0, total_rounds: 1 },
          wdc: [],
          wcc: [],
          calendar: [{ id: "gp-arq", round_number: 1, gp_name: "GP Async", circuit_name: "Monza", laps: 53, is_sprint: false, status: "SCHEDULED" }],
        }}
        user={{ id: "u-1", username: "fia_admin", email: "a@b.c", role: "ADMIN", team_id: null }}
        onSelectGp={() => {}}
        onRefresh={async () => {}}
      />
    );
    fireEvent.change(screen.getByLabelText("Modo de ejecución del GP"), { target: { value: "async" } });
    fireEvent.click(screen.getByText(/Simular GP/i));
    await waitFor(() => {
      expect(fetchMock.mock.calls.some((c) => String(c[0]).includes("/api/grand-prix/gp-arq/simulate-race-async"))).toBe(true);
    });

    // 4. FactoryRDPage displays Pending R&D Pipeline table
    render(
      <FactoryRDPage
        teams={[{ id: "t-fer-pipe", code: "FER", name: "Ferrari" }]}
        selectedTeamId="t-fer-pipe"
        costCapUsd={135_000_000}
        onChangeTeam={() => {}}
        onRefresh={async () => {}}
      />
    );
    expect(await screen.findByText(/Mejoras en Camino en Fábrica/i)).toBeInTheDocument();
    expect(screen.getByText(/Llega en 2 GPs/i)).toBeInTheDocument();
  });
});
