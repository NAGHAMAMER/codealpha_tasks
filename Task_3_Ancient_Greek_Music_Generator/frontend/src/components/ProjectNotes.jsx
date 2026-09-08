import AccountTreeRoundedIcon from "@mui/icons-material/AccountTreeRounded";
import HistoryEduRoundedIcon from "@mui/icons-material/HistoryEduRounded";
import PianoRoundedIcon from "@mui/icons-material/PianoRounded";
import {
  Alert,
  Card,
  CardContent,
  Grid,
  Stack,
  Typography,
} from "@mui/material";

import { colors } from "../theme";


const notes = [
  {
    icon: <HistoryEduRoundedIcon />,
    title: "Historical context",
    text: "Fine-tuned on transcriptions of the Seikilos Epitaph and the First Delphic Hymn to Apollo.",
  },
  {
    icon: <AccountTreeRoundedIcon />,
    title: "Multi-head LSTM",
    text: "The model predicts relative pitch, duration, and onset step through three separate output heads.",
  },
  {
    icon: <PianoRoundedIcon />,
    title: "MIDI output",
    text: "Every generated event is converted into a playable and downloadable monophonic MIDI melody.",
  },
];


function ProjectNotes() {
  return (
    <Stack component="section" spacing={3}>
      <Typography
        variant="h4"
        textAlign="center"
      >
        From fragments to new melodies
      </Typography>

      <Typography
        color="text.secondary"
        textAlign="center"
        sx={{
          maxWidth: 720,
          mx: "auto",
          lineHeight: 1.75,
        }}
      >
        Supporting Aegean folk pieces teach the model
        general melodic patterns before careful
        fine-tuning on the smaller historical corpus.
      </Typography>

      <Grid container spacing={2.5}>
        {notes.map((item) => (
          <Grid
            key={item.title}
            size={{
              xs: 12,
              md: 4,
            }}
          >
            <Card
              variant="outlined"
              sx={{
                height: "100%",
                boxShadow: "none",
              }}
            >
              <CardContent sx={{ p: 3 }}>
                <Stack spacing={1.5}>
                  <Stack
                    alignItems="center"
                    justifyContent="center"
                    sx={{
                      width: 46,
                      height: 46,
                      color: colors.gold,
                      bgcolor: "rgba(23, 58, 74, 0.08)",
                      borderRadius: 2,
                    }}
                  >
                    {item.icon}
                  </Stack>

                  <Typography variant="h6">
                    {item.title}
                  </Typography>

                  <Typography
                    color="text.secondary"
                    lineHeight={1.7}
                  >
                    {item.text}
                  </Typography>
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Alert
  severity="info"
  variant="outlined"
  sx={{
    bgcolor: "rgba(255, 253, 248, 0.72)",
  }}
>
  The output is Ancient Greek-inspired AI music,
  not a claim of historically authentic
  reconstruction. Surviving source music is limited
  and fragmentary.
</Alert>
    </Stack>
  );
}

export default ProjectNotes;