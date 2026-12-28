const API_BASE = import.meta.env.VITE_API_URL || '';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const err = await response.json();
      if (err?.detail) {
        message = typeof err.detail === 'string' ? err.detail : JSON.stringify(err.detail);
      }
    } catch {
      message = `Request failed (${response.status})`;
    }
    throw new Error(message);
  }

  return response.json();
}

export function checkHealth() {
  return request('/api/health');
}

export function cleanText(text) {
  return request('/api/clean', {
    method: 'POST',
    body: JSON.stringify({ text }),
  });
}

export function chunkAndVectorize(payload) {
  return request('/api/chunk-vectorize', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function searchVectors(payload) {
  return request('/api/search', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
