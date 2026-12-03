export async function api(path, token, { method = 'GET', body, signal } = {}) {
  const headers = { Accept: 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  let response;
  try {
    response = await fetch(`/api/${path}`, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body), signal,
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Could not reach LearnHub. Try again.');
  }
  if (response.status === 204) return undefined;
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = result?.detail;
    const description = Array.isArray(detail)
      ? detail.map(issue => `${issue.loc.at(-1).replaceAll('_', ' ')}: ${issue.msg}`).join(' ')
      : detail;
    const error = new Error(description || 'This service is temporarily unavailable.');
    error.status = response.status;
    throw error;
  }
  return result;
}
