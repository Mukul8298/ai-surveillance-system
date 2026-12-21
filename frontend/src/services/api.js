// Same-origin requests use Vite's local proxy and Flask's HttpOnly cookie.
export async function api(path, method = "GET", data = {}) {
  const options =
    method === "GET"
      ? {}
      : {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        };
  const response = await fetch("/api" + path, options);
  const result = await response.json().catch(() => null);
  if (response.status === 401) window.dispatchEvent(new Event("signed-out"));
  if (!response.ok || !result)
    throw Error(result?.error || "Cannot reach the local Flask server.");
  return result;
}
