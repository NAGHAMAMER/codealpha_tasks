import { useState } from 'react';
import { Box, Button, Stack, TextField, Typography } from '@mui/material';
import SendRounded from '@mui/icons-material/SendRounded';

export default function ChatComposer({ onSend, loading }) {
  const [draft, setDraft] = useState('');
  const count = [...draft].length;
  const valid = Boolean(draft.trim()) && count <= 500;
  function submit(event) {
    event.preventDefault();
    if (!valid || loading) return;
    onSend(draft);
    setDraft('');
  }
  return (
    <Box component="form" onSubmit={submit} sx={{ p: { xs: 2, md: 3 }, borderTop: '1px solid', borderColor: 'divider' }}>
      <Stack direction="row" spacing={1.5} alignItems="flex-end">
        <TextField fullWidth multiline minRows={1} maxRows={4} label="Your question" placeholder="Ask about AI, Python, or machine learning…"
          value={draft} disabled={loading} onChange={(event) => setDraft(event.target.value)}
          error={count > 500} helperText={count > 500 ? 'Please use 500 characters or fewer.' : undefined}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) submit(event);
          }} />
        <Button type="submit" variant="contained" disabled={!valid || loading} aria-label="Send question"
          sx={{ height: 56, minWidth: { xs: 56, sm: 110 } }}>
          <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' }, mr: { sm: 1 } }}>Send</Box><SendRounded fontSize="small" />
        </Button>
      </Stack>
      <Stack direction="row" justifyContent="space-between" sx={{ mt: 1 }}>
        <Typography variant="caption" color="text.secondary">Enter to send · Shift + Enter for a new line</Typography>
        <Typography variant="caption" color={count > 500 ? 'error' : 'text.secondary'}>{count}/500</Typography>
      </Stack>
    </Box>
  );
}
