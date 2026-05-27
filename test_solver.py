#!/usr/bin/env python3
import unittest
from solver import rotate_clockwise, rotate_counter_clockwise, apply_gravity, solve_maze

class TestGravityGolfSolver(unittest.TestCase):
    
    def test_rotations(self):
        # 2x3 grid
        grid = (
            ('1', '2', '3'),
            ('4', '5', '6')
        )
        # Clockwise rotation:
        # 4 1
        # 5 2
        # 6 3
        expected_cw = (
            ('4', '1'),
            ('5', '2'),
            ('6', '3')
        )
        self.assertEqual(rotate_clockwise(grid), expected_cw)

        # Counter-clockwise rotation:
        # 3 6
        # 2 5
        # 1 4
        expected_ccw = (
            ('3', '6'),
            ('2', '5'),
            ('1', '4')
        )
        self.assertEqual(rotate_counter_clockwise(grid), expected_ccw)

    def test_gravity_stable(self):
        grid = (
            ('X', 'X', 'X'),
            ('o', '_', 'X'),
            ('X', 'P', 'X')
        )
        new_grid, status = apply_gravity(grid)
        self.assertEqual(status, 'stable')
        # Ball should not move because 'X' is immediately below it
        self.assertEqual(new_grid[1][0], 'o')

    def test_gravity_falls_to_wall(self):
        grid = (
            ('X', 'o', 'X'),
            ('X', '_', 'X'),
            ('X', 'X', 'X')
        )
        new_grid, status = apply_gravity(grid)
        self.assertEqual(status, 'stable')
        # Ball should fall to index (1, 1) and stop because (2, 1) is 'X'
        self.assertEqual(new_grid[0][1], '_')
        self.assertEqual(new_grid[1][1], 'o')

    def test_gravity_falls_to_lost(self):
        grid = (
            ('X', 'o', 'X'),
            ('X', '_', 'X'),
            ('X', '_', 'X') # Bottom edge is open
        )
        new_grid, status = apply_gravity(grid)
        self.assertEqual(status, 'lost')
        # Ball should be removed from the grid as it fell out
        for row in new_grid:
            self.assertNotIn('o', row)

    def test_gravity_falls_to_win(self):
        grid = (
            ('X', 'o', 'X'),
            ('X', 'P', 'X'),
            ('X', 'X', 'X')
        )
        new_grid, status = apply_gravity(grid)
        self.assertEqual(status, 'won')
        self.assertEqual(new_grid[0][1], '_')
        self.assertEqual(new_grid[1][1], 'o')

    def test_gravity_passes_through_hole_to_win(self):
        grid = (
            ('X', 'o', 'X'),
            ('X', 'P', 'X'),
            ('X', '_', 'X'),
            ('X', 'X', 'X')
        )
        # Even though there is a space and a wall below the hole,
        # the ball should win as soon as it passes/enters the hole.
        new_grid, status = apply_gravity(grid)
        self.assertEqual(status, 'won')

    def test_solver_floating_ball_needs_rotation(self):
        # Ball starts floating above the hole, but since it stays on its tee initially,
        # it does not win in 0 steps. It requires L, R or R, L (2 steps) to solve.
        grid = (
            ('X', 'o', 'X'),
            ('X', 'P', 'X'),
            ('X', 'X', 'X')
        )
        solution = solve_maze(grid)
        self.assertIn(solution, [['L', 'R'], ['R', 'L']])

    def test_solver_one_step_cw(self):
        # X X X
        # o _ X
        # X P X
        # Rotate CW (Right R) makes it:
        # X o X
        # P _ X
        # X X X
        # Under gravity, ball falls to (1,1).
        # We need another move to get it to P.
        # Let's test a simpler one-step solution:
        # Original:
        # X X X
        # X o X
        # X P X
        # Wait, if we rotate CCW (L):
        # X X X
        # P o X
        # X X X
        # Gravity makes ball fall to (1, 1). Oh, wait, the shape of the grid is symmetric,
        # but if we have:
        # X X X X
        # X o _ X
        # X X P X
        # X X X X
        # Let's build a guaranteed 1-step solver test:
        grid = (
            ('X', 'X', 'X', 'X'),
            ('X', 'o', '_', 'X'),
            ('X', 'X', 'P', 'X'),
            ('X', 'X', 'X', 'X'),
        )
        # If we rotate CW (R):
        # X X X X
        # X o X X
        # P _ _ X
        # X X X X
        # Let's see: if we rotate, the grid rotates.
        # Actually, let's write a simple maze that requires 1 rotation and solves it.
        # E.g.:
        # X X X
        # X o P
        # X X X
        # Rotate CW (R):
        # X X X
        # X o X
        # X P X
        # Gravity pulls ball down, wait. Original (1,1)=o, (1,2)=P.
        # After CW rotation: 'o' goes to (1,1), 'P' goes to (2,1).
        # Gravity pulls 'o' down from (1,1) to (2,1) -> Wins!
        # So this should be solvable in 1 CW step ('R').
        grid = (
            ('X', 'X', 'X'),
            ('X', 'o', 'P'),
            ('X', 'X', 'X')
        )
        solution = solve_maze(grid)
        self.assertEqual(solution, ['R'])

    def test_solver_unsolvable(self):
        # A completely boxed-in ball, cannot reach hole
        grid = (
            ('X', 'X', 'X'),
            ('X', 'o', 'X'),
            ('X', 'X', 'X'),
            ('X', 'P', 'X'),
            ('X', 'X', 'X')
        )
        solution = solve_maze(grid)
        self.assertIsNone(solution)

if __name__ == '__main__':
    unittest.main()
