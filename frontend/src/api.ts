export async function api(path: string, body?: object, method?: string) {
  const [route, query] = path.split("?");
  const csrf = document.cookie
    .split("; ")
    .find((value) => value.startsWith("csrftoken="))
    ?.slice(10);
  const multipart = body instanceof FormData;
  const response = await fetch(
    "/api/v1/" + route + "/" + (query ? "?" + query : ""),
    {
      method: method ?? (body ? "POST" : "GET"),
      headers: {
        ...(!multipart && { "Content-Type": "application/json" }),
        "X-CSRFToken": csrf ?? "",
      },
      body: multipart ? body : body ? JSON.stringify(body) : undefined,
    },
  );
  if (response.status === 204) return null;
  if (!response.headers.get("content-type")?.includes("application/json"))
    throw Error("Request failed. Refresh and try again.");
  const data = await response.json();
  if (!response.ok)
    throw Error(
      Object.entries(data)
        .map(([key, value]) =>
          key === "detail" || !isNaN(Number(key))
            ? value
            : key + ": " + JSON.stringify(value),
        )
        .join(" "),
    );
  return data;
}
