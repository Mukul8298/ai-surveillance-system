import { useState } from "react";
import { Eye, EyeOff, ArrowRight, ShieldCheck } from "lucide-react";
import { Brand } from "../components/Sidebar";
import { api } from "../services/api";
export default function Login({ onLogin, error = "" }) {
  const [show, toggle] = useState(false),
    [busy, set] = useState(false),
    [message, fail] = useState(error);
  async function submit(e) {
    e.preventDefault();
    set(true);
    try {
      onLogin(
        await api(
          "/auth/login",
          "POST",
          Object.fromEntries(new FormData(e.target)),
        ),
      );
    } catch (err) {
      fail(err.message);
      set(false);
    }
  }
  return (
    <main className="login">
      <form onSubmit={submit} className="panel stack">
        <Brand />
        <div>
          <h1>Welcome back</h1>
          <p>Sign in to your monitoring workspace.</p>
        </div>
        <label>
          Email address
          <input
            required
            name="email"
            type="email"
            autoComplete="username"
            placeholder="admin@example.com"
          />
        </label>
        <label>
          Password
          <div className="relative">
            <input
              required
              name="password"
              className="pr-12"
              type={show ? "text" : "password"}
              autoComplete="current-password"
              placeholder="Enter password"
            />
            <button
              type="button"
              aria-label={show ? "Hide password" : "Show password"}
              className="absolute right-3 top-3"
              onClick={() => toggle(!show)}
            >
              {show ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </label>
        {message && <p role="alert">{message}</p>}
        <button disabled={busy} className="primary">
          {busy ? "Signing in…" : "Sign in"} <ArrowRight size={18} />
        </button>
        <p className="flex items-center gap-2 justify-center">
          <ShieldCheck size={16} /> Local access only
        </p>
      </form>
    </main>
  );
}
