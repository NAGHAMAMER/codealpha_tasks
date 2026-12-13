# Echoes of Hellas — Ancient Greek-Inspired Music Generator

A full-stack AI music generation application developed for **Task 3 of the CodeAlpha Artificial Intelligence Internship**. Echoes of Hellas generates symbolic melodies inspired by Ancient Greek music using a fine-tuned, multi-head Long Short-Term Memory (LSTM) model built with PyTorch.

The project combines musical data preparation, sequence modeling, controlled autoregressive generation, a FastAPI backend, and an interactive React frontend. Generated melodies can be played in the browser and exported for further use.

## Features

- Generate new melodies from historical musical context windows.
- Predict relative pitch, note duration, and the time step between consecutive note onsets through three separate output heads.
- Control melody length, root note, tempo, sampling temperature (creativity), and random seed.
- Use top-k and temperature-based sampling to introduce controlled variation.
- Run model inference locally on a CPU without external AI APIs.
- Preview generated melodies with Tone.js and download MIDI and JSON files.
- Explore the generation API through interactive Swagger documentation.

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Deep learning | Python, PyTorch, multi-head LSTM |
| Music and data processing | music21, NumPy, MIDI |
| Backend | FastAPI, Pydantic, Uvicorn |
| Frontend | React, Material UI, Vite |
| Audio playback | Tone.js |
| Testing | pytest, HTTPX, Vitest |

## Dataset and Training Strategy

The model follows a two-stage transfer learning approach:

1. **Pretraining:** learn musical sequence patterns from Greek Aegean folk music.
2. **Fine-tuning:** adapt the pretrained model to historical musical material, including the Seikilos Epitaph and the First Delphic Hymn.

Musical events are represented using relative pitch, duration, and onset step. These features are mapped to discrete vocabularies and organized into sequence windows for next-event prediction. Relative pitch allows the resulting melody to be reconstructed around a selected root note.

The historical material is limited; Greek folk music is used as related musical material rather than as evidence of how Ancient Greek music actually sounded. The generated output is a creative interpretation, not a historically verified reconstruction.

## Model Architecture

The neural network uses a separate embedding for each of the three input features. Their embeddings are concatenated and passed into a shared LSTM. The final hidden representation is used by three independent classification heads to predict the next event.

```text
Relative pitch IDs     Duration IDs      Step IDs
        |                   |                |
    Embedding           Embedding        Embedding
        +-------------------+----------------+
                            |
                  Concatenated features
                            |
                        Shared LSTM
                            |
                  Final hidden representation
                   /          |           \
             Pitch head  Duration head  Step head
                   \          |           /
                     Next musical event
```

The generator samples each prediction, appends the resulting event to its context, and repeats the process until the requested event count is reached. The inference implementation prevents zero-step sampling and constrains reconstructed MIDI pitches to a playable range.

## Application Workflow

```text
React interface
      |
      v
FastAPI generation endpoint
      |
      v
Historical seed window + fine-tuned LSTM
      |
      v
Autoregressive event generation
      |
      v
MIDI and JSON export + response events
      |
      v
Browser playback and file downloads
```

## Project Structure

```text
CodeAlpha_AncientGreekMusicGenerator/
├── backend/                  # FastAPI application and services
│   ├── main.py
│   ├── routes.py
│   ├── schemas.py
│   └── services/
│       └── music_service.py
├── data/
│   └── processed/            # Prepared musical data
├── frontend/                 # React application
├── models/                   # Model checkpoints
├── notebooks/                # Data preparation and modeling work
├── src/                      # Core music generation logic
│   ├── model.py
│   ├── generation.py
│   └── midi_writer.py
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

The application expects these artifacts at startup:

- `models/ancient_greek_music_final.pt`
- `data/processed/sequences/historical_finetune.npz`

Generated MIDI and JSON files are written to `outputs/api/`, which is created automatically.

## Installation and Local Setup

Install a Python version compatible with the pinned requirements, Node.js compatible with the project's Vite version, and Git. The following commands use Windows PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/NAGHAMAMER/CodeAlpha_AncientGreekMusicGenerator.git
cd CodeAlpha_AncientGreekMusicGenerator
```

### 2. Install Python dependencies

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ensure the model checkpoint and processed historical sequence file listed above are available before starting the API.

### 3. Start the backend

From the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8004 --reload
```

- API: http://127.0.0.1:8004
- Health check: http://127.0.0.1:8004/health
- Swagger UI: http://127.0.0.1:8004/docs

### 4. Start the frontend

Open a second terminal from the project root:

```powershell
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 in your browser.

## Generation Parameters

| Parameter | Default | Description |
| --- | ---: | --- |
| `event_count` | 64 | Number of musical events (16–256) |
| `root_midi` | 64 | Root MIDI note (48–72) |
| `tempo_bpm` | 84 | Playback tempo (40–200 BPM) |
| `creativity` | 0.85 | Sampling temperature (0.40–1.30) |
| `random_seed` | 2026 | Seed for reproducible sampling |
| `historical_seed_index` | 0 | Historical context window index (0–98) |

Lower creativity values favor more probable events; higher values increase sampling variation. A fixed random seed and unchanged generation settings support reproducible results with the same model and runtime.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | API status |
| GET | `/health` | Service and model readiness |
| POST | `/api/generations` | Generate a melody |
| GET | `/api/generations/{generation_id}/midi` | Download generated MIDI |
| GET | `/api/generations/{generation_id}/json` | Download generated event data and metadata |

### Example generation request

Send the following JSON to `POST /api/generations` using Swagger UI:

```json
{
  "event_count": 64,
  "root_midi": 64,
  "tempo_bpm": 84,
  "creativity": 0.85,
  "random_seed": 2026,
  "historical_seed_index": 0
}
```

The response contains the generation ID, model stage, generation settings, musical events, and download URLs.

## Testing

### Backend

Run from the project root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

### Frontend

Run from the `frontend/` directory:

```powershell
npm test
npm run build
```

## Limitations

- The historical fine-tuning corpus is small and cannot represent the full diversity of Ancient Greek music.
- The generator produces symbolic musical events rather than directly synthesizing recorded audio.
- The model focuses on melodic sequences rather than full orchestration or complex multi-track composition.
- Output quality is affected by training data, historical context, and sampling settings.
- The API is intended for local educational use; production deployment would require additional security and operational controls.

## Repository and Author

Developed by **Nagham Amer** as part of the CodeAlpha Artificial Intelligence Internship.

- [Project repository](https://github.com/NAGHAMAMER/CodeAlpha_AncientGreekMusicGenerator)
- [GitHub profile](https://github.com/NAGHAMAMER)
