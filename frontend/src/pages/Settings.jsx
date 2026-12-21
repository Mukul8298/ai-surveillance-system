import Preferences from "../components/Preferences";
import { Link } from "react-router-dom";
export default function Settings({ settings, stats }) {
  return (
    <>
      <h1>Settings</h1>
      <div className="two">
        <Preferences full settings={settings} />
        <section className="panel stack">
          <h2>Local storage</h2>
          <strong>{stats.events} saved events</strong>
          <p>
            SQLite stores metadata and linked alerts. Export or delete
            individual events in Event history. Reducing retention removes older
            records immediately.
          </p>
          <Link to="/events" className="action">
            Manage stored events →
          </Link>
          <h2>Motion sensitivity</h2>
          <p>
            Lower minimum area to detect smaller changes. Lighting shifts can
            also trigger motion.
          </p>
        </section>
      </div>
    </>
  );
}
