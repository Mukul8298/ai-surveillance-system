import { Menu, Bell, Radio } from "lucide-react";
import { Link } from "react-router-dom";
export default function Navbar({ email, show, pending, running }) {
  return (
    <header>
      <button className="mobile" onClick={show} aria-label="Menu">
        <Menu />
      </button>
      <div className="flex items-center gap-2">
        <Radio size={17} className="text-teal-300" />
        {running ? "Monitoring active" : "Local workspace"}
      </div>
      <Link className="relative ml-auto" aria-label="Open alerts" to="/alerts">
        <Bell size={20} />
        {pending > 0 && <i />}
      </Link>
      <div className="avatar" title={email}>
        {email[0].toUpperCase()}
      </div>
      <div className="hidden sm:block">
        <strong>Administrator</strong>
        <p className="truncate max-w-48">{email}</p>
      </div>
    </header>
  );
}
