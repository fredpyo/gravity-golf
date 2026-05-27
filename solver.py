#!/usr/bin/env python3
import sys
import argparse
from collections import deque

def parse_grid(file_path):
    """
    Parses the maze from a text file.
    Valid characters:
      'X' for solid walls
      '_' for empty spaces
      'o' for the golf ball
      'P' for the hole
    Pads shorter lines with '_' to ensure a rectangular grid.
    """
    try:
        with open(file_path, 'r') as f:
            lines = [line.strip('\n') for line in f.readlines()]
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file '{file_path}': {e}", file=sys.stderr)
        sys.exit(1)

    if not lines:
        print("Error: The maze file is empty.", file=sys.stderr)
        sys.exit(1)

    # Pad shorter lines to the maximum line length
    max_len = max(len(line) for line in lines)
    grid = []
    
    ball_count = 0
    hole_count = 0

    for r_idx, line in enumerate(lines):
        # Fill any shorter lines with '_'
        padded_line = line.ljust(max_len, '_')
        row_chars = []
        for c_idx, char in enumerate(padded_line):
            if char not in ('X', '_', 'o', 'P'):
                # Raise an error if unexpected character is found, 
                # but treat space ' ' as empty space '_' just in case
                if char == ' ':
                    char = '_'
                else:
                    print(f"Warning: Unexpected character '{char}' at row {r_idx + 1}, col {c_idx + 1}. Treating as empty space '_'.", file=sys.stderr)
                    char = '_'
            if char == 'o':
                ball_count += 1
            elif char == 'P':
                hole_count += 1
            row_chars.append(char)
        grid.append(tuple(row_chars))

    grid = tuple(grid)

    if ball_count == 0:
        print("Error: No ball ('o') found in the maze.", file=sys.stderr)
        sys.exit(1)
    if ball_count > 1:
        print(f"Error: Found multiple balls ({ball_count}) in the maze. Only one is supported.", file=sys.stderr)
        sys.exit(1)
    if hole_count == 0:
        print("Error: No hole ('P') found in the maze.", file=sys.stderr)
        sys.exit(1)

    return grid

def rotate_clockwise(grid):
    """Rotates the 2D grid 90 degrees clockwise (Right 'R')"""
    return tuple(zip(*grid[::-1]))

def rotate_counter_clockwise(grid):
    """Rotates the 2D grid 90 degrees counter-clockwise (Left 'L')"""
    return tuple(zip(*grid))[::-1]

def apply_gravity(grid):
    """
    Simulates the ball falling downward.
    Returns: (new_grid, status)
      status is one of: 'won', 'lost', 'stable'
    """
    grid_list = [list(row) for row in grid]
    height = len(grid_list)
    width = len(grid_list[0]) if height > 0 else 0

    # Find the ball 'o'
    ball_pos = None
    for r in range(height):
        for c in range(width):
            if grid_list[r][c] == 'o':
                ball_pos = (r, c)
                break
        if ball_pos:
            break

    if not ball_pos:
        return grid, 'stable'

    r, c = ball_pos

    while True:
        next_r = r + 1
        if next_r >= height:
            # Ball falls out of bounds (lost)
            grid_list[ball_pos[0]][ball_pos[1]] = '_'
            return tuple(tuple(row) for row in grid_list), 'lost'

        next_cell = grid_list[next_r][c]
        if next_cell == 'X':
            # Solid wall: ball stops at current position (r, c)
            grid_list[ball_pos[0]][ball_pos[1]] = '_'
            grid_list[r][c] = 'o'
            return tuple(tuple(row) for row in grid_list), 'stable'
        elif next_cell == 'P':
            # Ball enters/passes the hole (won)
            grid_list[ball_pos[0]][ball_pos[1]] = '_'
            grid_list[next_r][c] = 'o'
            return tuple(tuple(row) for row in grid_list), 'won'
        elif next_cell == '_':
            # Empty space: continue falling
            r = next_r

def solve_maze(initial_grid):
    """
    Finds the shortest sequence of L/R moves to guide the ball to the hole.
    Uses BFS to guarantee the shortest path.
    """
    # 1. Apply initial gravity before any rotations
    stable_grid, status = apply_gravity(initial_grid)
    if status == 'won':
        return []
    if status == 'lost':
        return None

    # BFS queue stores (grid_state, path_taken)
    queue = deque([(stable_grid, [])])
    visited = {stable_grid}

    explored_count = 0

    while queue:
        current_grid, path = queue.popleft()
        explored_count += 1

        # Periodic/smooth progress indicator update
        if explored_count % 50 == 0 or len(queue) == 0:
            steps_so_far = len(path)
            sys.stdout.write(f"\r[Solving...] Explored: {explored_count} states | Queue size: {len(queue)} | Steps: {steps_so_far}")
            sys.stdout.flush()

        # Try rotating Left (L)
        rotated_l = rotate_counter_clockwise(current_grid)
        new_grid_l, status_l = apply_gravity(rotated_l)

        if status_l == 'won':
            sys.stdout.write("\r" + " " * 80 + "\r") # Clear progress line
            sys.stdout.flush()
            return path + ['L']
        elif status_l == 'stable':
            if new_grid_l not in visited:
                visited.add(new_grid_l)
                queue.append((new_grid_l, path + ['L']))

        # Try rotating Right (R)
        rotated_r = rotate_clockwise(current_grid)
        new_grid_r, status_r = apply_gravity(rotated_r)

        if status_r == 'won':
            sys.stdout.write("\r" + " " * 80 + "\r") # Clear progress line
            sys.stdout.flush()
            return path + ['R']
        elif status_r == 'stable':
            if new_grid_r not in visited:
                visited.add(new_grid_r)
                queue.append((new_grid_r, path + ['R']))

    # Clear progress line if no solution found
    sys.stdout.write("\r" + " " * 80 + "\r")
    sys.stdout.flush()
    return None

def main():
    parser = argparse.ArgumentParser(description="Gravity Golf Maze Solver")
    parser.add_argument("maze_file", help="Path to the text file containing the maze.")
    args = parser.parse_args()

    grid = parse_grid(args.maze_file)
    solution = solve_maze(grid)

    if solution is None:
        print("cannot solve maze")
    else:
        print("maze is solvable")
        print(f"Steps: {len(solution)}")
        print(f"Sequence: {', '.join(solution) if solution else 'None'}")

if __name__ == "__main__":
    main()
