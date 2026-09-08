export async function sendQuestion(message, { signal, fetcher = fetch } = {}) {
  let response;
  try {
    response = await fetcher('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
      signal,
    });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new Error('Cannot reach the API. Make sure the backend is running on port 8002.');
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : null;
    throw new Error(detail || (response.status === 422
      ? 'Please enter a valid question of up to 500 characters.'
      : 'The search service is unavailable. Check the backend and try again.'));
  }
  if (!data || typeof data.matched !== 'boolean' || typeof data.answer !== 'string'
      || !Number.isFinite(data.similarity) || data.similarity < -1 || data.similarity > 1
      || !['matched_question', 'faq_id', 'category'].every((key) => data[key] === null || typeof data[key] === 'string')) {
    throw new Error('The server returned an unexpected response. Please try again.');
  }
  return data;
}
