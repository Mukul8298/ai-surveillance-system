import { useEffect, useState } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Sidebar, { pages } from "./components/Sidebar";
import Navbar from "./components/Navbar";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import LiveMonitoring from "./pages/LiveMonitoring";
import Alerts from "./pages/Alerts";
import EventHistory from "./pages/EventHistory";
import Analytics from "./pages/Analytics";
import CameraManagement from "./pages/CameraManagement";
import Settings from "./pages/Settings";
import { useData } from "./hooks/useData";
import { api } from "./services/api";
import LoadingSpinner from "./components/LoadingSpinner";

function Workspace({ user, logout }) {
  const [open, toggle] = useState(false),
    [revision, bump] = useState(0);
  const [status, e1] = useData("/monitoring/status", 900, revision);
  const [stats, e2] = useData("/dashboard/stats", 2200, revision);
  const [cameras, e3] = useData("/cameras", 2500, revision);
  const [settings, e4] = useData("/settings", 3000, revision);
  const error = e1 || e2 || e3 || e4;
  const screens = [
    Dashboard,
    LiveMonitoring,
    Alerts,
    EventHistory,
    Analytics,
    CameraManagement,
    Settings,
  ];
  const props = {
    status,
    stats,
    cameras,
    settings,
    current: cameras?.items.find((c) => c.id === status?.camera_id),
    revision,
    refresh: () => bump((n) => n + 1),
  };
  return (
    <>
      <Sidebar
        open={open}
        close={() => toggle(false)}
        logout={logout}
        pending={stats?.pending}
      />
      <div className="workspace">
        <Navbar
          show={() => toggle(true)}
          email={user.email}
          pending={stats?.pending}
          running={status?.running}
        />
        <main className="content stack">
          {error && <p role="alert">{error} Retrying…</p>}
          {!status || !stats || !cameras || !settings ? (
            <LoadingSpinner />
          ) : (
            <Routes>
              {pages.map(([path], i) => {
                const Screen = screens[i];
                return (
                  <Route
                    key={path}
                    path={path}
                    element={<Screen {...props} />}
                  />
                );
              })}
              <Route path="*" element={<Navigate replace to="/" />} />
            </Routes>
          )}
        </main>
      </div>
    </>
  );
}
export default function App() {
  const [user, setUser] = useState(),
    [error, fail] = useState("");
  useEffect(() => {
    const clear = () => setUser(null);
    window.addEventListener("signed-out", clear);
    api("/auth/me")
      .then(setUser)
      .catch((err) => {
        if (err.message !== "Sign in to continue.") fail(err.message);
        clear();
      });
    return () => window.removeEventListener("signed-out", clear);
  }, []);
  async function logout() {
    try {
      await api("/auth/logout", "POST");
      setUser(null);
      window.history.replaceState(null, "", "/");
      window.location.reload();
    } catch (e) {
      alert(e.message);
    }
  }
  if (user === undefined) return <LoadingSpinner />;
  return user ? (
    <Workspace user={user} logout={logout} />
  ) : (
    <Login onLogin={setUser} error={error} />
  );
}
