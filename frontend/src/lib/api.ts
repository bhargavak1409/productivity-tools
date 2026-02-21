// Always use relative paths — Next.js rewrites proxy /api/* to the gateway server-side.
// This works in both development (localhost) and Docker (internal DNS).
const GATEWAY_URL = "";

export async function apiPost<T>(path: string, body: FormData | object): Promise<T> {
  const isFormData = body instanceof FormData;
  const response = await fetch(`${GATEWAY_URL}${path}`, {
    method: "POST",
    headers: isFormData ? undefined : { "Content-Type": "application/json" },
    body: isFormData ? body : JSON.stringify(body),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: response.statusText }));
    throw new Error(error.detail || error.error || "Request failed");
  }

  return response.json();
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${GATEWAY_URL}${path}`);

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: response.statusText }));
    throw new Error(error.detail || error.error || "Request failed");
  }

  return response.json();
}

export async function apiDelete(path: string): Promise<void> {
  const response = await fetch(`${GATEWAY_URL}${path}`, { method: "DELETE" });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: response.statusText }));
    throw new Error(error.detail || error.error || "Request failed");
  }
}

export function apiStreamPost(
  path: string,
  body: FormData,
  onEvent: (event: { type: string; delta?: string; text?: string; done?: boolean }) => void,
  onError?: (error: Error) => void,
): AbortController {
  const controller = new AbortController();

  fetch(`${GATEWAY_URL}${path}`, {
    method: "POST",
    body,
    signal: controller.signal,
  })
    .then(async (response) => {
      if (!response.ok) throw new Error("Stream request failed");
      const reader = response.body?.getReader();
      if (!reader) throw new Error("No response body");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const event = JSON.parse(line.slice(6));
              onEvent(event);
            } catch {
              // Skip malformed events
            }
          }
        }
      }
    })
    .catch((err) => {
      if (err.name !== "AbortError") {
        onError?.(err);
      }
    });

  return controller;
}
