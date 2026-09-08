import { alpha, createTheme } from "@mui/material/styles";

const colors = {
  aegean: "#173A4A",
  aegeanLight: "#28596A",
  marble: "#F5F0E6",
  parchment: "#E8DDC7",
  gold: "#B38A4A",
  terracotta: "#A6543B",
  charcoal: "#252B2D",
  white: "#FFFDF8",
};

const theme = createTheme({
  palette: {
    mode: "light",
    primary: {
      main: colors.aegean,
      light: colors.aegeanLight,
      contrastText: colors.white,
    },
    secondary: {
      main: colors.gold,
      contrastText: colors.charcoal,
    },
    background: {
      default: colors.marble,
      paper: colors.white,
    },
    text: {
      primary: colors.charcoal,
      secondary: "#596164",
    },
    divider: alpha(colors.aegean, 0.14),
    error: {
      main: colors.terracotta,
    },
  },

  typography: {
    fontFamily: '"Source Sans 3", Arial, sans-serif',

    h1: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 700,
      letterSpacing: "0.04em",
    },

    h2: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 700,
    },

    h3: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 600,
    },

    h4: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 600,
    },

    h5: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 600,
    },

    h6: {
      fontFamily: '"Cinzel", Georgia, serif',
      fontWeight: 600,
    },

    button: {
      fontWeight: 700,
      letterSpacing: "0.03em",
      textTransform: "none",
    },
  },

  shape: {
    borderRadius: 14,
  },

  components: {
    MuiCssBaseline: {
      styleOverrides: {
        "*": {
          boxSizing: "border-box",
        },

        html: {
          minHeight: "100%",
          backgroundColor: colors.marble,
        },

        body: {
          minWidth: 320,
          minHeight: "100vh",
          margin: 0,
          backgroundColor: colors.marble,
          backgroundImage: `
            radial-gradient(
              circle at 12% 10%,
              ${alpha(colors.gold, 0.12)} 0,
              transparent 28%
            ),
            radial-gradient(
              circle at 88% 18%,
              ${alpha(colors.aegean, 0.08)} 0,
              transparent 30%
            ),
            linear-gradient(
              135deg,
              ${colors.marble},
              ${colors.white}
            )
          `,
          backgroundAttachment: "fixed",
        },

        "#root": {
          minHeight: "100vh",
        },

        "::selection": {
          color: colors.white,
          backgroundColor: colors.terracotta,
        },
      },
    },

    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },

      styleOverrides: {
        root: {
          minHeight: 44,
          borderRadius: 10,
          paddingLeft: 20,
          paddingRight: 20,
        },

        containedPrimary: {
          backgroundImage: `linear-gradient(
            135deg,
            ${colors.aegean},
            ${colors.aegeanLight}
          )`,

          "&:hover": {
            backgroundImage: `linear-gradient(
              135deg,
              ${colors.aegeanLight},
              ${colors.aegean}
            )`,
          },
        },
      },
    },

    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
      },
    },

    MuiCard: {
      styleOverrides: {
        root: {
          border: `1px solid ${alpha(
            colors.aegean,
            0.12,
          )}`,
          boxShadow: `0 18px 50px ${alpha(
            colors.aegean,
            0.10,
          )}`,
        },
      },
    },

    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: alpha(colors.white, 0.82),

          "&:hover .MuiOutlinedInput-notchedOutline": {
            borderColor: colors.gold,
          },

          "&.Mui-focused .MuiOutlinedInput-notchedOutline": {
            borderColor: colors.aegean,
          },
        },
      },
    },

    MuiSlider: {
      styleOverrides: {
        root: {
          color: colors.terracotta,
        },

        thumb: {
          border: `2px solid ${colors.white}`,
          boxShadow: `0 2px 8px ${alpha(
            colors.charcoal,
            0.25,
          )}`,
        },
      },
    },

    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 650,
        },
      },
    },
  },
});

export { colors };
export default theme;