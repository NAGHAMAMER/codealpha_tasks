import { Box, Chip, Divider, Paper, Stack, Typography } from '@mui/material';
import HubOutlined from '@mui/icons-material/HubOutlined';

const topics = ['AI foundations', 'Python', 'Machine learning', 'Deep learning', 'NLP & retrieval', 'APIs & development'];

export default function KnowledgeSidebar() {
  return (
    <Paper variant="outlined" sx={{ p: 3, bgcolor: '#eef2eb', height: 'fit-content' }}>
      <HubOutlined color="primary" sx={{ mb: 2, fontSize: 30 }} />
      <Typography variant="overline" display="block" color="text.secondary">THE KNOWLEDGE BASE</Typography>
      <Typography variant="h5" sx={{ mb: 1 }}>Small collection.<br />Useful foundations.</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.8 }}>Curated answers to common questions in AI and programming.</Typography>
      <Divider sx={{ my: 3 }} />
      <Stack spacing={1.5}>{topics.map((topic, index) => (
        <Stack key={topic} direction="row" spacing={1.5} alignItems="center">
          <Typography variant="caption" color="primary" fontWeight={700}>{String(index + 1).padStart(2, '0')}</Typography>
          <Typography variant="body2">{topic}</Typography>
        </Stack>
      ))}</Stack>
      <Divider sx={{ my: 3 }} />
      <Chip label="Retrieval, not generation" size="small" variant="outlined" sx={{ mb: 1.5 }} />
      <Box component="p" sx={{ m: 0, fontSize: 13, color: 'text.secondary', lineHeight: 1.8 }}>
        Answers come from stored FAQs. Each question is searched independently; previous messages do not provide context. Please ask complete questions in English.
      </Box>
    </Paper>
  );
}
