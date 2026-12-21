import { UserRound, Move, Box } from "lucide-react";
import { timestamp } from "../utils/format";
export default function AlertCard({ item }) {
  const Icon = { person: UserRound, motion: Move, object: Box }[
    item.event_type
  ];
  return (
    <div className="alert">
      <span
        className={"tile " + (item.status === "pending" ? "amber" : "mint")}
      >
        <Icon size={17} />
      </span>
      <div>
        <strong>{item.message}</strong>
        <p>{item.camera_name}</p>
        <p>{timestamp(item.created_at)}</p>
      </div>
      {item.status === "pending" && <i />}
    </div>
  );
}
