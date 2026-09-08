# CodeAlpha Artificial Intelligence Internship Tasks

This repository contains three completed technical projects developed for the **September 2026 CodeAlpha Artificial Intelligence Internship batch**.

The selected tasks demonstrate natural language processing, deep learning, generative AI, and computer vision. Each task is maintained in a separate folder with its own source code, frontend, backend, tests, dependencies, and detailed README.

## Submitted Tasks

| Official task | Project | Main technologies | Project folder |
| --- | --- | --- | --- |
| Task 2 | Semantic FAQ Chatbot | Sentence Transformers, ChromaDB, NLTK, FastAPI, React, Material UI | [Open Task 2](Task_2_FAQ_Chatbot) |
| Task 3 | Ancient Greek-Inspired Music Generator | PyTorch, multi-head LSTM, music21, FastAPI, React, Tone.js | [Open Task 3](Task_3_Ancient_Greek_Music_Generator) |
| Task 4 | Blister Detection and Tracking | YOLO, BoT-SORT, OpenCV, FastAPI, React, Material UI | [Open Task 4](Task_4_Blister_Detection_Tracking) |

## Task 2 — Semantic FAQ Chatbot

A retrieval-based English FAQ chatbot that searches a curated AI and programming knowledge base using semantic embeddings and a local ChromaDB vector database.

Key features:

- Semantic question matching with Sentence Transformers.
- Alternative question phrasings mapped to the same FAQ.
- Local vector storage with ChromaDB.
- Similarity, ambiguity, and rejection policies.
- Text preprocessing with NLTK.
- React and Material UI chat interface.
- FastAPI backend and automated tests.

[View Task 2 source and documentation](Task_2_FAQ_Chatbot)

## Task 3 — Ancient Greek-Inspired Music Generator

An end-to-end generative music application called **Echoes of Hellas**. A custom multi-head LSTM predicts relative pitch, note duration, and timing step to create new monophonic melodies.

Key features:

- MIDI extraction and preprocessing with music21.
- Supporting-corpus pretraining followed by historical fine-tuning.
- Autoregressive generation with temperature and top-k sampling.
- Adjustable melody length, root pitch, tempo, creativity, and random seed.
- Browser playback with Tone.js.
- MIDI and JSON downloads.
- Training notebook, trained PyTorch checkpoints, evaluation metrics, and automated tests.

This project is presented as Ancient Greek-inspired, not as an authenticated reconstruction of ancient musical performance.

[View Task 3 source and documentation](Task_3_Ancient_Greek_Music_Generator)

## Task 4 — Blister Detection and Tracking

A real-time computer vision application that detects medicine blister packs from a local webcam and maintains temporary tracking identities across consecutive frames.

Key features:

- Fine-tuned YOLO blister detection.
- Real-time webcam processing with OpenCV.
- Multi-object tracking with BoT-SORT.
- Bounding boxes, confidence values, track IDs, and optional movement trails.
- Adjustable detection threshold and mirrored camera preview.
- MJPEG streaming through FastAPI.
- React and Material UI monitoring interface.
- Local processing and automated tests.

[View Task 4 source and documentation](Task_4_Blister_Detection_Tracking)

## Repository Structure

    codealpha_tasks/
    ├── Task_2_FAQ_Chatbot/
    │   ├── backend/
    │   ├── frontend/
    │   └── README.md
    ├── Task_3_Ancient_Greek_Music_Generator/
    │   ├── backend/
    │   ├── data/
    │   ├── frontend/
    │   ├── models/
    │   ├── notebooks/
    │   ├── src/
    │   └── README.md
    ├── Task_4_Blister_Detection_Tracking/
    │   ├── backend/
    │   ├── frontend/
    │   └── README.md
    ├── .gitignore
    └── README.md

## Running the Projects

Each project is independent and must be installed and run from its own directory. Refer to the README inside the relevant task folder for:

- Supported Python version.
- Backend dependency installation.
- Frontend dependency installation.
- Backend and frontend startup commands.
- Test commands.
- Model and dataset notes.

The projects do not require Docker.

## Testing

The submitted projects include:

- FastAPI backend tests with pytest.
- Model or core-service tests where applicable.
- Frontend API-client tests.
- Vite production build verification.

Exact commands and expected results are documented in each task's README.

## Important Notes

- Python virtual environments, node_modules, build output, caches, and generated output are excluded from Git.
- Raw datasets that require separate attribution or downloading are not redistributed unnecessarily.
- Trained model files required to demonstrate the submitted applications are included where appropriate.
- All applications are intended for local educational use.

## Individual Project Repositories

- [CodeAlpha FAQ Chatbot](https://github.com/NAGHAMAMER/CodeAlpha_FAQChatbot)
- [CodeAlpha Ancient Greek Music Generator](https://github.com/NAGHAMAMER/CodeAlpha_AncientGreekMusicGenerator)
- [CodeAlpha Blister Tracking](https://github.com/NAGHAMAMER/CodeAlpha_BlisterTracking)

## Author

Developed by **Nagham Amer** as part of the CodeAlpha Artificial Intelligence Internship.

- GitHub: [NAGHAMAMER](https://github.com/NAGHAMAMER)

