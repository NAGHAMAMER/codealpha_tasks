import AutoAwesomeRoundedIcon from "@mui/icons-material/AutoAwesomeRounded";
import HistoryEduRoundedIcon from "@mui/icons-material/HistoryEduRounded";
import TuneRoundedIcon from "@mui/icons-material/TuneRounded";
import {
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Divider,
  FormControl,
  FormHelperText,
  Grid,
  InputLabel,
  MenuItem,
  Select,
  Slider,
  Stack,
  TextField,
  Typography,
} from "@mui/material";


const rootNotes = [
  { value: 60, label: "C4" },
  { value: 62, label: "D4" },
  { value: 64, label: "E4" },
  { value: 65, label: "F4" },
  { value: 67, label: "G4" },
  { value: 69, label: "A4" },
];

const historicalContexts = [
  {
    value: 0,
    label: "Seikilos Epitaph",
  },
  {
    value: 13,
    label: "First Delphic Hymn to Apollo",
  },
];

const creativityMarks = [
  { value: 0.55, label: "Stable" },
  { value: 0.85, label: "Balanced" },
  { value: 1.15, label: "Exploratory" },
];


function GenerationForm({
  values,
  loading,
  onChange,
  onSubmit,
}) {
  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <Card component="section">
      <CardContent
        sx={{
          p: {
            xs: 2.5,
            md: 4,
          },

          "&:last-child": {
            pb: {
              xs: 2.5,
              md: 4,
            },
          },
        }}
      >
        <Stack
          direction="row"
          spacing={1.5}
          alignItems="center"
        >
          <TuneRoundedIcon color="primary" />

          <Box>
            <Typography variant="h5">
              Compose a new melody
            </Typography>

            <Typography
              variant="body2"
              color="text.secondary"
            >
              Shape the generation before asking the
              fine-tuned LSTM to continue a historical
              context.
            </Typography>
          </Box>
        </Stack>

        <Divider sx={{ my: 3 }} />

        <Box
          component="form"
          onSubmit={handleSubmit}
          noValidate
        >
          <Grid container spacing={3}>
            <Grid size={{ xs: 12, sm: 6 }}>
              <FormControl fullWidth>
                <InputLabel id="event-count-label">
                  Melody length
                </InputLabel>

                <Select
                  labelId="event-count-label"
                  label="Melody length"
                  value={values.event_count}
                  onChange={(event) =>
                    onChange(
                      "event_count",
                      Number(event.target.value),
                    )
                  }
                >
                  <MenuItem value={32}>
                    Short — 32 events
                  </MenuItem>
                  <MenuItem value={64}>
                    Medium — 64 events
                  </MenuItem>
                  <MenuItem value={96}>
                    Long — 96 events
                  </MenuItem>
                  <MenuItem value={128}>
                    Extended — 128 events
                  </MenuItem>
                </Select>
              </FormControl>
            </Grid>

            <Grid size={{ xs: 12, sm: 6 }}>
              <FormControl fullWidth>
                <InputLabel id="root-note-label">
                  Root note
                </InputLabel>

                <Select
                  labelId="root-note-label"
                  label="Root note"
                  value={values.root_midi}
                  onChange={(event) =>
                    onChange(
                      "root_midi",
                      Number(event.target.value),
                    )
                  }
                >
                  {rootNotes.map((rootNote) => (
                    <MenuItem
                      key={rootNote.value}
                      value={rootNote.value}
                    >
                      {rootNote.label}
                    </MenuItem>
                  ))}
                </Select>

                <FormHelperText>
                  Transposes the generated relative pitches.
                </FormHelperText>
              </FormControl>
            </Grid>

            <Grid size={{ xs: 12 }}>
              <FormControl fullWidth>
                <InputLabel id="context-label">
                  Historical context
                </InputLabel>

                <Select
                  labelId="context-label"
                  label="Historical context"
                  value={values.historical_seed_index}
                  onChange={(event) =>
                    onChange(
                      "historical_seed_index",
                      Number(event.target.value),
                    )
                  }
                  startAdornment={
                    <HistoryEduRoundedIcon
                      color="secondary"
                      sx={{ mr: 1 }}
                    />
                  }
                >
                  {historicalContexts.map((context) => (
                    <MenuItem
                      key={context.value}
                      value={context.value}
                    >
                      {context.label}
                    </MenuItem>
                  ))}
                </Select>

                <FormHelperText>
                  The source supplies 24 context events; it
                  is not copied into the downloaded melody.
                </FormHelperText>
              </FormControl>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Typography gutterBottom fontWeight={700}>
                Tempo: {values.tempo_bpm} BPM
              </Typography>

              <Slider
                value={values.tempo_bpm}
                min={50}
                max={150}
                step={1}
                valueLabelDisplay="auto"
                onChange={(_, value) =>
                  onChange("tempo_bpm", value)
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Typography gutterBottom fontWeight={700}>
                Creativity:{" "}
                {values.creativity.toFixed(2)}
              </Typography>

              <Slider
                value={values.creativity}
                min={0.55}
                max={1.15}
                step={0.05}
                marks={creativityMarks}
                valueLabelDisplay="auto"
                onChange={(_, value) =>
                  onChange("creativity", value)
                }
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <TextField
                fullWidth
                type="number"
                label="Random seed"
                value={values.random_seed}
                onChange={(event) =>
                  onChange(
                    "random_seed",
                    Number(event.target.value),
                  )
                }
                helperText={
                  "Reuse the same settings and seed to recreate the same melody locally."
                }
                slotProps={{
                  htmlInput: {
                    min: 0,
                    max: 2147483647,
                  },
                }}
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <Button
                fullWidth
                size="large"
                type="submit"
                variant="contained"
                disabled={loading}
                startIcon={
                  loading ? (
                    <CircularProgress
                      size={20}
                      color="inherit"
                    />
                  ) : (
                    <AutoAwesomeRoundedIcon />
                  )
                }
                sx={{ minHeight: 54 }}
              >
                {loading
                  ? "Composing melody..."
                  : "Generate melody"}
              </Button>
            </Grid>
          </Grid>
        </Box>
      </CardContent>
    </Card>
  );
}

export default GenerationForm;