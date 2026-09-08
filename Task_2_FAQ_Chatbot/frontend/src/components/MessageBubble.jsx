import { useState } from 'react';
import { Alert, Avatar, Box, Chip, IconButton, Stack, Tooltip, Typography } from '@mui/material';
import ContentCopyRounded from '@mui/icons-material/ContentCopyRounded';
import CheckRounded from '@mui/icons-material/CheckRounded';
import AutoAwesomeOutlined from '@mui/icons-material/AutoAwesomeOutlined';

export default function MessageBubble({ message }) {
  const [copyState, setCopyState] = useState('');
  const isUser = message.role === 'user';
  const result = message.result;
  async function copy() {
    try {
      await navigator.clipboard.writeText(message.text);
      setCopyState('copied');
    } catch {
      setCopyState('failed');
    }
  }
  return (
    <Stack direction="row" spacing={1.5} sx={{ mb: 3, justifyContent: isUser ? 'flex-end' : 'flex-start' }}>
      {!isUser && <Avatar sx={{ bgcolor: 'primary.light', color: 'primary.main', width: 34, height: 34 }}><AutoAwesomeOutlined fontSize="small" /></Avatar>}
      <Box sx={{ maxWidth: isUser ? '85%' : '90%', minWidth: 0 }}>
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.7, textAlign: isUser ? 'right' : 'left' }}>
          {isUser ? 'You' : 'FAQ Studio'}
        </Typography>
        <Box sx={{ p: 2.5, bgcolor: isUser ? 'primary.main' : '#f4f7f3', color: isUser ? 'white' : 'text.primary', borderRadius: 3 }}>
          <Typography sx={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere', lineHeight: 1.8 }}>{message.text}</Typography>
          {result && <>
            <Stack direction="row" useFlexGap flexWrap="wrap" spacing={1} sx={{ mt: 2, alignItems: 'center' }}>
              <Chip size="small" label={result.matched ? 'FAQ match' : 'No clear match'} color={result.matched ? 'success' : 'default'} variant="outlined" />
              {result.category && <Chip size="small" label={result.category} variant="outlined" />}
              <Tooltip title="Cosine similarity measures text closeness. It is not confidence or a probability of correctness.">
                <Typography variant="caption" tabIndex={0} color="text.secondary">Similarity: {result.similarity.toFixed(3)}</Typography>
              </Tooltip>
            </Stack>
            {result.matched_question && <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 1.5 }}>Matched question: {result.matched_question}</Typography>}
          </>}
        </Box>
        {!isUser && <Stack direction="row" alignItems="center" spacing={1} sx={{ mt: 0.5 }}>
          <Tooltip title={copyState === 'copied' ? 'Copied' : 'Copy answer'}>
            <IconButton size="small" aria-label="Copy answer" onClick={copy}>
              {copyState === 'copied' ? <CheckRounded fontSize="small" /> : <ContentCopyRounded fontSize="small" />}
            </IconButton>
          </Tooltip>
          <Typography variant="caption" role="status">{copyState === 'copied' ? 'Copied' : ''}</Typography>
          {copyState === 'failed' && <Alert severity="warning">Copy is unavailable. Select and copy the text manually.</Alert>}
        </Stack>}
      </Box>
    </Stack>
  );
}
