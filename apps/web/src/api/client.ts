/** Typed REST + WebSocket API client for F1MS Modern with automatic JWT refresh. */

const TOKEN_KEY = "f1ms_access_token";
const REFRESH_TOKEN_KEY = "f1ms_refresh_token";

export type CommentaryDensity = "BALANCED" | "EXHAUSTIVE";

export interface UserInfo {
  id: string;
  username: string;
  email: string;
  role: "ADMIN" | "MANAGER" | "VIEWER";
  team_id: string | null;
}

export interface CircuitItem {
  id: string;
  slug: string;
  name: string;
  country: string;
  laps: number;
  lap_length_km: number;
  base_lap_time_s: number;
  pit_lane_loss_s: number;
  tyre_abrasion: number;
  overtaking_difficulty: number;
  rain_probability: number;
  sc_probability: number;
  drs_zones: number;
  ideal_setup: Record<string, number>;
  svg_points: [number, number][];
  fia_grade?: string;
  category?: "F1_CURRENT" | "F1_2000_2025" | "GRADE_1_NON_F1" | "OVAL_NA" | string;
  f1_years?: string;
  sector_landmarks?: [string, string, string] | string[];
}

export interface ChampionshipSummary {
  id: string;
  slug: string;
  name: string;
  season_year: number;
  era: string;
  status: string;
  rules: Record<string, any>;
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export function setStoredRefreshToken(token: string | null): void {
  if (token) localStorage.setItem(REFRESH_TOKEN_KEY, token);
  else localStorage.removeItem(REFRESH_TOKEN_KEY);
}

export function setStoredTokens(accessToken: string | null, refreshToken?: string | null): void {
  setStoredToken(accessToken);
  if (refreshToken !== undefined) {
    setStoredRefreshToken(refreshToken);
  }
}

export function clearStoredTokens(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

let inFlightRefresh: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = getStoredRefreshToken();
  if (!refreshToken) return null;

  if (!inFlightRefresh) {
    inFlightRefresh = (async () => {
      try {
        const res = await fetch("/api/auth/refresh", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (!res.ok) {
          clearStoredTokens();
          return null;
        }
        const data = (await res.json()) as { access_token?: string; refresh_token?: string };
        if (!data.access_token) {
          clearStoredTokens();
          return null;
        }
        setStoredTokens(data.access_token, data.refresh_token ?? refreshToken);
        return data.access_token;
      } catch {
        clearStoredTokens();
        return null;
      } finally {
        inFlightRefresh = null;
      }
    })();
  }
  return inFlightRefresh;
}

const NO_REFRESH_PATHS = new Set(["/api/auth/login", "/api/auth/refresh", "/api/auth/setup-admin"]);

async function apiFetch<T = any>(path: string, opts: RequestInit = {}, retried = false): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(opts.headers as Record<string, string> | undefined),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(path, { ...opts, headers });
  if (res.status === 401 && !retried && !NO_REFRESH_PATHS.has(path) && getStoredRefreshToken()) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      return apiFetch<T>(path, opts, true);
    }
  }

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return (await res.json()) as T;
  return (await res.text()) as unknown as T;
}

export const api = {
  // Auth & Setup
  setupStatus: () => apiFetch<{ needs_setup: boolean }>("/api/auth/setup-status"),
  setupAdmin: (username: string, email: string, password: string) =>
    apiFetch<{ access_token: string; refresh_token: string; user: UserInfo }>("/api/auth/setup-admin", {
      method: "POST",
      body: JSON.stringify({ username, email, password }),
    }),
  login: (username: string, password: string) =>
    apiFetch<{ access_token: string; refresh_token: string; user: UserInfo }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  refresh: (refresh_token: string) =>
    apiFetch<{ access_token: string; refresh_token: string }>("/api/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token }),
    }),
  logout: (refresh_token?: string | null) =>
    apiFetch<{ logged_out: boolean }>("/api/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refresh_token || null }),
    }),
  me: () => apiFetch<UserInfo>("/api/auth/me"),
  listUsers: () => apiFetch<UserInfo[]>("/api/auth/users"),
  createUser: (payload: { username: string; email: string; password: string; role: string; team_id: string | null }) =>
    apiFetch<UserInfo>("/api/auth/users", { method: "POST", body: JSON.stringify(payload) }),

  // Circuits & Championships
  listCircuits: () => apiFetch<CircuitItem[]>("/api/circuits"),
  listChampionships: () => apiFetch<ChampionshipSummary[]>("/api/championships"),
  createChampionship: (payload: any) =>
    apiFetch("/api/championships", { method: "POST", body: JSON.stringify(payload) }),
  importSeason: (payload: { season_year: number; name?: string; offline_only: boolean; max_rounds: number }) =>
    apiFetch("/api/championships/import-season", { method: "POST", body: JSON.stringify(payload) }),
  demoSeed: () => apiFetch("/api/championships/demo-seed", { method: "POST" }),
  championshipOverview: (champId: string) => apiFetch<any>(`/api/championships/${champId}/overview`),
  championshipHistory: (champId: string) => apiFetch<any[]>(`/api/championships/${champId}/history`),
  updateRules: (champId: string, payload: any) =>
    apiFetch(`/api/championships/${champId}/rules`, { method: "PUT", body: JSON.stringify(payload) }),
  rolloverSeason: (champId: string, regulation_change_severity: number) =>
    apiFetch(`/api/championships/${champId}/rollover`, {
      method: "POST",
      body: JSON.stringify({ regulation_change_severity }),
    }),

  // Teams, R&D, Pit Crew, PU, Scouting
  listTeams: (champId?: string) =>
    apiFetch<any[]>(champId ? `/api/teams?championship_id=${encodeURIComponent(champId)}` : "/api/teams"),
  getTeam: (teamId: string) => apiFetch<any>(`/api/teams/${teamId}`),
  exportTeamTxt: (teamId: string) => apiFetch<string>(`/api/teams/${teamId}/export-txt`),
  importTeamDryRun: (raw_text: string) =>
    apiFetch("/api/teams/import-txt-dry-run", { method: "POST", body: JSON.stringify({ raw_text }) }),
  importTeamCommit: (championship_id: string, raw_text: string) =>
    apiFetch("/api/teams/import-txt-commit", { method: "POST", body: JSON.stringify({ championship_id, raw_text }) }),
  developPart: (teamId: string, payload: any) =>
    apiFetch(`/api/teams/${teamId}/develop`, { method: "POST", body: JSON.stringify(payload) }),
  trainPitCrew: (teamId: string, focus: string) =>
    apiFetch(`/api/teams/${teamId}/pit-crew/train`, { method: "POST", body: JSON.stringify({ focus }) }),
  installPuUnit: (teamId: string, seat: number, component: string) =>
    apiFetch(`/api/teams/${teamId}/pu/install`, { method: "POST", body: JSON.stringify({ seat, component }) }),
  listScouting: (champId: string, teamId?: string) =>
    apiFetch<any[]>(
      `/api/championships/${champId}/scouting${teamId ? `?team_id=${encodeURIComponent(teamId)}` : ""}`
    ),
  scoutCandidate: (teamId: string, candId: string) =>
    apiFetch(`/api/teams/${teamId}/scouting/scout/${candId}`, { method: "POST" }),
  hireCandidate: (teamId: string, candId: string, target_seat: number) =>
    apiFetch(`/api/teams/${teamId}/scouting/hire/${candId}`, {
      method: "POST",
      body: JSON.stringify({ target_seat }),
    }),

  // Grand Prix & Strategies
  getGrandPrix: (gpId: string, opts?: { includeSnapshots?: boolean }) => {
    const qs = opts?.includeSnapshots === false ? "?include_snapshots=false" : "";
    return apiFetch<any>(`/api/grand-prix/${gpId}${qs}`);
  },
  getStrategy: (gpId: string, teamId: string) => apiFetch<any>(`/api/grand-prix/${gpId}/strategy/${teamId}`),
  saveStrategy: (gpId: string, teamId: string, payload: { strategy?: any; raw_text?: string }) =>
    apiFetch<any>(`/api/grand-prix/${gpId}/strategy/${teamId}`, { method: "PUT", body: JSON.stringify(payload) }),
  validateStrategies: (gpId: string) => apiFetch<any[]>(`/api/grand-prix/${gpId}/strategies/validate`, { method: "POST" }),
  autofixStrategies: (gpId: string) => apiFetch<any>(`/api/grand-prix/${gpId}/strategies/autofix`, { method: "POST" }),
  simulatePractice: (gpId: string) => apiFetch<any>(`/api/grand-prix/${gpId}/simulate-practice`, { method: "POST" }),
  simulateQualifying: (gpId: string) => apiFetch<any>(`/api/grand-prix/${gpId}/simulate-qualifying`, { method: "POST" }),
  simulateRace: (gpId: string, commentary_density: CommentaryDensity = "BALANCED") =>
    apiFetch<any>(`/api/grand-prix/${gpId}/simulate-race`, {
      method: "POST",
      body: JSON.stringify({ commentary_density }),
    }),
  simulateRaceAsync: (gpId: string, commentary_density: CommentaryDensity = "BALANCED") =>
    apiFetch<any>(`/api/grand-prix/${gpId}/simulate-race-async`, {
      method: "POST",
      body: JSON.stringify({ commentary_density }),
    }),
  getSimulationJob: (jobId: string) => apiFetch<any>(`/api/grand-prix/jobs/${encodeURIComponent(jobId)}`),
  exportGpTxt: (gpId: string) => apiFetch<string>(`/api/grand-prix/${gpId}/export-report-txt`),
  verifyIntegrity: (gpId: string) => apiFetch<any>(`/api/grand-prix/${gpId}/verify-integrity`),
  verifyTxt: (gpId: string, txt_report: string) =>
    apiFetch<any>(`/api/grand-prix/${gpId}/verify-txt`, { method: "POST", body: JSON.stringify({ txt_report }) }),
};

export function buildReplayWsUrl(gpId: string, speed: string): string {
  const proto = window.location.protocol === "https:" ? "wss" : "ws";
  return `${proto}://${window.location.host}/ws/grand-prix/${gpId}?speed=${encodeURIComponent(speed)}`;
}
