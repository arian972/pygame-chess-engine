# Pygame Chess Engine

A playable desktop chess application built from the ground up in Python. The project combines a rule-aware chess engine, a Pygame interface, and an adversarial-search opponent using NegaMax with alpha-beta pruning.

## Overview

This project demonstrates the ability to model a complex rule system and turn it into an interactive product. It handles legal move generation, game-state management, special chess moves, and AI move selection within a responsive graphical interface.

## Features

- **Complete board interaction** — play chess through a visual Pygame board with piece images and mouse-based move selection.
- **Legal move generation** — generates and filters moves to prevent moves that leave the king in check.
- **Game-state management** — tracks the board, active player, move history, king positions, and game outcome.
- **Special-move support** — implements pawn promotion, en passant, and kingside and queenside castling.
- **Move undo** — restores previous positions, including castling rights and special-move state.
- **Checkmate and stalemate detection** — identifies terminal game conditions.
- **Computer opponent** — chooses moves using recursive NegaMax search with alpha-beta pruning.
- **Material evaluation** — scores positions with standard piece values and decisive checkmate scoring.

## Technical Highlights

| Area | Implementation |
| --- | --- |
| Language | Python |
| Interface | Pygame |
| Game architecture | Separate UI, engine, and AI modules |
| Search algorithm | NegaMax with alpha-beta pruning |
| Search depth | Four-ply configurable search |
| Rule engine | Legal move validation, checks, checkmate, stalemate, castling, en passant, and promotion |
| State handling | Move log, reversible moves, king tracking, en passant state, and castling-right history |

## AI Approach

The chess AI searches candidate moves using a recursive NegaMax algorithm with alpha-beta pruning. It evaluates board states using material values and treats checkmate as a high-priority terminal state. The search depth is configurable through `DEPTH` in `ChessAI.py`.

This approach demonstrates practical knowledge of:

- Adversarial search
- Recursion and game trees
- Alpha-beta pruning for search efficiency
- Heuristic evaluation functions
- Reversible state transitions for simulations

## Project Structure

```text
pygame-chess-engine/
├── ChessMain.py      # Pygame interface, input handling, and game loop
├── ChessEngine.py    # Board representation, legal moves, and chess rules
├── ChessAI.py        # Position evaluation and AI search algorithms
├── images/           # Chess-piece assets
└── test.py           # Development test file
```

## Getting Started

1. Clone the repository and create a Python virtual environment.
2. Install Pygame:

   ```bash
   pip install pygame
   ```

3. Start the application:

   ```bash
   python ChessMain.py
   ```

## What This Project Demonstrates

- Object-oriented design for a complex domain model
- Implementing non-trivial business rules and validation logic
- Building stateful, interactive desktop software
- Applying search algorithms to game AI
- Structuring an application into clear presentation, engine, and AI responsibilities
- Debugging and managing reversible state for recursive simulations

## Author

Developed by **Arian Bartholovich** as a Python game-development project that combines algorithmic problem-solving, game-rule implementation, and interactive interface design.
