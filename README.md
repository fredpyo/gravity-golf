# Gravity Golf Maze Solver

A command-line Python utility to test and solve **Gravity Golf** maze games. 

## Game Mechanics & Rules

The game is played on a grid of W x H tiles:
- **`X` (Solid Wall)**: Blocks movement of the golf ball.
- **`_` (Empty Space)**: Allows the ball to pass through.
- **`o` (Golf Ball)**: The player-controlled golf ball.
- **`P` (Hole)**: The target destination.

### Controls & Physics
1. **Tee Start (No Initial Gravity)**: The ball starts on its "tee" (initial position) and remains stationary *until* you make your first rotation move.
2. **Rotations**: The only way to move the ball is to rotate the grid 90 degrees in either direction:
   - **`L`**: Counter-clockwise (CCW) rotation.
   - **`R`**: Clockwise (CW) rotation.
3. **Gravity**: Once a rotation is complete, the ball falls vertically downwards under the influence of gravity.
4. **Winning**: The game is won as soon as the ball enters or passes through the hole `P`.
5. **Losing (Out of Bounds)**: If the bottom edge of a column is open and the ball rolls past the edge, the ball falls out of the grid and is considered lost. The solver prunes these dead-end states immediately.

---

## Getting Started

### Prerequisites
- Python 3.x

### Maze File Format
Create a text file containing the maze representation. Lines are automatically padded with empty spaces (`_`) if they are uneven.

Example (`mazes/complex.txt`):
```text
XXXXXX
Xo___X
XXXX_X
XP___X
XXXXXX
```

---

## Usage

### 1. Solve a Maze
Pass the path to your maze text file as an argument:
```bash
python3 solver.py mazes/complex.txt
```

**Solvable Maze Output**:
```text
maze is solvable
Steps: 3
Sequence: R, L, L
```

**Unsolvable Maze Output**:
```text
cannot solve maze
```

### 2. Run the Unit Test Suite
To execute the automated test cases verifying the rotation mathematics, physics simulation, and BFS solver:
```bash
python3 -m unittest test_solver.py
```

---

## Technical Details

- **Pathfinding**: Implements **Breadth-First Search (BFS)** to guarantee finding the shortest path (minimum number of steps/rotations).
- **Physical Matrix Rotations**: The grid is physically rotated in-memory to keep gravity pulling downwards along the array indices (`row + 1`).
- **State Hashing**: The grid state is stored as a tuple-of-tuples, ensuring unique state evaluation and avoiding infinite loops.
- **Progress Tracking**: Features a dynamic command-line progress indicator showing states explored, current depth, and BFS queue size in real-time.
