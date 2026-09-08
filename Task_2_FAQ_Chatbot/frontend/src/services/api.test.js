import test from 'node:test';
import assert from 'node:assert/strict';
import { sendQuestion } from './api.js';

const answer = { matched: true, answer: 'AI is a field of computing.', similarity: 0.9, faq_id: 'ai', category: 'AI', matched_question: 'What is AI?' };
test('sends message to the proxy and returns answer', async () => {
  const result = await sendQuestion('What is AI?', { fetcher: async (url, options) => {
    assert.equal(url, '/api/chat');
    assert.deepEqual(JSON.parse(options.body), { message: 'What is AI?' });
    return Response.json(answer);
  } });
  assert.deepEqual(result, answer);
});
test('accepts no-match response', async () => {
  const fallback = { ...answer, matched: false, faq_id: null, category: null, matched_question: null };
  assert.equal((await sendQuestion('pizza', { fetcher: async () => Response.json(fallback) })).matched, false);
});
test('explains network failure', async () => {
  await assert.rejects(sendQuestion('AI', { fetcher: async () => { throw new TypeError('fetch failed'); } }), /8002/);
});
test('handles non-JSON proxy failure', async () => {
  await assert.rejects(sendQuestion('AI', { fetcher: async () => new Response('Bad Gateway', { status: 502 }) }), /unavailable/);
});
test('handles validation errors', async () => {
  await assert.rejects(sendQuestion('AI', { fetcher: async () => Response.json({ detail: [] }, { status: 422 }) }), /valid question/);
});
test('rejects invalid success response', async () => {
  await assert.rejects(sendQuestion('AI', { fetcher: async () => Response.json({ answer: 'broken' }) }), /unexpected/);
});
test('preserves abort', async () => {
  const controller = new AbortController();
  controller.abort();
  await assert.rejects(sendQuestion('AI', { signal: controller.signal, fetcher: async () => { throw controller.signal.reason; } }), { name: 'AbortError' });
});
