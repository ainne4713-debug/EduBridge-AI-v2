export const base = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8136";
export function studentFetch(url: string, init: RequestInit = {}) {
  const target = new URL(url, location.href);
  if (target.origin !== new URL(base || "/", location.href).origin)
    throw Error("API 網址錯誤");
  let token = localStorage.getItem("bridge.v2");
  if (!token) {
    token = Array.from(crypto.getRandomValues(new Uint8Array(32)), (x) =>
      x.toString(16).padStart(2, "0"),
    ).join("");
    localStorage.setItem("bridge.v2", token);
  }
  const headers = new Headers(init.headers);
  headers.set("X-Student", token);
  return fetch(url, { ...init, headers, redirect: "error" });
}
export async function post(path: string, body: object, signal?: AbortSignal) {
  const r = await studentFetch(base + "/api/studio/" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  if (!r.ok) throw Error("請檢查輸入或稍後重試");
  return r.json();
}
