import DownloadRoundedIcon from "@mui/icons-material/DownloadRounded";
import GraphicEqRoundedIcon from "@mui/icons-material/GraphicEqRounded";
import PauseRoundedIcon from "@mui/icons-material/PauseRounded";
import PlayArrowRoundedIcon from "@mui/icons-material/PlayArrowRounded";
import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Stack,
  Typography,
} from "@mui/material";

import useMelodyPlayback from "../hooks/useMelodyPlayback";
import { buildApiUrl } from "../services/api";
import { colors } from "../theme";


function MelodyVisualization({ events }) {
  const visibleEvents = events.slice(0, 32);
  const pitches = visibleEvents.map(
    (event) => event.absolute_midi,
  );

  const minimumPitch = Math.min(...pitches);
  const maximumPitch = Math.max(...pitches);
  const pitchRange = Math.max(
    1,
    maximumPitch - minimumPitch,
  );

  return (
    <Stack
      direction="row"
      spacing={0.45}
      alignItems="flex-end"
      sx={{
        height: 120,
        p: 2,
        overflow: "hidden",
        borderRadius: 2,
        bgcolor: "rgba(23, 58, 74, 0.06)",
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      {visibleEvents.map((event, index) => {
        const normalizedPitch =
          (event.absolute_midi - minimumPitch) /
          pitchRange;

        return (
          <Box
            key={`${index}-${event.absolute_midi}`}
            title={`MIDI ${event.absolute_midi}`}
            sx={{
              flex: 1,
              minWidth: 3,
              height: `${30 + normalizedPitch * 70}%`,
              borderRadius: "4px 4px 1px 1px",
              bgcolor:
                index % 2 === 0
                  ? colors.aegean
                  : colors.gold,
              opacity: 0.82,
            }}
          />
        );
      })}
    </Stack>
  );
}


function MelodyResult({ result }) {
  const { playing, play, stop } =
    useMelodyPlayback();

  if (!result) {
    return (
      <Card
        variant="outlined"
        sx={{
          height: "100%",
          minHeight: 320,
          display: "grid",
          placeItems: "center",
          borderStyle: "dashed",
          boxShadow: "none",
          bgcolor: "rgba(255, 253, 248, 0.55)",
        }}
      >
        <Stack
          spacing={1.5}
          alignItems="center"
          textAlign="center"
          sx={{ p: 4, maxWidth: 420 }}
        >
          <GraphicEqRoundedIcon
            sx={{
              fontSize: 52,
              color: colors.gold,
            }}
          />

          <Typography variant="h5">
            Your melody will appear here
          </Typography>

          <Typography color="text.secondary">
            Select the composition settings and let the
            fine-tuned LSTM generate a new musical sequence.
          </Typography>
        </Stack>
      </Card>
    );
  }

  return (
    <Card component="section" sx={{ height: "100%" }}>
      <CardContent
        sx={{
          p: { xs: 2.5, md: 4 },
          "&:last-child": {
            pb: { xs: 2.5, md: 4 },
          },
        }}
      >
        <Stack
          direction={{
            xs: "column",
            sm: "row",
          }}
          spacing={2}
          justifyContent="space-between"
          alignItems={{
            xs: "flex-start",
            sm: "center",
          }}
        >
          <Box>
            <Typography variant="h5">
              Generated melody
            </Typography>

            <Typography color="text.secondary">
              An original model continuation from a
              historical musical context.
            </Typography>
          </Box>

          <Chip
            color="secondary"
            label={`${result.event_count} events`}
          />
        </Stack>

        <Divider sx={{ my: 3 }} />

        <MelodyVisualization events={result.events} />

        <Stack
          direction="row"
          useFlexGap
          flexWrap="wrap"
          spacing={1}
          sx={{ mt: 2 }}
        >
          <Chip label={`${result.tempo_bpm} BPM`} />
          <Chip
            label={`Creativity ${result.creativity.toFixed(2)}`}
          />
          <Chip label={`Seed ${result.random_seed}`} />
        </Stack>

        <Stack
          direction={{
            xs: "column",
            sm: "row",
          }}
          spacing={1.5}
          sx={{ mt: 3 }}
        >
          <Button
            variant="contained"
            onClick={() => {
              if (playing) {
                stop();
              } else {
                play(
                  result.events,
                  result.tempo_bpm,
                );
              }
            }}
            startIcon={
              playing ? (
                <PauseRoundedIcon />
              ) : (
                <PlayArrowRoundedIcon />
              )
            }
          >
            {playing ? "Stop playback" : "Play melody"}
          </Button>

          <Button
            component="a"
            variant="outlined"
            href={buildApiUrl(result.midi_url)}
            startIcon={<DownloadRoundedIcon />}
          >
            Download MIDI
          </Button>

          <Button
            component="a"
            variant="text"
            href={buildApiUrl(result.json_url)}
            startIcon={<DownloadRoundedIcon />}
          >
            Download JSON
          </Button>
        </Stack>
      </CardContent>
    </Card>
  );
}

export default MelodyResult;
