from __future__ import annotations

from typing import Any

import torch
from torch import nn


class AncientGreekMusicLSTM(nn.Module):
    """LSTM model that predicts the next musical event."""

    def __init__(
        self,
        pitch_vocab_size: int,
        duration_vocab_size: int,
        step_vocab_size: int,
        pitch_embedding_dim: int = 32,
        duration_embedding_dim: int = 16,
        step_embedding_dim: int = 16,
        hidden_size: int = 256,
        num_layers: int = 2,
        dropout: float = 0.30,
    ) -> None:
        super().__init__()

        self.pitch_embedding = nn.Embedding(
            pitch_vocab_size,
            pitch_embedding_dim,
        )
        self.duration_embedding = nn.Embedding(
            duration_vocab_size,
            duration_embedding_dim,
        )
        self.step_embedding = nn.Embedding(
            step_vocab_size,
            step_embedding_dim,
        )

        combined_embedding_dim = (
            pitch_embedding_dim
            + duration_embedding_dim
            + step_embedding_dim
        )

        self.lstm = nn.LSTM(
            input_size=combined_embedding_dim,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )

        self.output_dropout = nn.Dropout(dropout)

        self.pitch_head = nn.Linear(
            hidden_size,
            pitch_vocab_size,
        )
        self.duration_head = nn.Linear(
            hidden_size,
            duration_vocab_size,
        )
        self.step_head = nn.Linear(
            hidden_size,
            step_vocab_size,
        )

    def forward(
        self,
        pitch: torch.Tensor,
        duration: torch.Tensor,
        step: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        pitch_features = self.pitch_embedding(pitch)
        duration_features = self.duration_embedding(duration)
        step_features = self.step_embedding(step)

        combined_features = torch.cat(
            [
                pitch_features,
                duration_features,
                step_features,
            ],
            dim=-1,
        )

        sequence_output, _ = self.lstm(combined_features)

        final_hidden_state = sequence_output[:, -1, :]
        final_hidden_state = self.output_dropout(
            final_hidden_state
        )

        return {
            "pitch": self.pitch_head(final_hidden_state),
            "duration": self.duration_head(
                final_hidden_state
            ),
            "step": self.step_head(final_hidden_state),
        }

    @classmethod
    def from_config(
        cls,
        config: dict[str, Any],
    ) -> "AncientGreekMusicLSTM":
        """Create the model from a saved checkpoint config."""

        return cls(
            pitch_vocab_size=int(
                config["pitch_vocab_size"]
            ),
            duration_vocab_size=int(
                config["duration_vocab_size"]
            ),
            step_vocab_size=int(
                config["step_vocab_size"]
            ),
            pitch_embedding_dim=int(
                config["pitch_embedding_dim"]
            ),
            duration_embedding_dim=int(
                config["duration_embedding_dim"]
            ),
            step_embedding_dim=int(
                config["step_embedding_dim"]
            ),
            hidden_size=int(config["hidden_size"]),
            num_layers=int(config["num_layers"]),
            dropout=float(config["dropout"]),
        )