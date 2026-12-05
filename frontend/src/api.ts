export async function api(path: string, body?: object) {
  const csrf = document.cookie.split("; ").find(value => value.startsWith("csrftoken="))?.slice(10);
  const response = await fetch("/api/v1/" + path + "/", {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf ?? "" },
    body: body ? JSON.stringify(body) : undefined
  });
  if (response.status === 204) return null;
  if (!response.headers.get("content-type")?.includes("application/json")) throw Error("Request failed. Refresh and try again.");
  const data = await response.json();
  if (!response.ok) throw Error(Object.values(data).flat().join(" "));
  return data;
}
