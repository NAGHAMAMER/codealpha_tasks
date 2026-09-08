import { useEffect, useRef, useState } from 'react';
import { sendQuestion } from '../services/api';

export default function useChat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [failedQuestion, setFailedQuestion] = useState('');
  const activeRequest = useRef(null);

  useEffect(() => () => activeRequest.current?.abort(), []);

  async function send(rawQuestion, retry = false) {
    const question = rawQuestion.trim();
    if (activeRequest.current || !question) return;
    if ([...question].length > 500) {
      setError('Please keep your question within 500 characters.');
      return;
    }
    const controller = new AbortController();
    activeRequest.current = controller;
    setLoading(true);
    setError('');
    setFailedQuestion('');
    if (!retry) setMessages((previous) => [...previous, { id: crypto.randomUUID(), role: 'user', text: question }]);
    const timeout = setTimeout(() => controller.abort('timeout'), 60000);
    try {
      const result = await sendQuestion(question, { signal: controller.signal });
      if (activeRequest.current !== controller) return;
      setMessages((previous) => [...previous, {
        id: crypto.randomUUID(), role: 'assistant', text: result.answer, result,
      }]);
    } catch (cause) {
      if (activeRequest.current !== controller) return;
      setFailedQuestion(question);
      setError(controller.signal.aborted
        ? 'The request timed out. Wait for the backend to finish loading, then retry.'
        : cause.message || 'Something went wrong. Please try again.');
    } finally {
      clearTimeout(timeout);
      if (activeRequest.current === controller) {
        activeRequest.current = null;
        setLoading(false);
      }
    }
  }

  function clearChat() {
    activeRequest.current?.abort();
    activeRequest.current = null;
    setMessages([]);
    setError('');
    setFailedQuestion('');
    setLoading(false);
  }

  return { messages, loading, error, send, clearChat,
    retry: failedQuestion ? () => send(failedQuestion, true) : null };
}
