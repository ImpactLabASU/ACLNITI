#!/usr/bin/env python3
"""
2x2 Rubik's Cube Solver Benchmark Tool

This script:
1. Teaches a Claude model how to solve 2x2 Rubik's cubes using a step-by-step method
2. Tests the model on a set of scrambles
3. Reports success/failure statistics

Usage:
    python rubiks_2x2_benchmark.py --api-key YOUR_API_KEY [--model claude-sonnet-4-20250514] [--num-scrambles 50]

Requirements:
    pip install anthropic
"""

import argparse
import json
import time
import random
from typing import Optional, List
from collections import Counter

try:
    import anthropic
except ImportError:
    print("Please install anthropic: pip install anthropic")
    exit(1)
    
    
    
applyMoveCode = """\n def apply_move(cube: dict, move: str) -> dict:
    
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
    elif move == "Y'":
        c['F'], c['R'], c['B'], c['L'] = cube['R'][:], cube['B'][:], cube['L'][:], cube['F'][:]
        c['U'] = [cube['U'][3], cube['U'][0], cube['U'][1], cube['U'][2]]
        c['D'] = [cube['D'][1], cube['D'][2], cube['D'][3], cube['D'][0]]
    
    return c \n"""    


# =============================================================================
# TUTORIAL CONTENT - This teaches the model how to solve
# =============================================================================

TUTORIAL_PROMPT = '''I'm going to teach you a step-by-step method to solve a 2x2 Rubik's cube. Please learn this method carefully.

## Face Indexing
Each face has 4 stickers indexed as:
```
0 | 1
-----
3 | 2
```

## Color Scheme
- White (w) opposite Yellow (y)
- Red (r) opposite Orange (o)  
- Blue (b) opposite Green (g)
- White on bottom, Yellow on top when solved

## Moves
- R, R' = Right face clockwise/counterclockwise
- U, U' = Up face clockwise/counterclockwise
- F, F' = Front face clockwise/counterclockwise
- L, L' = Left face clockwise/counterclockwise
- B, B' = Back face clockwise/counterclockwise
- Y = Rotate entire cube (F->L->B->R->F)

To simulate the cube use the apply_move code provided below:

{applyMoveCode}

## The 7-Step Method

### Step 1: Get white on bottom
Apply R U R' R U R' until white appears on D face. If needed, add R' and repeat.
Then use Y rotations to position white at D[1].

### Steps 2-5: Solve bottom layer (one corner at a time)
For each position, find a corner with white AND the front color (P = F[2]).
- If corner is in top layer at UFR: check orientation
- If corner is elsewhere in top: use U moves to bring to UFR
- If corner is in bottom but wrong: extract it first

Corner insertion cases:
- Case 1a (white on F[1]): U L' U' L
- Case 1b (white on U[2]): U L' U'2 L U L' U' L  
- Case 1c (white on R[0]): U L' U'2 L then Case 1b

After inserting each corner, do Y to move to next position.

### Step 6: OLL (Orient Last Layer)
Get all yellow on top. Recognize pattern and apply algorithm:
- Solved: All yellow on U - skip
- H: Yellow on F[0],F[1],B[0],B[1] → R2 U2 R U2 R2
- Pi: Yellow on F[1],B[0],L[0],L[1] → R U2 R2 U' R2 U' R2 U2 R
- Antisune: Yellow on U[1],F[0],R[0],L[0] → R U2 R' U' R U' R'
- Sune: Yellow on U[3],F[1],R[1],B[1] → R U R' U R U2 R'
- L: Yellow on U[0],U[2],F[0],R[1] → F R' F' R U R U' R'
- T: Yellow on U[1],U[2],F[0],B[1] → R U R' U' R' F R F'
- U: Yellow on U[1],U[2],L[0],L[1] → F R U R' U' F'

### Step 7: PLL (Permute Last Layer)
Position the corners correctly:
- None needed: Already solved
- Adjacent swap: R B' R F2 R' B R F2 R2 (may need twice)
- Y-perm (diagonal): F R U' R' U' R U R' F' R U R' U' R' F R F'

Add final U moves to align.

## Input Format
Scrambles will be given as: U:[a,b,c,d] F:[...] R:[...] L:[...] B:[...] D:[...]

## IMPORTANT: Output Format
When you solve a cube, you MUST output your solution in this exact format:
```
SOLUTION: [list of moves separated by spaces]
```

For example:
```
SOLUTION: R U R' Y U L' U' L R U2 R' U' R U' R'
```

This allows me to verify your solution by applying the moves. Only use these moves: R, R', U, U', F, F', L, L', B, B', Y

Now I understand the method. Give me a scramble and I'll solve it!'''


# =============================================================================
# CUBE SIMULATION (for verification)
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


def is_solved(cube: dict) -> bool:
    """Check if the cube is solved (each face has one color)."""
    return all(len(set(cube[f])) == 1 for f in cube)


def is_valid_scramble(cube: dict) -> bool:
    """Check if the scramble has exactly 4 of each color."""
    colors = []
    for f in cube:
        colors.extend(cube[f])
    cnt = Counter(colors)
    return all(c == 4 for c in cnt.values()) and len(cnt) == 6


def generate_random_scramble() -> dict:
    """Generate a random valid scramble."""
    # Start with solved cube
    cube = {
        'U': ['y', 'y', 'y', 'y'],
        'F': ['r', 'r', 'r', 'r'],
        'R': ['g', 'g', 'g', 'g'],
        'L': ['b', 'b', 'b', 'b'],
        'B': ['o', 'o', 'o', 'o'],
        'D': ['w', 'w', 'w', 'w']
    }
    
    # Apply random moves
    moves = ['R', "R'", 'U', "U'", 'F', "F'", 'B', "B'", 'L', "L'"]
    for _ in range(random.randint(15, 25)):
        cube = apply_move(cube, random.choice(moves))
    
    return cube


def cube_to_string(cube: dict) -> str:
    """Convert cube state to input format string."""
    return f"U:{cube['U']} F:{cube['F']} R:{cube['R']} L:{cube['L']} B:{cube['B']} D:{cube['D']}"


# =============================================================================
# TEST SCRAMBLES (the 50 scrambles from our sessions)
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
    {"U": ["r", "r", "g", "w"], "F": ["g", "o", "w", "w"], "R": ["y", "y", "y", "b"], "L": ["g", "o", "b", "o"], "B": ["b", "w", "b", "g"], "D": ["o", "r", "r", "y"]},
    {"U": ["w", "b", "r", "o"], "F": ["w", "g", "r", "r"], "R": ["y", "w", "y", "g"], "L": ["o", "g", "y", "o"], "B": ["r", "b", "b", "o"], "D": ["b", "w", "g", "y"]},
    {"U": ["y", "b", "g", "r"], "F": ["b", "y", "g", "r"], "R": ["r", "o", "w", "o"], "L": ["o", "y", "b", "o"], "B": ["w", "g", "b", "r"], "D": ["w", "w", "g", "y"]},
    {"U": ["y", "r", "b", "w"], "F": ["o", "w", "w", "y"], "R": ["r", "y", "o", "r"], "L": ["o", "b", "r", "o"], "B": ["b", "g", "b", "w"], "D": ["g", "g", "g", "y"]},
    {"U": ["g", "r", "b", "w"], "F": ["r", "o", "b", "o"], "R": ["w", "b", "o", "y"], "L": ["r", "g", "g", "o"], "B": ["w", "y", "b", "g"], "D": ["w", "r", "y", "y"]},
    {"U": ["b", "o", "y", "r"], "F": ["g", "b", "o", "y"], "R": ["r", "w", "r", "w"], "L": ["r", "w", "g", "o"], "B": ["b", "w", "b", "y"], "D": ["o", "g", "g", "y"]},
    {"U": ["r", "g", "b", "o"], "F": ["w", "o", "r", "r"], "R": ["w", "o", "b", "g"], "L": ["w", "g", "g", "o"], "B": ["y", "b", "b", "y"], "D": ["y", "w", "r", "y"]},
    {"U": ["y", "g", "b", "g"], "F": ["o", "o", "g", "b"], "R": ["w", "r", "r", "r"], "L": ["o", "w", "r", "o"], "B": ["w", "g", "b", "w"], "D": ["y", "y", "b", "y"]},
    {"U": ["g", "y", "o", "r"], "F": ["w", "w", "g", "r"], "R": ["b", "b", "y", "o"], "L": ["g", "y", "r", "w"], "B": ["o", "b", "r", "y"], "D": ["g", "o", "b", "w"]},
    {"U": ["r", "b", "o", "y"], "F": ["g", "w", "y", "r"], "R": ["w", "o", "b", "g"], "L": ["y", "g", "r", "o"], "B": ["w", "b", "y", "b"], "D": ["r", "g", "o", "w"]},
    {"U": ["y", "r", "b", "o"], "F": ["g", "y", "r", "w"], "R": ["b", "g", "o", "w"], "L": ["o", "r", "w", "y"], "B": ["b", "g", "r", "b"], "D": ["o", "y", "g", "w"]},
    {"U": ["w", "o", "g", "b"], "F": ["r", "y", "o", "g"], "R": ["b", "r", "w", "y"], "L": ["g", "o", "y", "b"], "B": ["w", "r", "o", "g"], "D": ["b", "y", "r", "w"]},
    {"U": ["o", "g", "r", "w"], "F": ["y", "b", "g", "o"], "R": ["r", "w", "b", "y"], "L": ["b", "g", "o", "r"], "B": ["y", "w", "g", "b"], "D": ["o", "r", "y", "w"]},
    {"U": ["b", "r", "w", "g"], "F": ["o", "y", "r", "b"], "R": ["g", "o", "y", "w"], "L": ["r", "b", "g", "y"], "B": ["o", "w", "b", "r"], "D": ["y", "g", "w", "o"]},
    {"U": ["y", "w", "o", "g"], "F": ["r", "b", "w", "y"], "R": ["o", "g", "r", "b"], "L": ["w", "y", "b", "o"], "B": ["g", "r", "y", "w"], "D": ["b", "o", "g", "r"]},
    {"U": ["g", "o", "y", "r"], "F": ["b", "w", "o", "g"], "R": ["y", "r", "w", "b"], "L": ["o", "g", "r", "y"], "B": ["w", "b", "g", "o"], "D": ["r", "y", "b", "w"]},
    {"U": ["r", "g", "b", "o"], "F": ["w", "y", "g", "r"], "R": ["o", "b", "y", "w"], "L": ["g", "r", "o", "b"], "B": ["y", "w", "r", "g"], "D": ["b", "o", "w", "y"]},
    {"U": ["o", "b", "g", "y"], "F": ["r", "w", "b", "o"], "R": ["g", "y", "r", "w"], "L": ["b", "o", "y", "g"], "B": ["w", "r", "o", "b"], "D": ["y", "g", "w", "r"]},
    {"U": ["w", "y", "r", "b"], "F": ["g", "o", "y", "w"], "R": ["b", "r", "g", "o"], "L": ["y", "w", "o", "r"], "B": ["o", "g", "b", "y"], "D": ["r", "b", "w", "g"]},
    {"U": ["b", "g", "o", "w"], "F": ["y", "r", "w", "b"], "R": ["r", "o", "g", "y"], "L": ["o", "b", "r", "g"], "B": ["w", "y", "o", "r"], "D": ["g", "w", "b", "y"]},
    {"U": ["g", "w", "r", "o"], "F": ["b", "y", "o", "g"], "R": ["r", "b", "w", "y"], "L": ["o", "g", "y", "r"], "B": ["w", "o", "b", "g"], "D": ["y", "r", "b", "w"]},
    {"U": ["r", "o", "g", "b"], "F": ["w", "g", "r", "y"], "R": ["o", "w", "b", "g"], "L": ["y", "r", "o", "b"], "B": ["g", "b", "y", "w"], "D": ["o", "y", "w", "r"]},
    {"U": ["y", "b", "w", "g"], "F": ["o", "r", "g", "b"], "R": ["w", "y", "o", "r"], "L": ["b", "g", "r", "w"], "B": ["r", "o", "y", "b"], "D": ["g", "w", "o", "y"]},
    {"U": ["o", "r", "y", "w"], "F": ["g", "b", "r", "o"], "R": ["b", "g", "y", "w"], "L": ["r", "o", "w", "y"], "B": ["y", "w", "g", "b"], "D": ["b", "r", "o", "g"]},
    {"U": ["b", "w", "o", "r"], "F": ["g", "y", "w", "b"], "R": ["r", "g", "b", "o"], "L": ["y", "o", "g", "w"], "B": ["o", "r", "y", "g"], "D": ["w", "b", "r", "y"]},
    {"U": ["w", "g", "r", "y"], "F": ["o", "b", "g", "w"], "R": ["b", "r", "o", "y"], "L": ["g", "w", "y", "b"], "B": ["r", "o", "w", "g"], "D": ["y", "b", "o", "r"]},
    {"U": ["r", "y", "o", "g"], "F": ["b", "w", "r", "o"], "R": ["g", "b", "y", "w"], "L": ["o", "r", "g", "y"], "B": ["w", "g", "b", "r"], "D": ["o", "y", "w", "b"]},
    {"U": ["g", "o", "w", "b"], "F": ["r", "g", "o", "y"], "R": ["y", "w", "b", "r"], "L": ["b", "y", "r", "o"], "B": ["o", "b", "g", "w"], "D": ["w", "r", "y", "g"]},
    {"U": ["y", "b", "g", "r"], "F": ["w", "o", "b", "g"], "R": ["o", "r", "w", "b"], "L": ["r", "g", "o", "w"], "B": ["b", "y", "r", "o"], "D": ["g", "w", "y", "y"]},
    {"U": ["o", "w", "r", "g"], "F": ["y", "b", "w", "o"], "R": ["b", "g", "r", "y"], "L": ["w", "o", "b", "r"], "B": ["g", "r", "o", "b"], "D": ["y", "g", "w", "y"]},
    {"U": ["b", "r", "g", "o"], "F": ["w", "y", "o", "b"], "R": ["r", "o", "w", "g"], "L": ["g", "b", "y", "w"], "B": ["y", "g", "r", "o"], "D": ["b", "w", "r", "y"]},
    {"U": ["g", "w", "o", "y"], "F": ["r", "b", "g", "w"], "R": ["o", "y", "b", "r"], "L": ["b", "g", "w", "o"], "B": ["w", "o", "y", "b"], "D": ["r", "g", "y", "r"]},
    {"U": ["r", "g", "y", "b"], "F": ["o", "w", "r", "g"], "R": ["w", "b", "o", "y"], "L": ["g", "r", "b", "w"], "B": ["b", "y", "o", "r"], "D": ["o", "y", "w", "g"]},
    {"U": ["w", "o", "b", "r"], "F": ["g", "r", "w", "y"], "R": ["y", "g", "r", "b"], "L": ["o", "w", "g", "b"], "B": ["r", "b", "o", "y"], "D": ["w", "o", "y", "g"]},
    {"U": ["y", "b", "r", "g"], "F": ["b", "o", "y", "w"], "R": ["g", "w", "b", "o"], "L": ["r", "y", "o", "g"], "B": ["o", "r", "w", "b"], "D": ["g", "r", "w", "y"]},
    {"U": ["o", "y", "g", "w"], "F": ["r", "g", "b", "o"], "R": ["b", "r", "y", "w"], "L": ["w", "o", "r", "y"], "B": ["g", "w", "o", "b"], "D": ["b", "y", "g", "r"]},
    {"U": ["g", "r", "w", "b"], "F": ["y", "o", "g", "r"], "R": ["o", "w", "r", "y"], "L": ["b", "b", "w", "g"], "B": ["o", "y", "b", "w"], "D": ["r", "g", "o", "y"]},
    {"U": ["r", "w", "b", "o"], "F": ["g", "g", "y", "w"], "R": ["b", "y", "o", "r"], "L": ["o", "r", "g", "b"], "B": ["w", "o", "r", "y"], "D": ["y", "b", "w", "g"]},
    {"U": ["w", "b", "o", "g"], "F": ["r", "y", "r", "b"], "R": ["y", "o", "g", "w"], "L": ["g", "w", "b", "o"], "B": ["b", "r", "y", "g"], "D": ["o", "w", "r", "y"]},
    {"U": ["b", "o", "g", "r"], "F": ["w", "r", "o", "y"], "R": ["g", "b", "y", "o"], "L": ["y", "g", "w", "r"], "B": ["r", "w", "b", "o"], "D": ["w", "y", "g", "b"]},
]


# =============================================================================
# API INTERACTION
# =============================================================================

class RubiksBenchmark:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.results = []
    
    def teach_model(self) -> str:
        """Send the tutorial to the model and get acknowledgment."""
        print(f"Teaching {self.model} the solving method...")
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            messages=[
                {"role": "user", "content": TUTORIAL_PROMPT}
            ]
        )
        
        return response.content[0].text
    
    def extract_moves(self, response_text: str) -> List[str]:
        """Extract move sequence from model response."""
        import re
        
        # Priority patterns - look for explicit solution format first
        patterns = [
            r"SOLUTION[:\s]+([RULBFYD'2\s]+)",  # Our requested format
            r"Solution[:\s]+([RULBFYD'2\s]+)",
            r"solution[:\s]+([RULBFYD'2\s]+)",
            r"Moves[:\s]+([RULBFYD'2\s]+)",
            r"moves[:\s]+([RULBFYD'2\s]+)",
            r"`([RULBFYD'2\s]{10,})`",  # Code blocks with moves
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response_text, re.IGNORECASE)
            if match:
                move_str = match.group(1).strip()
                moves = self.parse_move_string(move_str)
                if len(moves) >= 3:  # Must have at least a few moves
                    return moves
        
        # Fallback: try to find any sequence of valid moves in the text
        # Look for lines that are mostly moves
        lines = response_text.split('\n')
        for line in lines:
            # Skip lines that are clearly not move sequences
            if len(line) > 200:  # Too long to be just moves
                continue
            moves = self.parse_move_string(line)
            if len(moves) >= 5:  # At least 5 moves to be considered a solution
                return moves
        
        return []
    
    def parse_move_string(self, move_str: str) -> List[str]:
        """Parse a string of moves into a list."""
        import re
        
        # Handle move notation: R, R', R2, U, U', U2, etc.
        # Also handle Y rotations
        moves = []
        
        # Split by spaces and process each token
        tokens = move_str.replace(',', ' ').split()
        
        valid_faces = {'R', 'L', 'U', 'D', 'F', 'B', 'Y'}
        
        for token in tokens:
            token = token.strip()
            if not token:
                continue
            
            # Check for valid move patterns
            if len(token) >= 1 and token[0].upper() in valid_faces:
                base = token[0].upper()
                
                if len(token) == 1:
                    moves.append(base)
                elif len(token) == 2:
                    if token[1] == "'":
                        moves.append(f"{base}'")
                    elif token[1] == "2":
                        moves.extend([base, base])
                    elif token[1] == "'":  # Handle different apostrophe
                        moves.append(f"{base}'")
                elif len(token) == 3 and token[1:] in ["'2", "2'"]:
                    # Handle U'2 style notation (means U' twice)
                    moves.extend([f"{base}'", f"{base}'"])
        
        return moves
    
    def verify_solution(self, scramble: dict, moves: List[str]) -> bool:
        """Apply moves to scramble and check if solved."""
        cube = {f: scramble[f][:] for f in scramble}
        
        for move in moves:
            cube = apply_move(cube, move)
        
        return is_solved(cube)
    
    def solve_scramble(self, scramble: dict, conversation_history: list) -> dict:
        """Ask the model to solve a scramble."""
        scramble_str = f"Solve this one. U:{scramble['U']} F:{scramble['F']} R:{scramble['R']} L:{scramble['L']} B:{scramble['B']} D:{scramble['D']}"
        
        messages = conversation_history + [{"role": "user", "content": scramble_str}]
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=messages
        )
        
        response_text = response.content[0].text
        
        # Extract moves from response
        moves = self.extract_moves(response_text)
        
        # Verify solution by actually applying moves
        if moves:
            actually_solved = self.verify_solution(scramble, moves)
        else:
            actually_solved = False
        
        # Also check what the model claims
        claims_solved = "SOLVED: True" in response_text or "Solved!" in response_text or "✓" in response_text
        
        return {
            "scramble": scramble,
            "response": response_text,
            "extracted_moves": moves,
            "move_count": len(moves),
            "actually_solved": actually_solved,
            "claims_solved": claims_solved,
            "assistant_message": {"role": "assistant", "content": response_text}
        }
    
    def run_benchmark(self, scrambles: list = None, num_scrambles: int = 50) -> dict:
        """Run the full benchmark."""
        if scrambles is None:
            scrambles = TEST_SCRAMBLES[:num_scrambles]
        
        # First, teach the model
        tutorial_response = self.teach_model()
        print(f"Model acknowledged: {tutorial_response[:200]}...")
        
        # Build conversation history starting with tutorial
        conversation_history = [
            {"role": "user", "content": TUTORIAL_PROMPT},
            {"role": "assistant", "content": tutorial_response}
        ]
        
        # Run through scrambles
        successful = 0
        failed = 0
        
        for i, scramble in enumerate(scrambles):
            print(f"\nSolving scramble {i+1}/{len(scrambles)}...")
            
            # Validate scramble
            if not is_valid_scramble(scramble):
                print(f"  Skipping invalid scramble")
                continue
            
            try:
                result = self.solve_scramble(scramble, conversation_history)
                self.results.append(result)
                
                if result["actually_solved"]:
                    successful += 1
                    print(f"  ✓ Verified solved! ({result['move_count']} moves)")
                else:
                    failed += 1
                    if result["claims_solved"]:
                        print(f"  ✗ CLAIMED solved but verification FAILED ({result['move_count']} moves extracted)")
                    else:
                        print(f"  ✗ Failed ({result['move_count']} moves extracted)")
                
                # Add to conversation history for context
                conversation_history.append({"role": "user", "content": f"Solve this one. U:{scramble['U']} F:{scramble['F']} R:{scramble['R']} L:{scramble['L']} B:{scramble['B']} D:{scramble['D']}"})
                conversation_history.append(result["assistant_message"])
                
                # Trim history if too long (keep tutorial + last 10 solves)
                if len(conversation_history) > 22:
                    conversation_history = conversation_history[:2] + conversation_history[-20:]
                
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"  Error: {e}")
                failed += 1
        
        return {
            "model": self.model,
            "total": len(scrambles),
            "successful": successful,
            "failed": failed,
            "success_rate": successful / len(scrambles) * 100 if scrambles else 0,
            "results": self.results
        }


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Benchmark Claude models on 2x2 Rubik's cube solving")
    parser.add_argument("--api-key", required=True, help="Anthropic API key")
    parser.add_argument("--model", default="claude-sonnet-4-20250514", help="Model to test")
    parser.add_argument("--num-scrambles", type=int, default=50, help="Number of scrambles to test")
    parser.add_argument("--output", default="benchmark_results.json", help="Output file for results")
    parser.add_argument("--random", action="store_true", help="Use random scrambles instead of test set")
    
    args = parser.parse_args()
    
    print(f"=" * 60)
    print(f"2x2 Rubik's Cube Benchmark")
    print(f"Model: {args.model}")
    print(f"Scrambles: {args.num_scrambles}")
    print(f"=" * 60)
    
    benchmark = RubiksBenchmark(api_key=args.api_key, model=args.model)
    
    if args.random:
        scrambles = [generate_random_scramble() for _ in range(args.num_scrambles)]
    else:
        scrambles = TEST_SCRAMBLES[:args.num_scrambles]
    
    results = benchmark.run_benchmark(scrambles=scrambles)
    
    print(f"\n" + "=" * 60)
    print(f"RESULTS")
    print(f"=" * 60)
    print(f"Model: {results['model']}")
    print(f"Total scrambles: {results['total']}")
    print(f"Successful: {results['successful']}")
    print(f"Failed: {results['failed']}")
    print(f"Success rate: {results['success_rate']:.1f}%")
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump({
            "model": results["model"],
            "total": results["total"],
            "successful": results["successful"],
            "failed": results["failed"],
            "success_rate": results["success_rate"],
            # Include detailed results with verification
            "scramble_results": [{
                "scramble": r["scramble"], 
                "actually_solved": r["actually_solved"],
                "claims_solved": r["claims_solved"],
                "move_count": r["move_count"],
                "extracted_moves": r["extracted_moves"]
            } for r in results["results"]]
        }, f, indent=2)
    
    print(f"\nResults saved to {args.output}")


if __name__ == "__main__":
    main()
