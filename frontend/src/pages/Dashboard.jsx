import {
  Camera,
  Radio,
  Users,
  Layers3,
  ArrowUpRight,
  Play,
} from "lucide-react";
import { Link } from "react-router-dom";
import { useData } from "../hooks/useData";
import StatCard from "../components/StatCard";
import Activity from "../components/Activity";
import AlertCard from "../components/AlertCard";
import VideoFeed from "../components/VideoFeed";
import LoadingSpinner from "../components/LoadingSpinner";
export default function Dashboard({ stats, status, cameras, current }) {
  const [alerts, error] = useData("/alerts?size=4", 3000);
  const demo = cameras.items.find((c) => c.source === "city.webm");
  return (
    <>
      <div className="row">
        <div>
          <h1>Dashboard</h1>
          <p>
            {new Date().toLocaleDateString(undefined, {
              weekday: "long",
              day: "numeric",
              month: "long",
              year: "numeric",
            })}
          </p>
        </div>
        <Link className="primary" to="/monitor">
          <Play size={16} />
          Live monitoring
        </Link>
      </div>
      <div className="stats">
        <StatCard
          title="Cameras"
          icon={Camera}
          value={stats.cameras}
          tone="blue"
        />
        <StatCard
          title="Active cameras"
          icon={Radio}
          value={stats.active}
          tone="green"
        />
        <StatCard
          title="Visible people"
          icon={Users}
          value={status.people}
          tone="mint"
        />
        <StatCard
          title="Total events"
          icon={Layers3}
          value={stats.events}
          tone="purple"
        />
      </div>
      <div className="split">
        <section className="panel">
          <div className="row mb-4">
            <h2>Camera view</h2>
            <span className={status.running ? "tag green" : "tag"}>
              {status.running ? status.message : "Standby"}
            </span>
          </div>
          {!status.running && demo ? (
            <Link className="feed preview" to="/monitor">
              <span className="source">SAMPLE PREVIEW · {demo.name}</span>
              <span className="play">
                <Play fill="currentColor" size={21} />
              </span>
            </Link>
          ) : (
            <VideoFeed
              key={status.camera_id}
              status={status}
              camera={current}
            />
          )}
        </section>
        <section className="panel">
          <div className="row mb-3">
            <h2>Recent alerts</h2>
            <Link className="action" to="/alerts">
              View all <ArrowUpRight size={16} />
            </Link>
          </div>
          {!alerts || error ? (
            <LoadingSpinner error={error} />
          ) : alerts.total ? (
            alerts.items.map((item) => <AlertCard item={item} key={item.id} />)
          ) : (
            <div className="empty">No alerts yet</div>
          )}
        </section>
        <Activity
          period="hourly"
          title={"Hourly activity · " + stats.today + " events today"}
        />
        <section className="panel">
          <div className="row mb-4">
            <h2>Camera status</h2>
            <Link to="/cameras" className="action">
              Manage
            </Link>
          </div>
          {cameras.items.map((c) => (
            <div key={c.id} className="row line">
              <div>
                <strong>{c.name}</strong>
                <p>
                  {c.source_type === "video" ? "Sample video" : "Local webcam"}
                </p>
              </div>
              <span className={"tag " + (c.status === "active" ? "green" : "")}>
                {c.status}
              </span>
            </div>
          ))}
          {!stats.cameras && <p>No cameras configured</p>}
        </section>
      </div>
    </>
  );
}
