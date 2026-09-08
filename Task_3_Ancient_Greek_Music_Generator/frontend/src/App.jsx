import { useState } from "react";

import CloseRoundedIcon from "@mui/icons-material/CloseRounded";
import {
  Alert,
  Box,
  Container,
  Grid,
  IconButton,
  Stack,
  Typography,
} from "@mui/material";

import GenerationForm from "./components/GenerationForm";
import GreekPattern from "./components/GreekPattern";
import MelodyResult from "./components/MelodyResult";
import PageHeader from "./components/PageHeader";
import ProjectNotes from "./components/ProjectNotes";
import useMusicGeneration from "./hooks/useMusicGeneration";
import { colors } from "./theme";


const initialSettings = {
  event_count: 64,
  root_midi: 64,
  tempo_bpm: 84,
  creativity: 0.85,
  random_seed: 2026,
  historical_seed_index: 0,
};


function App() {
  const [settings, setSettings] = useState(
    initialSettings,
  );

  const {
    result,
    loading,
    error,
    generate,
    clearError,
  } = useMusicGeneration();

  const handleChange = (field, value) => {
    setSettings((currentSettings) => ({
      ...currentSettings,
      [field]: value,
    }));
  };

  const handleGenerate = () => {
    generate(settings);
  };

  return (
    <Box sx={{ minHeight: "100vh" }}>
      <PageHeader />

      <Container
        component="main"
        maxWidth="lg"
        sx={{
          py: {
            xs: 4,
            md: 7,
          },
        }}
      >
        <Stack spacing={6}>
          {error && (
            <Alert
              severity="error"
              action={
                <IconButton
                  color="inherit"
                  size="small"
                  aria-label="Dismiss error"
                  onClick={clearError}
                >
                  <CloseRoundedIcon />
                </IconButton>
              }
            >
              {error}
            </Alert>
          )}

          <Grid
            container
            spacing={3}
            alignItems="stretch"
          >
            <Grid
              size={{
                xs: 12,
                lg: 6,
              }}
            >
              <GenerationForm
                values={settings}
                loading={loading}
                onChange={handleChange}
                onSubmit={handleGenerate}
              />
            </Grid>

            <Grid
              size={{
                xs: 12,
                lg: 6,
              }}
            >
              <MelodyResult result={result} />
            </Grid>
          </Grid>

          <ProjectNotes />
        </Stack>
      </Container>

      <Box
        component="footer"
        sx={{
          mt: 4,
          color: colors.parchment,
          bgcolor: colors.aegean,
        }}
      >
        <GreekPattern opacity={0.7} />

        <Container
          maxWidth="lg"
          sx={{
            py: 3,
            textAlign: "center",
          }}
        >
          <Typography variant="body2">
            Echoes of Hellas · CodeAlpha Artificial
            Intelligence Internship · Music Generation
            with AI
          </Typography>
        </Container>
      </Box>
    </Box>
  );
}

export default App;