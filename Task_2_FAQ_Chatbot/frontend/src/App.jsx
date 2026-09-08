import { useEffect, useRef } from 'react';
import { Alert, Box, Button, Chip, CircularProgress, Container, Paper, Stack, Typography } from '@mui/material';
import ForumOutlined from '@mui/icons-material/ForumOutlined';
import RestartAltRounded from '@mui/icons-material/RestartAltRounded';
import useChat from './hooks/useChat';
import WelcomePanel from './components/WelcomePanel';
import MessageBubble from './components/MessageBubble';
import ChatComposer from './components/ChatComposer';
import KnowledgeSidebar from './components/KnowledgeSidebar';

export default function App() {
  const { messages, loading, error, send, clearChat, retry } = useChat();
  const conversation = useRef(null);
  useEffect(() => {
    if (conversation.current) conversation.current.scrollTop = conversation.current.scrollHeight;
  }, [messages, loading, error]);

  return (
    <Container maxWidth="lg" sx={{ py: { xs: 2, md: 4 } }}>
      <Stack component="header" direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 4 }}>
        <Stack direction="row" spacing={1.5} alignItems="center">
          <Box sx={{ display: 'flex', p: 1.3, bgcolor: 'primary.main', color: 'white', borderRadius: 3 }}><ForumOutlined /></Box>
          <Box><Typography variant="h5" component="h1">FAQ Studio</Typography><Typography variant="caption" color="text.secondary">CodeAlpha · AI internship project</Typography></Box>
        </Stack>
        <Chip label="Local knowledge search" variant="outlined" sx={{ display: { xs: 'none', sm: 'flex' } }} />
      </Stack>
      <Box component="main" sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '280px minmax(0, 1fr)' }, gap: 3 }}>
        <Box component="aside" sx={{ display: { xs: 'none', md: 'block' } }}><KnowledgeSidebar /></Box>
        <Paper variant="outlined" sx={{ overflow: 'hidden', display: 'flex', flexDirection: 'column', minWidth: 0 }}>
          <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ p: 2.5, borderBottom: '1px solid', borderColor: 'divider' }}>
            <Box><Typography fontWeight={700}>Your learning space</Typography><Typography variant="caption" color="text.secondary">English questions · FAQ-based answers</Typography></Box>
            <Button size="small" startIcon={<RestartAltRounded />} onClick={clearChat} disabled={!messages.length && !error}>New chat</Button>
          </Stack>
          <Box ref={conversation} role="log" aria-label="Conversation" aria-live="polite" aria-relevant="additions" aria-busy={loading}
            sx={{ px: { xs: 2, md: 4 }, py: 3, height: { xs: '55vh', md: 530 }, minHeight: 300, overflowY: 'auto' }}>
            {messages.length === 0 && <WelcomePanel onSelect={send} disabled={loading} />}
            {messages.map((message) => <MessageBubble key={message.id} message={message} />)}
            {loading && <Stack direction="row" spacing={1.5} alignItems="center" role="status"><CircularProgress size={18} /><Typography variant="body2" color="text.secondary">Searching the knowledge base…</Typography></Stack>}
            {error && <Alert severity="error" sx={{ mt: 2 }} action={retry && <Button color="inherit" size="small" onClick={retry} disabled={loading}>Retry</Button>}>{error}</Alert>}
          </Box>
          <ChatComposer onSend={send} loading={loading} />
        </Paper>
      </Box>
      <Typography component="footer" variant="caption" color="text.secondary" sx={{ display: 'block', textAlign: 'center', mt: 3 }}>
        Stored answers, not generated advice. Ask complete questions. Chat history stays in this tab and clears on refresh.
      </Typography>
    </Container>
  );
}
