import Activity from "../components/Activity";
export default function Analytics() {
  return (
    <>
      <h1>Analytics</h1>
      <p>Recorded events in local time. Weekly totals start on Monday.</p>
      <div className="two">
        {Object.entries({
          hourly: "Hourly activity today",
          daily: "Daily detections · 7 days",
          weekly: "Weekly activity · 8 weeks",
          objects: "Object categories · all history",
          types: "Event types · all history",
        }).map(([period, title]) => (
          <Activity key={period} period={period} title={title} />
        ))}
      </div>
    </>
  );
}
