import { createTheme } from '@mui/material/styles';

export default createTheme({
  palette: {
    primary: { main: '#176b59', dark: '#114e42', light: '#e7f2ed' },
    secondary: { main: '#ab6e36' },
    background: { default: '#f5f5f0', paper: '#ffffff' },
    text: { primary: '#203b34', secondary: '#697b74' },
    divider: '#e1e8e1',
  },
  shape: { borderRadius: 16 },
  typography: {
    fontFamily: '"Segoe UI", Arial, sans-serif',
    h3: { fontWeight: 750, letterSpacing: '-1.5px' },
    h5: { fontWeight: 700, letterSpacing: '-0.5px' },
    button: { textTransform: 'none', fontWeight: 650 },
  },
  components: {
    MuiButton: { defaultProps: { disableElevation: true } },
    MuiPaper: { defaultProps: { elevation: 0 } },
    MuiCssBaseline: { styleOverrides: { body: { minWidth: 320 }, '*': { boxSizing: 'border-box' } } },
  },
});
