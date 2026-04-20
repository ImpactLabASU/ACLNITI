#!/usr/bin/env python3
"""
2x2 Rubik's Cube Solver - Standalone Implementation

This implements the 7-step layer-by-layer method directly in Python.
Can be used to verify solutions or as a reference implementation.

Usage:
    python rubiks_2x2_solver.py  # Run all test scrambles
    python rubiks_2x2_solver.py '{"U":["r","b","o","b"], "F":["w","g","g","g"], ...}'  # Solve specific scramble
"""

import json
import sys
from collections import Counter
from typing import Optional, Tuple, List, Dict


# =============================================================================
# CUBE OPERATIONS
# =============================================================================

def apply_move(cube: dict, move: str) -> dict:
    """Apply a single move to the cube state."""
    c = {f: cube[f][:] for f in cube}
    
    if move == 'R':
        t1, t2 = cube['U'][1], cube['U'][2]
        c['U'][1], c['U'][2] = cube['F'][1], cube['F'][2]
        c['F'][1], c['F'][2] = cube['D'][1], cube['D'][2]
        c['D'][1], c['D'][2] = cube['B'][3], cube['B'][0]
        c['B'][3], c['B'][0] = t1, t2
        c['R'] = [cube['R'][3], cube['R'][0], cube['R'][1], cube['R'][2]]
    elif move == "R'":
        t1, t2 = cube['U'][1], cube['U'][2]
        c['U'][1], c['U'][2] = cube['B'][3], cube['B'][0]
        c['B'][3], c['B'][0] = cube['D'][1], cube['D'][2]
        c['D'][1], c['D'][2] = cube['F'][1], cube['F'][2]
        c['F'][1], c['F'][2] = t1, t2
        c['R'] = [cube['R'][1], cube['R'][2], cube['R'][3], cube['R'][0]]
    elif move == 'U':
        t = cube['F'][0], cube['F'][1]
        c['F'][0], c['F'][1] = cube['R'][0], cube['R'][1]
        c['R'][0], c['R'][1] = cube['B'][0], cube['B'][1]
        c['B'][0], c['B'][1] = cube['L'][0], cube['L'][1]
        c['L'][0], c['L'][1] = t
        c['U'] = [cube['U'][3], cube['U'][0], cube['U'][1], cube['U'][2]]
    elif move == "U'":
        t = cube['F'][0], cube['F'][1]
        c['F'][0], c['F'][1] = cube['L'][0], cube['L'][1]
        c['L'][0], c['L'][1] = cube['B'][0], cube['B'][1]
        c['B'][0], c['B'][1] = cube['R'][0], cube['R'][1]
        c['R'][0], c['R'][1] = t
        c['U'] = [cube['U'][1], cube['U'][2], cube['U'][3], cube['U'][0]]
    elif move == 'F':
        t3, t2 = cube['U'][3], cube['U'][2]
        c['U'][3], c['U'][2] = cube['L'][2], cube['L'][1]
        c['L'][1], c['L'][2] = cube['D'][0], cube['D'][1]
        c['D'][0], c['D'][1] = cube['R'][3], cube['R'][0]
        c['R'][0], c['R'][3] = t3, t2
        c['F'] = [cube['F'][3], cube['F'][0], cube['F'][1], cube['F'][2]]
    elif move == "F'":
        t3, t2 = cube['U'][3], cube['U'][2]
        c['U'][3], c['U'][2] = cube['R'][0], cube['R'][3]
        c['R'][0], c['R'][3] = cube['D'][1], cube['D'][0]
        c['D'][0], c['D'][1] = cube['L'][1], cube['L'][2]
        c['L'][1], c['L'][2] = t2, t3
        c['F'] = [cube['F'][1], cube['F'][2], cube['F'][3], cube['F'][0]]
    elif move == 'B':
        t0, t1 = cube['U'][0], cube['U'][1]
        c['U'][0], c['U'][1] = cube['R'][1], cube['R'][2]
        c['R'][1], c['R'][2] = cube['D'][2], cube['D'][3]
        c['D'][2], c['D'][3] = cube['L'][3], cube['L'][0]
        c['L'][3], c['L'][0] = t0, t1
        c['B'] = [cube['B'][3], cube['B'][0], cube['B'][1], cube['B'][2]]
    elif move == "B'":
        t0, t1 = cube['U'][0], cube['U'][1]
        c['U'][0], c['U'][1] = cube['L'][3], cube['L'][0]
        c['L'][3], c['L'][0] = cube['D'][2], cube['D'][3]
        c['D'][2], c['D'][3] = cube['R'][1], cube['R'][2]
        c['R'][1], c['R'][2] = t0, t1
        c['B'] = [cube['B'][1], cube['B'][2], cube['B'][3], cube['B'][0]]
    elif move == 'L':
        t = cube['U'][0], cube['U'][3]
        c['U'][0], c['U'][3] = cube['B'][2], cube['B'][1]
        c['B'][2], c['B'][1] = cube['D'][0], cube['D'][3]
        c['D'][0], c['D'][3] = cube['F'][0], cube['F'][3]
        c['F'][0], c['F'][3] = t
        c['L'] = [cube['L'][3], cube['L'][0], cube['L'][1], cube['L'][2]]
    elif move == "L'":
        t = cube['U'][0], cube['U'][3]
        c['U'][0], c['U'][3] = cube['F'][0], cube['F'][3]
        c['F'][0], c['F'][3] = cube['D'][0], cube['D'][3]
        c['D'][0], c['D'][3] = cube['B'][2], cube['B'][1]
        c['B'][2], c['B'][1] = t
        c['L'] = [cube['L'][1], cube['L'][2], cube['L'][3], cube['L'][0]]
    elif move == 'Y':
        c['F'], c['R'], c['B'], c['L'] = cube['L'][:], cube['F'][:], cube['R'][:], cube['B'][:]
        c['U'] = [cube['U'][1], cube['U'][2], cube['U'][3], cube['U'][0]]
        c['D'] = [cube['D'][3], cube['D'][0], cube['D'][1], cube['D'][2]]
    
    return c


def apply_moves(cube: dict, moves: List[str]) -> dict:
    """Apply a sequence of moves."""
    for move in moves:
        cube = apply_move(cube, move)
    return cube


def get_corner(cube: dict, corner: str) -> set:
    """Get the colors at a corner position."""
    positions = {
        'UFR': [('U', 2), ('F', 1), ('R', 0)],
        'UFL': [('U', 3), ('F', 0), ('L', 1)],
        'UBR': [('U', 1), ('B', 0), ('R', 1)],
        'UBL': [('U', 0), ('B', 1), ('L', 0)],
        'DFR': [('D', 1), ('F', 2), ('R', 3)],
        'DFL': [('D', 0), ('F', 3), ('L', 2)],
        'DBR': [('D', 2), ('B', 3), ('R', 2)],
        'DBL': [('D', 3), ('B', 2), ('L', 3)]
    }
    return {cube[f][i] for f, i in positions[corner]}


def is_solved(cube: dict) -> bool:
    """Check if the cube is solved."""
    return all(len(set(cube[f])) == 1 for f in cube)


def is_valid_scramble(cube: dict) -> bool:
    """Check if the scramble has exactly 4 of each color."""
    colors = []
    for f in cube:
        colors.extend(cube[f])
    cnt = Counter(colors)
    return all(c == 4 for c in cnt.values()) and len(cnt) == 6


def bottom_done(cube: dict) -> bool:
    """Check if the bottom layer is complete."""
    return (cube['D'] == ['w'] * 4 and
            cube['F'][2] == cube['F'][3] and
            cube['R'][2] == cube['R'][3] and
            cube['B'][2] == cube['B'][3] and
            cube['L'][2] == cube['L'][3])


def yellow_positions(cube: dict) -> set:
    """Get positions where yellow is facing up."""
    positions = set()
    for i in range(4):
        if cube['U'][i] == 'y':
            positions.add(f'U{i}')
    for f in ['F', 'R', 'B', 'L']:
        for i in [0, 1]:
            if cube[f][i] == 'y':
                positions.add(f'{f}{i}')
    return positions


# =============================================================================
# SOLVER
# =============================================================================

class RubiksSolver:
    """Layer-by-layer 2x2 cube solver."""
    
    # OLL algorithms
    OLL_CASES = {
        frozenset({'U0', 'U1', 'U2', 'U3'}): ('Solved', []),
        frozenset({'B0', 'B1', 'F0', 'F1'}): ('H', ['R', 'R', 'U', 'U', 'R', 'U', 'U', 'R', 'R']),
        frozenset({'B0', 'L0', 'L1', 'F1'}): ('Pi', ['R', 'U', 'U', 'R', 'R', "U'", 'R', 'R', "U'", 'R', 'R', 'U', 'U', 'R']),
        frozenset({'U1', 'R0', 'F0', 'L0'}): ('Antisune', ['R', 'U', 'U', "R'", "U'", 'R', "U'", "R'"]),
        frozenset({'B1', 'R1', 'F1', 'U3'}): ('Sune', ['R', 'U', "R'", 'U', 'R', 'U', 'U', "R'"]),
        frozenset({'U0', 'R1', 'U2', 'F0'}): ('L', ['F', "R'", "F'", 'R', 'U', 'R', "U'", "R'"]),
        frozenset({'B1', 'U1', 'U2', 'F0'}): ('T', ['R', 'U', "R'", "U'", "R'", 'F', 'R', "F'"]),
        frozenset({'L0', 'L1', 'U1', 'U2'}): ('U', ['F', 'R', 'U', "R'", "U'", "F'"])
    }
    
    # PLL algorithms
    ADJ_ALG = ['R', "B'", 'R', 'F', 'F', "R'", 'B', 'R', 'F', 'F', 'R', 'R']
    YPERM_ALG = ['F', 'R', "U'", "R'", "U'", 'R', 'U', "R'", "F'", 'R', 'U', "R'", "U'", "R'", 'F', 'R', "F'"]
    
    def __init__(self, cube: dict):
        self.cube = {f: cube[f][:] for f in cube}
        self.moves = []
        self.oll_case = None
        self.pll_case = None
    
    def add_moves(self, moves: List[str]):
        """Apply and record moves."""
        for m in moves:
            self.cube = apply_move(self.cube, m)
            self.moves.append(m)
    
    def step1_white_on_bottom(self):
        """Get white on the D face."""
        step1_sequences = [
            ['R', 'U', "R'", 'R', 'U', "R'"],
            ["R'"],
            ['Y', 'R', 'U', "R'", 'R', 'U', "R'"],
            ["R'"],
            ['Y', 'R', 'U', "R'", 'R', 'U', "R'"],
            ["R'"],
            ['Y', 'R', 'U', "R'", 'R', 'U', "R'"],
            ["R'"],
            ["L'"],
        ]
        
        seq_idx = 0
        while 'w' not in self.cube['D'] and seq_idx < len(step1_sequences):
            self.add_moves(step1_sequences[seq_idx])
            seq_idx += 1
        
        # Orient so white is at D[1]
        y_count = 0
        while self.cube['D'][1] != 'w' and y_count < 4:
            self.add_moves(['Y'])
            y_count += 1
    
    def steps2_5_bottom_layer(self):
        """Solve the bottom layer corners."""
        for iteration in range(12):
            if bottom_done(self.cube):
                break
            
            P = self.cube['F'][2]  # Target color for this position
            found = None
            
            # Check top layer corners
            for cn in ['UFR', 'UFL', 'UBR', 'UBL']:
                if 'w' in get_corner(self.cube, cn) and P in get_corner(self.cube, cn):
                    found = (cn, 'top')
                    break
            
            # Check bottom layer (except DFR which is solved)
            if not found:
                for cn in ['DFL', 'DBL', 'DBR']:
                    if 'w' in get_corner(self.cube, cn) and P in get_corner(self.cube, cn):
                        found = (cn, 'bot')
                        break
            
            if not found:
                self.add_moves(['Y'])
                continue
            
            cn, layer = found
            
            # Extract from bottom if needed
            if layer == 'bot':
                if cn == 'DFL' and self.cube['D'][0] == 'w' and self.cube['F'][3] == P:
                    self.add_moves(['Y'])
                    continue
                if cn == 'DFL':
                    self.add_moves(["L'", 'U', 'L'])
                elif cn == 'DBL':
                    self.add_moves(["B'", "U'", 'B'])
                elif cn == 'DBR':
                    self.add_moves(['B', 'U', "B'"])
                
                # Find where it went in top layer
                for x in ['UFR', 'UFL', 'UBR', 'UBL']:
                    if 'w' in get_corner(self.cube, x) and P in get_corner(self.cube, x):
                        cn = x
                        break
            
            # Position corner at UFR
            if cn == 'UFL':
                self.add_moves(["U'"])
            elif cn == 'UBL':
                self.add_moves(['U', 'U'])
            elif cn == 'UBR':
                self.add_moves(['U'])
            
            # Insert based on orientation
            if self.cube['U'][2] == 'w':
                # Case 1b: white on top
                self.add_moves(['U', "L'", "U'", "U'", 'L', 'U', "L'", "U'", 'L'])
            elif self.cube['U'][2] == P:
                # Case 1c: front color on top
                self.add_moves(['U', "L'", "U'", "U'", 'L'])
                self.add_moves(['U', "L'", "U'", "U'", 'L', 'U', "L'", "U'", 'L'])
            elif self.cube['F'][1] == 'w':
                # Case 1a: white on front
                self.add_moves(['U', "L'", "U'", 'L'])
            
            if not bottom_done(self.cube):
                self.add_moves(['Y'])
    
    def step6_oll(self):
        """Orient Last Layer - get all yellow on top."""
        yp = yellow_positions(self.cube)
        case, alg = self.OLL_CASES.get(frozenset(yp), ('Unknown', []))
        
        # Try rotations if not recognized
        for _ in range(4):
            if case != 'Unknown':
                break
            self.add_moves(['Y'])
            yp = yellow_positions(self.cube)
            case, alg = self.OLL_CASES.get(frozenset(yp), ('Unknown', []))
        
        self.oll_case = case
        if alg:
            self.add_moves(alg)
    
    def step7_pll(self):
        """Permute Last Layer - position corners correctly."""
        done = False
        
        for ys in range(4):
            if done:
                break
            for up in range(4):
                if done:
                    break
                for pll in ['none', 'adj', 'adj2', 'yperm']:
                    if done:
                        break
                    for ua in range(4):
                        # Test this combination
                        t = {f: self.cube[f][:] for f in self.cube}
                        for _ in range(ys):
                            t = apply_move(t, 'Y')
                        for _ in range(up):
                            t = apply_move(t, 'U')
                        if pll == 'adj':
                            t = apply_moves(t, self.ADJ_ALG)
                        elif pll == 'adj2':
                            t = apply_moves(t, self.ADJ_ALG)
                            t = apply_moves(t, self.ADJ_ALG)
                        elif pll == 'yperm':
                            t = apply_moves(t, self.YPERM_ALG)
                        for _ in range(ua):
                            t = apply_move(t, 'U')
                        
                        if is_solved(t):
                            # Apply the winning combination
                            for _ in range(ys):
                                self.add_moves(['Y'])
                            for _ in range(up):
                                self.add_moves(['U'])
                            if pll == 'adj':
                                self.add_moves(self.ADJ_ALG)
                                self.pll_case = 'Adjacent'
                            elif pll == 'adj2':
                                self.add_moves(self.ADJ_ALG)
                                self.add_moves(self.ADJ_ALG)
                                self.pll_case = 'Adjacent x2'
                            elif pll == 'yperm':
                                self.add_moves(self.YPERM_ALG)
                                self.pll_case = 'Y-perm'
                            else:
                                self.pll_case = 'None'
                            for _ in range(ua):
                                self.add_moves(['U'])
                            done = True
                            break
    
    def solve(self) -> dict:
        """Run the full solve."""
        self.step1_white_on_bottom()
        self.steps2_5_bottom_layer()
        self.step6_oll()
        self.step7_pll()
        
        return {
            'solved': is_solved(self.cube),
            'moves': self.moves,
            'move_count': len(self.moves),
            'oll_case': self.oll_case,
            'pll_case': self.pll_case,
            'final_state': self.cube
        }


# =============================================================================
# TEST SCRAMBLES
# =============================================================================

TEST_SCRAMBLES = [
    {"U": ["g", "r", "o", "y"], "F": ["g", "g", "b", "r"], "R": ["w", "w", "r", "w"], "L": ["y", "r", "b", "o"], "B": ["g", "o", "b", "b"], "D": ["w", "o", "y", "y"]},
    {"U": ["r", "r", "w", "b"], "F": ["r", "b", "y", "o"], "R": ["o", "g", "o", "r"], "L": ["g", "w", "y", "o"], "B": ["y", "w", "b", "w"], "D": ["g", "b", "g", "y"]},
    {"U": ["o", "r", "w", "b"], "F": ["w", "r", "g", "g"], "R": ["b", "w", "b", "y"], "L": ["w", "o", "y", "o"], "B": ["g", "g", "b", "y"], "D": ["r", "o", "r", "y"]},
    {"U": ["o", "w", "y", "w"], "F": ["b", "r", "g", "y"], "R": ["g", "o", "o", "w"], "L": ["b", "r", "b", "o"], "B": ["g", "w", "b", "g"], "D": ["r", "r", "y", "y"]},
    {"U": ["r", "b", "o", "b"], "F": ["w", "g", "g", "g"], "R": ["w", "r", "g", "w"], "L": ["w", "o", "y", "o"], "B": ["y", "b", "b", "y"], "D": ["r", "r", "o", "y"]},
    {"U": ["b", "w", "g", "b"], "F": ["r", "r", "g", "g"], "R": ["w", "b", "y", "r"], "L": ["y", "w", "w", "o"], "B": ["o", "r", "b", "o"], "D": ["o", "y", "g", "y"]},
    {"U": ["w", "g", "b", "r"], "F": ["w", "r", "o", "r"], "R": ["y", "w", "g", "g"], "L": ["o", "b", "g", "o"], "B": ["o", "b", "b", "w"], "D": ["y", "y", "r", "y"]},
    {"U": ["w", "g", "w", "b"], "F": ["y", "r", "w", "w"], "R": ["b", "y", "o", "o"], "L": ["r", "r", "o", "o"], "B": ["r", "g", "b", "g"], "D": ["g", "b", "y", "y"]},
    {"U": ["b", "b", "g", "r"], "F": ["y", "w", "y", "g"], "R": ["o", "o", "g", "r"], "L": ["r", "g", "r", "o"], "B": ["w", "w", "b", "y"], "D": ["w", "b", "o", "y"]},
    {"U": ["w", "r", "b", "w"], "F": ["r", "o", "b", "y"], "R": ["w", "g", "g", "r"], "L": ["g", "g", "b", "o"], "B": ["y", "o", "b", "y"], "D": ["r", "w", "o", "y"]},
]


def run_benchmark(scrambles: List[dict] = None) -> dict:
    """Run solver on all scrambles and report results."""
    if scrambles is None:
        scrambles = TEST_SCRAMBLES
    
    results = {
        'total': len(scrambles),
        'solved': 0,
        'failed': 0,
        'invalid': 0,
        'details': []
    }
    
    for i, scramble in enumerate(scrambles):
        print(f"Solving scramble {i+1}/{len(scrambles)}...", end=" ")
        
        if not is_valid_scramble(scramble):
            print("INVALID")
            results['invalid'] += 1
            continue
        
        solver = RubiksSolver(scramble)
        result = solver.solve()
        
        if result['solved']:
            print(f"✓ ({result['move_count']} moves, OLL: {result['oll_case']}, PLL: {result['pll_case']})")
            results['solved'] += 1
        else:
            print("✗ FAILED")
            results['failed'] += 1
        
        results['details'].append({
            'scramble': scramble,
            'solved': result['solved'],
            'moves': result['move_count'],
            'oll': result['oll_case'],
            'pll': result['pll_case']
        })
    
    return results


def main():
    if len(sys.argv) > 1:
        # Solve a specific scramble
        try:
            scramble = json.loads(sys.argv[1])
            if not is_valid_scramble(scramble):
                print("Invalid scramble - each color must appear exactly 4 times")
                sys.exit(1)
            
            solver = RubiksSolver(scramble)
            result = solver.solve()
            
            print(f"SCRAMBLE: {scramble}")
            print(f"SOLVED: {result['solved']}")
            print(f"OLL: {result['oll_case']}")
            print(f"PLL: {result['pll_case']}")
            print(f"MOVES ({result['move_count']}): {' '.join(result['moves'])}")
            print(f"FINAL: {result['final_state']}")
            
        except json.JSONDecodeError:
            print("Invalid JSON input")
            sys.exit(1)
    else:
        # Run benchmark
        print("=" * 60)
        print("2x2 Rubik's Cube Solver Benchmark")
        print("=" * 60)
        
        results = run_benchmark()
        
        print("\n" + "=" * 60)
        print("RESULTS")
        print("=" * 60)
        print(f"Total: {results['total']}")
        print(f"Solved: {results['solved']}")
        print(f"Failed: {results['failed']}")
        print(f"Invalid: {results['invalid']}")
        print(f"Success rate: {results['solved'] / (results['total'] - results['invalid']) * 100:.1f}%")


if __name__ == "__main__":
    main()
