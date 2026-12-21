import { LoaderCircle } from "lucide-react";
export default function LoadingSpinner({ error }) {
  return error ? (
    <p role="alert">{error}</p>
  ) : (
    <div className="empty">
      <LoaderCircle className="animate-spin" /> Loading…
    </div>
  );
}
