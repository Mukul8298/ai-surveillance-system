import { NavLink } from "react-router-dom";
import {
  ScanEye,
  LayoutGrid,
  Video,
  Bell,
  History,
  ChartColumn,
  Camera,
  Settings,
  LogOut,
  ShieldCheck,
  X,
} from "lucide-react";
export const pages = [
  ["/", "Dashboard", LayoutGrid],
  ["/monitor", "Live monitoring", Video],
  ["/alerts", "Alerts", Bell],
  ["/events", "Event history", History],
  ["/analytics", "Analytics", ChartColumn],
  ["/cameras", "Cameras", Camera],
  ["/settings", "Settings", Settings],
];
export function Brand() {
  return (
    <div className="brand">
      <ScanEye size={31} /> Watchline
    </div>
  );
}
export default function Sidebar({ open, close, logout, pending }) {
  return (
    <>
      {open && (
        <button
          className="veil"
          aria-label="Close navigation"
          onClick={close}
        />
      )}
      <aside className={open ? "open" : ""}>
        <div className="row">
          <Brand />
          <button className="mobile" onClick={close} aria-label="Close">
            <X />
          </button>
        </div>
        <nav>
          {pages.map(([path, title, Icon], i) => (
            <div key={path}>
              {(i === 0 || i === 5) && (
                <small>{i === 0 ? "Workspace" : "System"}</small>
              )}
              <NavLink to={path} onClick={close}>
                <Icon size={19} />
                {title}
                {i === 2 && pending > 0 && <b className="badge">{pending}</b>}
              </NavLink>
            </div>
          ))}
        </nav>
        <div className="mt-auto">
          <div className="privacy">
            <ShieldCheck size={19} />
            Local processing
          </div>
          <button className="logout" onClick={logout}>
            <LogOut size={18} /> Sign out
          </button>
        </div>
      </aside>
    </>
  );
}
