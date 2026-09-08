import { Box, ButtonBase, Stack, Typography } from '@mui/material';
import ArrowOutwardRounded from '@mui/icons-material/ArrowOutwardRounded';
import AutoAwesomeOutlined from '@mui/icons-material/AutoAwesomeOutlined';
import { suggestions } from '../data/suggestions';

export default function WelcomePanel({ onSelect, disabled }) {
  return (
    <Box sx={{ py: { xs: 3, md: 5 }, maxWidth: 640, mx: 'auto' }}>
      <Box sx={{ display: 'inline-flex', p: 1.7, borderRadius: 3, bgcolor: 'primary.light', mb: 3 }}>
        <AutoAwesomeOutlined color="primary" />
      </Box>
      <Typography variant="h3" component="h2" sx={{ fontSize: { xs: 30, md: 40 }, mb: 1.5 }}>
        A little curiosity.<br />A clearer answer.
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 4, maxWidth: 450 }}>
        Explore AI and programming, one question at a time. Start with a suggestion or ask your own.
      </Typography>
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 1.5 }}>
        {suggestions.map(({ topic, question }) => (
          <ButtonBase key={question} disabled={disabled} onClick={() => onSelect(question)}
            sx={{ textAlign: 'left', p: 2.5, border: '1px solid', borderColor: 'divider', borderRadius: 3,
              justifyContent: 'space-between', gap: 2, '&:hover': { bgcolor: '#f3f8f4', borderColor: 'primary.main' },
              '&.Mui-focusVisible': { outline: '2px solid #176b59' } }}>
            <Stack spacing={0.8}>
              <Typography variant="caption" color="text.secondary">{topic}</Typography>
              <Typography variant="body2" fontWeight={650}>{question}</Typography>
            </Stack>
            <ArrowOutwardRounded fontSize="small" color="primary" />
          </ButtonBase>
        ))}
      </Box>
    </Box>
  );
}
