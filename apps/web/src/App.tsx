import React, { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import {
  Cpu,
  Flag,
  LogOut,
  Search,
  Settings,
  ShieldCheck,
  Sliders,
  Tv,
  Users,
} from "lucide-react";
import {
  api,
  ChampionshipSummary,
  clearStoredTokens,
  getStoredRefreshToken,
  getStoredToken,
  setStoredTokens,
  UserInfo,
} from "./api/client";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { ChampionshipDashboard } from "./pages/ChampionshipDashboard";

const RaceCenterPage = lazy(() =>
  import("./pages/RaceCenterPage").then((m) => ({ default: m.RaceCenterPage }))
);
const PitWallPage = lazy(() =>
  import("./pages/PitWallPage").then((m) => ({ default: m.PitWallPage }))
);
const FactoryRDPage = lazy(() =>
  import("./pages/FactoryRDPage").then((m) => ({ default: m.FactoryRDPage }))
);
const TeamStaffPitPage = lazy(() =>
  import("./pages/TeamStaffPitPage").then((m) => ({ default: m.TeamStaffPitPage }))
);
const ScoutingFinancePage = lazy(() =>
  import("./pages/ScoutingFinancePage").then((m) => ({ default: m.ScoutingFinancePage }))
);
const AdminSuitePage = lazy(() =>
  import("./pages/AdminSuitePage").then((m) => ({ default: m.AdminSuitePage }))
);

type TabId =
  | "championship"
  | "race-center"
  | "pit-wall"
  | "factory"
  | "team-staff"
  | "scouting"
  | "admin";

const VALID_TABS = new Set<TabId>([
  "championship",
  "race-center",
  "pit-wall",
  "factory",
  "team-staff",
  "scouting",
  "admin",
]);

function readInitialUrlState(): { tab: TabId; champ: string | null; gp: string | null } {
  try {
    const params = new URLSearchParams(window.location.search);
    const rawTab = params.get("tab") as TabId | null;
    return {
      tab: rawTab && VALID_TABS.has(rawTab) ? rawTab : "championship",
      champ: params.get("champ"),
      gp: params.get("gp"),
    };
  } catch {
    return { tab: "championship", champ: null, gp: null };
  }
}

export default function App() {
  const initialUrl = useRef(readInitialUrlState());
  const [needsSetup, setNeedsSetup] = useState<boolean | null>(null);
  const [user, setUser] = useState<UserInfo | null>(null);
  const [showLogin, setShowLogin] = useState(false);

  // Auth form state
  const [authUser, setAuthUser] = useState("");
  const [authEmail, setAuthEmail] = useState("");
  const [authPass, setAuthPass] = useState("");
  const [authErr, setAuthErr] = useState<string | null>(null);

  // Domain state
  const [tab, setTab] = useState<TabId>(initialUrl.current.tab);
  const [championships, setChampionships] = useState<ChampionshipSummary[]>([]);
  const [selectedChampId, setSelectedChampId] = useState<string | null>(initialUrl.current.champ);
  const [overview, setOverview] = useState<any>(null);
  const [teams, setTeams] = useState<any[]>([]);
  const [selectedTeamId, setSelectedTeamId] = useState<string | null>(null);
  const [selectedGpId, setSelectedGpId] = useState<string | null>(initialUrl.current.gp);

  const selectedChampRef = useRef<string | null>(initialUrl.current.champ);
  selectedChampRef.current = selectedChampId;

  const loadChampionshipData = useCallback(async (champId: string) => {
    const [ov, tlist] = await Promise.all([api.championshipOverview(champId), api.listTeams(champId)]);
    setOverview(ov);
    setTeams(tlist);
    setSelectedTeamId((prev) => (prev && tlist.some((t) => t.id === prev) ? prev : tlist[0]?.id || null));
    setSelectedGpId((prev) =>
      prev && ov.calendar.some((g: any) => g.id === prev) ? prev : ov.calendar[0]?.id || null
    );
  }, []);

  const bootstrap = useCallback(async () => {
    try {
      const st = await api.setupStatus();
      setNeedsSetup(st.needs_setup);
      if (st.needs_setup) return;

      if (getStoredToken() || getStoredRefreshToken()) {
        try {
          setUser(await api.me());
        } catch {
          clearStoredTokens();
          setUser(null);
        }
      }

      const champs = await api.listChampionships();
      setChampionships(champs);
      if (champs.length > 0) {
        const wanted = selectedChampRef.current;
        const cid = wanted && champs.some((c) => c.id === wanted) ? wanted : champs[0].id;
        setSelectedChampId(cid);
        await loadChampionshipData(cid);
      }
    } catch {
      setNeedsSetup(false);
    }
  }, [loadChampionshipData]);

  useEffect(() => {
    bootstrap();
  }, [bootstrap]);

  // Keep shareable URL search params synchronized without adding browser history noise
  useEffect(() => {
    if (needsSetup !== false) return;
    try {
      const params = new URLSearchParams();
      if (tab !== "championship") params.set("tab", tab);
      if (selectedChampId) params.set("champ", selectedChampId);
      if (selectedGpId) params.set("gp", selectedGpId);
      const qs = params.toString();
      const nextUrl = `${window.location.pathname}${qs ? `?${qs}` : ""}`;
      if (`${window.location.pathname}${window.location.search}` !== nextUrl) {
        window.history.replaceState(null, "", nextUrl);
      }
    } catch {
      // Ignore history restrictions in sandboxed environments
    }
  }, [needsSetup, tab, selectedChampId, selectedGpId]);

  async function handleSetupAdmin(e: React.FormEvent) {
    e.preventDefault();
    setAuthErr(null);
    try {
      const res = await api.setupAdmin(authUser, authEmail, authPass);
      setStoredTokens(res.access_token, res.refresh_token);
      setUser(res.user);
      setNeedsSetup(false);
      await bootstrap();
    } catch (ex: any) {
      setAuthErr(ex.message);
    }
  }

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setAuthErr(null);
    try {
      const res = await api.login(authUser, authPass);
      setStoredTokens(res.access_token, res.refresh_token);
      setUser(res.user);
      setShowLogin(false);
      if (res.user.team_id) setSelectedTeamId(res.user.team_id);
    } catch (ex: any) {
      setAuthErr(ex.message);
    }
  }

  function handleLogout() {
    const rt = getStoredRefreshToken();
    if (rt) {
      api.logout(rt).catch(() => {});
    }
    clearStoredTokens();
    setUser(null);
  }

  if (needsSetup === null) {
    return (
      <div className="auth-center">
        <div className="auth-card" style={{ textAlign: "center" }}>
          <h2>F1MS Modern</h2>
          <p style={{ color: "var(--text-muted)" }}>Conectando con la telemetría del servidor...</p>
        </div>
      </div>
    );
  }

  if (needsSetup) {
    return (
      <div className="auth-center">
        <form className="auth-card" onSubmit={handleSetupAdmin}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 10 }}>
            <ShieldCheck color="#e10600" />
            <span className="badge badge-red">/setup-admin · Bloqueo Permanente 404</span>
          </div>
          <h2 style={{ margin: "0 0 6px" }}>Primer Arranque — F1MS Modern</h2>
          <p style={{ color: "var(--text-muted)", fontSize: "0.85rem", marginTop: 0 }}>
            Crea la cuenta principal de Administrador (FIA Director). Tras el alta, esta ruta quedará bloqueada con HTTP 404 para siempre.
          </p>
          {authErr && <div className="alert alert-error" role="alert">{authErr}</div>}
          <div className="form-field">
            <label>Usuario Administrador</label>
            <input required minLength={3} value={authUser} onChange={(e) => setAuthUser(e.target.value)} placeholder="fia_admin" />
          </div>
          <div className="form-field">
            <label>Email</label>
            <input required type="email" value={authEmail} onChange={(e) => setAuthEmail(e.target.value)} placeholder="admin@f1ms.local" />
          </div>
          <div className="form-field">
            <label>Contraseña (mínimo 8 caracteres)</label>
            <input required type="password" minLength={8} value={authPass} onChange={(e) => setAuthPass(e.target.value)} />
          </div>
          <button type="submit" className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }}>
            Crear Cuenta ADMIN y Entrar
          </button>
        </form>
      </div>
    );
  }

  const calendar = overview?.calendar || [];
  const costCapUsd = overview?.championship?.rules?.cost_cap_usd || 135_000_000;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-header">
          <div className="brand-stripe" />
          <div>
            <div className="brand-title">F1MS Modern</div>
            <div className="brand-sub">Formula 1 Telemetry & Sim</div>
          </div>
        </div>

        <div className="nav-group-label">Competición</div>
        <button
          className={`nav-btn ${tab === "championship" ? "active" : ""}`}
          aria-current={tab === "championship" ? "page" : undefined}
          onClick={() => setTab("championship")}
        >
          <Flag size={16} /> Mundial (WDC / WCC)
        </button>
        <button
          className={`nav-btn ${tab === "race-center" ? "active" : ""}`}
          aria-current={tab === "race-center" ? "page" : undefined}
          onClick={() => setTab("race-center")}
        >
          <Tv size={16} /> Race Center 2D
        </button>

        <div className="nav-group-label">Gestión de Escudería</div>
        <button
          className={`nav-btn ${tab === "pit-wall" ? "active" : ""}`}
          aria-current={tab === "pit-wall" ? "page" : undefined}
          onClick={() => setTab("pit-wall")}
        >
          <Sliders size={16} /> Muro de Boxes (*str.txt)
        </button>
        <button
          className={`nav-btn ${tab === "factory" ? "active" : ""}`}
          aria-current={tab === "factory" ? "page" : undefined}
          onClick={() => setTab("factory")}
        >
          <Cpu size={16} /> Fábrica & I+D (UP)
        </button>
        <button
          className={`nav-btn ${tab === "team-staff" ? "active" : ""}`}
          aria-current={tab === "team-staff" ? "page" : undefined}
          onClick={() => setTab("team-staff")}
        >
          <Users size={16} /> Escudería, Staff & Boxes
        </button>
        <button
          className={`nav-btn ${tab === "scouting" ? "active" : ""}`}
          aria-current={tab === "scouting" ? "page" : undefined}
          onClick={() => setTab("scouting")}
        >
          <Search size={16} /> Perfilado & Finanzas
        </button>

        {user?.role === "ADMIN" && (
          <>
            <div className="nav-group-label">Dirección FIA (ADMIN)</div>
            <button
              className={`nav-btn ${tab === "admin" ? "active" : ""}`}
              aria-current={tab === "admin" ? "page" : undefined}
              onClick={() => setTab("admin")}
            >
              <Settings size={16} /> Admin · Temporada & Circuitos
            </button>
          </>
        )}

        <div style={{ marginTop: "auto", paddingTop: 14, borderTop: "1px solid var(--border)" }}>
          {user ? (
            <div style={{ display: "grid", gap: 8 }}>
              <div style={{ fontSize: "0.8rem" }}>
                <strong>{user.username}</strong>{" "}
                <span className="badge badge-red">{user.role}</span>
              </div>
              <button className="btn btn-sm" onClick={handleLogout}>
                <LogOut size={13} /> Cerrar Sesión
              </button>
            </div>
          ) : (
            <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }} onClick={() => setShowLogin(true)}>
              Iniciar Sesión
            </button>
          )}
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
            <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>Campeonato activo:</span>
            <select
              value={selectedChampId || ""}
              onChange={async (e) => {
                setSelectedChampId(e.target.value);
                await loadChampionshipData(e.target.value);
              }}
            >
              {championships.length === 0 && <option value="">Sin campeonatos</option>}
              {championships.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} ({c.season_year} · {c.era})
                </option>
              ))}
            </select>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <span className="badge badge-cyan">Motor Determinista F1</span>
            <span className="badge badge-amber">Sello HMAC-SHA256</span>
          </div>
        </header>

        {showLogin && !user && (
          <form className="card" style={{ maxWidth: 420 }} onSubmit={handleLogin}>
            <h3 className="card-title" style={{ marginBottom: 10 }}>Acceso al Paddock</h3>
            {authErr && <div className="alert alert-error" role="alert">{authErr}</div>}
            <div className="form-field">
              <label>Usuario o Email</label>
              <input required value={authUser} onChange={(e) => setAuthUser(e.target.value)} />
            </div>
            <div className="form-field">
              <label>Contraseña</label>
              <input required type="password" value={authPass} onChange={(e) => setAuthPass(e.target.value)} />
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <button type="submit" className="btn btn-primary">Entrar</button>
              <button type="button" className="btn" onClick={() => setShowLogin(false)}>Cancelar</button>
            </div>
          </form>
        )}

        <ErrorBoundary>
          <Suspense
            fallback={
              <div className="card" style={{ color: "var(--text-muted)" }}>
                Cargando módulo de telemetría...
              </div>
            }
          >
            {tab === "championship" && (
              <ChampionshipDashboard
                overview={overview}
                user={user}
                onSelectGp={(gpId, targetTab) => {
                  setSelectedGpId(gpId);
                  setTab(targetTab);
                }}
                onRefresh={async () => {
                  if (selectedChampId) await loadChampionshipData(selectedChampId);
                }}
              />
            )}

            {tab === "race-center" && (
              <RaceCenterPage gpId={selectedGpId} calendar={calendar} onChangeGp={setSelectedGpId} />
            )}

            {tab === "pit-wall" && (
              <PitWallPage
                gpId={selectedGpId}
                calendar={calendar}
                teams={teams}
                selectedTeamId={selectedTeamId}
                onChangeGp={setSelectedGpId}
                onChangeTeam={setSelectedTeamId}
              />
            )}

            {tab === "factory" && (
              <FactoryRDPage
                teams={teams}
                selectedTeamId={selectedTeamId}
                costCapUsd={costCapUsd}
                onChangeTeam={setSelectedTeamId}
                onRefresh={async () => {
                  if (selectedChampId) await loadChampionshipData(selectedChampId);
                }}
              />
            )}

            {tab === "team-staff" && (
              <TeamStaffPitPage teams={teams} selectedTeamId={selectedTeamId} onChangeTeam={setSelectedTeamId} />
            )}

            {tab === "scouting" && (
              <ScoutingFinancePage
                champId={selectedChampId}
                teams={teams}
                selectedTeamId={selectedTeamId}
                user={user}
                onChangeTeam={setSelectedTeamId}
                onRefresh={async () => {
                  if (selectedChampId) await loadChampionshipData(selectedChampId);
                }}
              />
            )}

            {tab === "admin" && user?.role === "ADMIN" && (
              <AdminSuitePage
                champId={selectedChampId}
                championship={overview?.championship || null}
                calendar={calendar}
                teams={teams}
                onCreatedChampionship={async (newId) => {
                  const champs = await api.listChampionships();
                  setChampionships(champs);
                  setSelectedChampId(newId);
                  await loadChampionshipData(newId);
                  setTab("championship");
                }}
                onRefresh={async () => {
                  if (selectedChampId) await loadChampionshipData(selectedChampId);
                }}
              />
            )}
          </Suspense>
        </ErrorBoundary>
      </main>
    </div>
  );
}
