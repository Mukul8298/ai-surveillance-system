export default function StatCard({ icon: Icon, title, value, tone }) {
  return (
    <article className="panel row">
      <div>
        <p>{title}</p>
        <strong className="metric">{value}</strong>
      </div>
      <span className={"tile " + tone}>
        <Icon size={22} />
      </span>
    </article>
  );
}
