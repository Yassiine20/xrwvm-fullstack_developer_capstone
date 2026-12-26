import { useEffect, useState } from "react";

export async function api(path, body) {
  const token = document.cookie.split("; ").find(item => item.startsWith("csrftoken="));
  const response = await fetch("/djangoapp/" + path, body ? {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": token?.split("=")[1] || "" },
    body: JSON.stringify(body),
  } : {});
  const data = await response.json().catch(() => null);
  if (!response.ok || !data) throw new Error(data?.error || "Request failed. Refresh the page and try again.");
  return data;
}

export function useResource(path) {
  const [result, setResult] = useState({});
  useEffect(() => {
    let active = true;
    if (!path) return;
    api(path).then(data => {
      if (active) setResult({ path, data });
    }).catch(error => {
      if (active) setResult({ path, error: error.message });
    });
    return () => { active = false; };
  }, [path]);
  return result.path === path ? result : {};
}

export function useSubmission(path, destination) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event, extra = {}) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const fields = Object.fromEntries(new FormData(event.currentTarget));
      await api(path, { ...fields, ...extra });
      window.location.assign(destination);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }
  return { submit, busy, error };
}
