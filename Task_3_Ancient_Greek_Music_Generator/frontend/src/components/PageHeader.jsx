import AutoAwesomeRoundedIcon from "@mui/icons-material/AutoAwesomeRounded";
import MusicNoteRoundedIcon from "@mui/icons-material/MusicNoteRounded";
import {
  Box,
  Chip,
  Container,
  Stack,
  Typography,
} from "@mui/material";

import { colors } from "../theme";
import GreekPattern from "./GreekPattern";


function PageHeader() {
  return (
   <Box
  component="header"
  sx={{
    color: colors.white,
    bgcolor: colors.aegean,
    backgroundImage: `
      linear-gradient(
        90deg,
        rgba(16, 42, 54, 0.96) 0%,
        rgba(16, 42, 54, 0.82) 38%,
        rgba(16, 42, 54, 0.30) 70%,
        rgba(16, 42, 54, 0.12) 100%
      ),
     url("/images/echoes-of-hellas-hero.png")
    `,
    backgroundSize: "cover",
    backgroundPosition: "center right",
    backgroundRepeat: "no-repeat",
  }}
>
      <GreekPattern opacity={0.9} />

      <Container
        maxWidth="lg"
        sx={{
          py: {
            xs: 5,
            md: 7,
          },
        }}
      >
        <Stack
          direction={{
            xs: "column",
            md: "row",
          }}
          spacing={4}
          alignItems={{
            xs: "flex-start",
            md: "center",
          }}
          justifyContent="space-between"
        >
          <Box sx={{ maxWidth: 720 }}>
            <Stack
              direction="row"
              spacing={1.5}
              alignItems="center"
              sx={{ mb: 2 }}
            >
              <MusicNoteRoundedIcon
                sx={{
                  color: colors.gold,
                  fontSize: 34,
                }}
              />

              <Typography
                variant="overline"
                sx={{
                  color: colors.parchment,
                  letterSpacing: "0.18em",
                  fontWeight: 700,
                }}
              >
                AI Music Generation
              </Typography>
            </Stack>

            <Typography
              component="h1"
              variant="h2"
              sx={{
                color: colors.white,
                fontSize: {
                  xs: "2.2rem",
                  sm: "3rem",
                  md: "3.7rem",
                },
                lineHeight: 1.08,
              }}
            >
              Echoes of Hellas
            </Typography>

            <Typography
              sx={{
                mt: 2,
                maxWidth: 670,
                color: colors.parchment,
                fontSize: {
                  xs: "1rem",
                  md: "1.12rem",
                },
                lineHeight: 1.75,
              }}
            >
              Generate original MIDI melodies inspired by
              historical Greek musical transcriptions and
              supporting Aegean folk traditions.
            </Typography>
          </Box>

          <Chip
            icon={<AutoAwesomeRoundedIcon />}
            label="Historically fine-tuned LSTM"
            sx={{
              color: colors.white,
              bgcolor: "rgba(255, 255, 255, 0.10)",
              border: `1px solid ${colors.gold}`,
              px: 1,
              py: 2.5,

              "& .MuiChip-icon": {
                color: colors.gold,
              },
            }}
          />
        </Stack>
      </Container>

      <GreekPattern opacity={0.7} />
    </Box>
  );
}

export default PageHeader;