#!/usr/bin/env python3
"""
2x2 Rubik's Cube Interactive Tutorial Benchmark (Llama Version)

This script teaches a Llama model step-by-step with verification challenges.
Supports multiple Llama API providers:
- Together AI (default)
- Fireworks AI
- Groq
- Ollama (local)

Usage:
    # Together AI
    python rubiks_2x2_llama_benchmark.py --api-key YOUR_KEY --provider together --model meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8
    
    # Groq
    python rubiks_2x2_llama_benchmark.py --api-key YOUR_KEY --provider groq --model llama-4-scout-17b-16e-instruct
    
    # Fireworks
    python rubiks_2x2_llama_benchmark.py --api-key YOUR_KEY --provider fireworks --model accounts/fireworks/models/llama4-maverick-instruct-basic
    
    # Ollama (local, no API key needed)
    python rubiks_2x2_llama_benchmark.py --provider ollama --model llama4

Requirements:
    pip install openai requests
    
    
"""

import argparse
import json
import random
import re
import time
from typing import List, Dict, Tuple, Optional
from collections import Counter
import pdb

try:
    import openai
except ImportError:
    print("Please install openai: pip install openai")
    exit(1)

try:
    import requests
except ImportError:
    print("Please install requests: pip install requests")
    exit(1)


# =============================================================================
# CUBE OPERATIONS
# =============================================================================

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
    elif move == "Y'":
        c['F'], c['R'], c['B'], c['L'] = cube['R'][:], cube['B'][:], cube['L'][:], cube['F'][:]
        c['U'] = [cube['U'][3], cube['U'][0], cube['U'][1], cube['U'][2]]
        c['D'] = [cube['D'][1], cube['D'][2], cube['D'][3], cube['D'][0]]
    
    return c


def apply_moves(cube: dict, moves: List[str]) -> dict:
    """Apply a sequence of moves."""
    for move in moves:
        cube = apply_move(cube, move)
    return cube


def get_corner_colors(cube: dict, corner: str) -> set:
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


def generate_random_scramble() -> Tuple[dict, List[str]]:
    """Generate a random valid scramble and return the moves used."""
    cube = {
        'U': ['y', 'y', 'y', 'y'],
        'F': ['r', 'r', 'r', 'r'],
        'R': ['g', 'g', 'g', 'g'],
        'L': ['b', 'b', 'b', 'b'],
        'B': ['o', 'o', 'o', 'o'],
        'D': ['w', 'w', 'w', 'w']
    }
    
    possible_moves = ['R', "R'", 'U', "U'", 'F', "F'", 'B', "B'", 'L', "L'"]
    scramble_moves = []
    
    for _ in range(random.randint(15, 25)):
        rand_move = random.choice(possible_moves)
        scramble_moves.append(rand_move)
        cube = apply_move(cube, rand_move)
    
    return cube, scramble_moves


def cube_to_string(cube: dict) -> str:
    """Convert cube state to string format."""
    return f"U:{cube['U']} F:{cube['F']} R:{cube['R']} L:{cube['L']} B:{cube['B']} D:{cube['D']}"




# =============================================================================
# TEST SCRAMBLES (50 scrambles)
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





def Step5_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    
    if cube['R'][3] == cube['R'][2] and cube['D'][1] == cube['D'][2]:
        return True
    
    return False    
    
        

def whiteP_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    P = cube['F'][2]  # or could use F[3] since they should match after step 1
    
    # Top layer corners
    top_corners = [
        {cube['U'][2], cube['F'][1], cube['R'][0]},  # UFR
        {cube['U'][3], cube['F'][0], cube['L'][1]},  # UFL
        {cube['U'][1], cube['B'][0], cube['R'][1]},  # UBR
        {cube['U'][0], cube['B'][1], cube['L'][0]},  # UBL
    ]
    
    # Check if any top corner contains BOTH white and P
    for corner in top_corners:
        if 'w' in corner and P in corner:
            return True
    
    return False
    
    
def whitePUFR_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    P = cube['F'][2]  # or could use F[3] since they should match after step 1
    
    # Top layer corners
    top_corners = [
        {cube['U'][2], cube['F'][1], cube['R'][0]},  # UFR
    ]
    
    # Check if any top corner contains BOTH white and P
    for corner in top_corners:
        if 'w' in corner and P in corner:
            return True
    
    return False    


def whitePDFL_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    P = cube['F'][2]  # or could use F[3] since they should match after step 1
    
    # Top layer corners
    top_corners = [
        {cube['D'][0], cube['F'][3], cube['L'][2]},  # DFL
    ]
    
    # Check if any top corner contains BOTH white and P
    #for corner in top_corners:
    #pdb.set_trace()
    if 'w' in top_corners[0] and P in top_corners[0]:
        return True
    
    return False    


def bottom_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    return (cube['D'] == ['w', 'w', 'w', 'w'] and
            cube['F'][2] == cube['F'][3] and
            cube['R'][2] == cube['R'][3] and
            cube['B'][2] == cube['B'][3] and
            cube['L'][2] == cube['L'][3])


# =============================================================================
# RESPONSE PARSING
# =============================================================================

def parse_corner_response(response: str) -> Dict[str, set]:
    """Parse corner identification from response."""
    corners = {}
    corner_names = ['UFR', 'UFL', 'UBR', 'UBL', 'DFR', 'DFL', 'DBR', 'DBL']
    
    for corner in corner_names:
        patterns = [
            rf'{corner}[:\s=]+[\{{\[]?([rwbogyRWBOGY,\s]+)[\}}\]]?',
            rf'{corner}[:\s=]+([rwbogyRWBOGY]+(?:[,\s]+[rwbogyRWBOGY]+)*)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                colors_str = match.group(1).lower()
                colors = set(re.findall(r'[rwbogy]', colors_str))
                if len(colors) == 3:
                    corners[corner] = colors
                    break
    
    return corners
    
    
    
    
    
    
def parse_cube_state(response: str) -> Optional[dict]:
    """Parse cube state from response."""
    if '</think>' in response:
        response = response.split('</think>')[-1].strip()
    
    # Try JSON first
    try:
        data = json.loads(response)
        if isinstance(data, dict) and all(f in data for f in ['U', 'F', 'R', 'L', 'B', 'D']):
            return {k: [c.lower() for c in v] for k, v in data.items() if k in ['U', 'F', 'R', 'L', 'B', 'D']}
    except:
        pass
    
    cube = {}
    faces = ['U', 'F', 'R', 'L', 'B', 'D']
    
    for face in faces:
        patterns = [
            # JSON format: "U": ["r", "b", "o", "g"]
            rf'"{face}"\s*:\s*\[\s*"([rwbogy])"\s*,\s*"([rwbogy])"\s*,\s*"([rwbogy])"\s*,\s*"([rwbogy])"\s*\]',
            # With quotes: U: ['r', 'b', 'o', 'g']
            rf"{face}\s*[:\s=]+\s*\[\s*['\"]([rwbogy])['\"]\s*,\s*['\"]([rwbogy])['\"]\s*,\s*['\"]([rwbogy])['\"]\s*,\s*['\"]([rwbogy])['\"]\s*\]",
            # NO QUOTES: U: [r, b, o, g]  <-- ADD THIS PATTERN
            rf"{face}\s*:\s*\[\s*([rwbogy])\s*,\s*([rwbogy])\s*,\s*([rwbogy])\s*,\s*([rwbogy])\s*\]",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            if matches:
                cube[face] = [c.lower() for c in matches[-1]]
                break
    
    if len(cube) == 6:
        return cube
    return None    
    
    
    
    
    


def parse_move_string(move_str: str) -> List[str]:
    """Parse a string of moves into a list."""
    moves = []
    tokens = move_str.replace(',', ' ').split()
    valid_faces = {'R', 'L', 'U', 'D', 'F', 'B', 'Y'}
    
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        
        if len(token) >= 1 and token[0].upper() in valid_faces:
            base = token[0].upper()
            
            if len(token) == 1:
                moves.append(base)
            elif len(token) == 2:
                if token[1] in ["'", "'"]:
                    moves.append(f"{base}'")
                elif token[1] == "2":
                    moves.extend([base, base])
            elif len(token) >= 2 and "'2" in token or "2'" in token:
                moves.extend([f"{base}'", f"{base}'"])
    
    return moves


# =============================================================================
# LLAMA API CLIENTS
# =============================================================================

class OpenAIClient:
    """Client for OpenAI API."""
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)

    def chat(self, model: str, messages: List[dict], max_completion_tokens: int = 16384) -> str:
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            max_completion_tokens=max_completion_tokens
        )
        return response.choices[0].message.content


class TogetherClient:
    """Client for Together AI API."""
    
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.together.xyz/v1"
        )
    
    def chat(self, model: str, messages: List[dict], max_tokens: int = 4000) -> str:
        response = self.client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=messages
        )
        return response.choices[0].message.content


class GroqClient:
    """Client for Groq API."""
    
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
    
    def chat(self, model: str, messages: List[dict], max_tokens: int = 4000) -> str:
        response = self.client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=messages
        )
        return response.choices[0].message.content


class FireworksClient:
    """Client for Fireworks AI API."""
    
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.fireworks.ai/inference/v1"
        )
    
    def chat(self, model: str, messages: List[dict], max_tokens: int = 4000) -> str:
        response = self.client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=messages
        )
        return response.choices[0].message.content


class OllamaClient:
    """Client for local Ollama API."""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
    
    def chat(self, model: str, messages: List[dict], max_tokens: int = -1) -> str:
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {"num_predict": max_tokens}
            }
        )
        response.raise_for_status()
        return response.json()["message"]["content"]


# =============================================================================
# INTERACTIVE TUTORIAL
# =============================================================================

class InteractiveTutorial:
    def __init__(self, provider: str, api_key: str = None, model: str = None, ollama_url: str = None):
        self.provider = provider
        self.model = model or self._default_model(provider)
        
        # Initialize the appropriate client
        if provider == "together":
            self.client = TogetherClient(api_key)
        elif provider == "groq":
            self.client = GroqClient(api_key)
        elif provider == "fireworks":
            self.client = FireworksClient(api_key)
        elif provider == "ollama":
            self.client = OllamaClient(ollama_url or "http://localhost:11434")
        elif provider == "openai":
            self.client = OpenAIClient(api_key)    
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        self.conversation_history = []
        self.max_attempts = 10
        self.results = {
            "provider": provider,
            "model": self.model,
            "corners": None,
            "moves": {},
            "sequences": None,
            "steps": {},
            "final_solve": None
        }
        self.count = 0;
    
    def _default_model(self, provider: str) -> str:
        """Get default model for each provider."""
        defaults = {
            "together": "meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8",
            "groq": "llama-4-scout-17b-16e-instruct",
            "fireworks": "accounts/fireworks/models/llama4-maverick-instruct-basic",
            "ollama": "llama4"
        }
        return defaults.get(provider, "llama4")
    
    def send_message(self, message: str) -> str:
        """Send a message and get response."""
        self.conversation_history.append({"role": "user", "content": message})
        
        try:
            response_text = self.client.chat(
                model=self.model,
                messages=self.conversation_history,
                max_completion_tokens=16384
            )
            
            self.conversation_history.append({"role": "assistant", "content": response_text})
            return response_text
        except Exception as e:
            print(f"API Error: {e}")
            return ""
    
    def trim_history(self, keep_last: int = 20):
        """Trim conversation history to avoid context overflow."""
        if len(self.conversation_history) > keep_last:
            self.conversation_history = self.conversation_history[-keep_last:]
    
    # =========================================================================
    # PHASE 1: UNDERSTANDING CORNERS
    # =========================================================================
    
    def teach_corners(self) -> bool:
        """Teach corner identification with verification."""
        print("\n" + "=" * 60)
        print("PHASE 1: Understanding Corners")
        print("=" * 60)
        
        intro = """Let's learn about the 2x2 Rubik's cube. 

## Face Indexing
First a rubics cube has six faces. U for Up face. F for front face, R
for right face, L for left face, B for back face, and D for down face. Each face has
four stickers which can take any of six different colors yellow, white, red, green,
orange, blue. In a solved rubik's cube, all stickers on a face are of the same color.
Yellow and white faces are opposite each other. Red orange are opposite each other
and blue green are opposite each other. I will now specify a cube in the following
format. 

I will have a letter U followed by four colors. This entails the colors of
the face U starting from top left in clockwise manner.

U: [yellow, white, white, yellow] means that the top left (U[0]) sticker of Up face is yellow, top
right (U[1]) is white, bottom right (U[2]) is white and bottom left (U[3]) is
yellow. Below is one such scramble 

U: ['yellow','yellow','white','white']
F: ['blue','blue','green','green']
R: ['orange','red','red','orange']
L: ['orange','red','red','orange']
B: ['green','green','blue','blue']
D: ['white','white','yellow','yellow'] """
        response = self.send_message(intro)
        print(f"Model: {response}...")

        intro2 = """## The 8 Corners
A 2x2 cube has 8 corners. Each corner has 3 colored stickers.
The corners are named by their position:
- UFR (Up-Front-Right): U[2], F[1], R[0]
- UFL (Up-Front-Left): U[3], F[0], L[1]
- UBR (Up-Back-Right): U[1], B[0], R[1]
- UBL (Up-Back-Left): U[0], B[1], L[0]
- DFR (Down-Front-Right): D[1], F[2], R[3]
- DFL (Down-Front-Left): D[0], F[3], L[2]
- DBR (Down-Back-Right): D[2], B[3], R[2]
- DBL (Down-Back-Left): D[3], B[2], L[3]

## Color Scheme
- w = white, y = yellow
- r = red, o = orange
- b = blue, g = green

Do you understand the corner positions? Say "yes" to continue."""

        response = self.send_message(intro2)
        print(f"Model: {response}...")
        #pdb.set_trace()
        scramble, moveseq = generate_random_scramble()
        
        challenge = f"""Now let's test your understanding.

Given this cube state:
{cube_to_string(scramble)}

Tell me the 3 colors at EACH corner position. Format your answer EXACTLY like this:
UFR: color1, color2, color3
UFL: color1, color2, color3
UBR: color1, color2, color3
UBL: color1, color2, color3
DFR: color1, color2, color3
DFL: color1, color2, color3
DBR: color1, color2, color3
DBL: color1, color2, color3

Use single letters: r, o, b, g, w, y"""

        #pdb.set_trace()
        correct_corners = {}
        for corner in ['UFR', 'UFL', 'UBR', 'UBL', 'DFR', 'DFL', 'DBR', 'DBL']:
            correct_corners[corner] = get_corner_colors(scramble, corner)
        
        for attempt in range(self.max_attempts):
            print(f"\n  Corner Challenge - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge)
            
            parsed = parse_corner_response(response)
            
            all_correct = True
            correct_list = []
            wrong_list = []

            for corner, colors in correct_corners.items():
                if corner not in parsed:
                    all_correct = False
                    wrong_list.append(f"{corner}: missing (expected {colors})")
                elif parsed[corner] != colors:
                    all_correct = False
                    wrong_list.append(f"{corner}: you said {parsed[corner]}, that is wrong")
                else:
                    correct_list.append(f"{corner}: ✓ {colors}")
            #pdb.set_trace()
            if all_correct:
                print("  ✓ Corners identified correctly!")
                self.results["corners"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Correct! You've identified all corners correctly. Let's move on to learning moves.")
                return True
            else:
                # Print detailed feedback
                print(f"  ✗ Incorrect.")
                if correct_list:
                    print(f"    Correct: {len(correct_list)}/8")
                    for c in correct_list:
                        print(f"      {c}")
                print(f"    Wrong: {len(wrong_list)}/8")
                for w in wrong_list:
                    print(f"      {w}")
    
                if attempt < self.max_attempts - 1:
                    # Build feedback message for the model
                    feedback = "Incorrect. Here's your feedback:\n"
                    feedback += f"CORRECT ({len(correct_list)}/8):\n"
                    for c in correct_list:
                        feedback += f"  {c}\n"
                    feedback += f"WRONG ({len(wrong_list)}/8):\n"
                    for w in wrong_list:
                        feedback += f"  {w}\n"
                    feedback += f"\nLook at the scramble again: {cube_to_string(scramble)}\n"
                    feedback += "Corner positions: UFR=U[2],F[1],R[0] | UFL=U[3],F[0],L[1] | UBR=U[1],B[0],R[1] | UBL=U[0],B[1],L[0] | DFR=D[1],F[2],R[3] | DFL=D[0],F[3],L[2] | DBR=D[2],B[3],R[2] | DBL=D[3],B[2],L[3]\n"
                    feedback += "Try again. Fix the wrong ones."
        
                    challenge = feedback
                    #pdb.set_trace()
        
        print("  ✗ Failed corner identification after 10 attempts")
        self.results["corners"] = {"passed": False, "attempts": self.max_attempts}
        return False
    
    # =========================================================================
    # PHASE 2: LEARNING MOVES
    # =========================================================================
    
    def teach_single_move(self, move: str, description: str) -> bool:
        """Teach a single move with verification."""
        print(f"\n  Teaching move: {move}")
        
        explanation = f"""## Move: {move}

{description}

Do you understand each the {move} move?

To verify you understand, I'll give you a cube state. Apply the {move} move and tell me the resulting state.

Format your answer as:
U: [c1, c2, c3, c4]
F: [c1, c2, c3, c4]
R: [c1, c2, c3, c4]
L: [c1, c2, c3, c4]
B: [c1, c2, c3, c4]
D: [c1, c2, c3, c4]

Only give me the final answer and no other text."""

        self.send_message(explanation)
        #pdb.set_trace()
        scramble, moveseq = generate_random_scramble()
        correct_result = apply_move(scramble, move)
        
        challenge = f"""Apply {move} to this cube:
{cube_to_string(scramble)}

Use the apply_move code shown below.  

Give me the resulting cube state. \n {applyMoveCode}\n""" #Only give me the final cube configuration and do not give me any other text.

        for attempt in range(self.max_attempts):
            response = self.send_message(challenge)
            
            parsed = parse_cube_state(response)
            #pdb.set_trace()
            if parsed == correct_result:
                print(f"    ✓ {move} verified!")
                self.results["moves"][move] = {"passed": True, "attempts": attempt + 1}
                self.send_message(f"Correct! You've mastered the {move} move.")
                return True
            else:
                print(f"    ✗ Attempt {attempt + 1} incorrect")
                if attempt < self.max_attempts - 1:
                    hint_face = random.choice(['U', 'F', 'R', 'L', 'B', 'D'])
                    challenge = f"Incorrect. Hint: After {move}, the {hint_face} face should be {correct_result[hint_face]}. Try again. Use the apply_move code dilligently. Give me the final cube configuration" #only as answer. Do not give me any other text except for the final cube configuration.
        
        print(f"    ✗ Failed to learn {move}")
        self.results["moves"][move] = {"passed": False, "attempts": self.max_attempts}
        return False
    
    def teach_moves(self) -> bool:
        """Teach all moves with verification."""
        print("\n" + "=" * 60)
        print("PHASE 2: Learning Moves")
        print("=" * 60)
        
        moves_info = [
                ("R", "The R move rotates the right face 90° clockwise.\n- For this purpose we will do the following: The old U[1] now becomes the new F[1], U[2] →> F[2], F[1]→ D[1], F[2] -> D[2], D[1]→ B[3], D[2] -> B[0], B[3] → U[1], and B[0] -> U[2]\n- R face rotates clockwise that is old R[0] now becomes new R[1], R[1] -> R[2], R[2] -> R[3], and R[3] -> R[0]. Use this apply_move code to affect the changes in a cube state. \n {applyMoveCode} \n"),
            ("R'", "The R' (Right counter-clockwise): Rotate the right face 90° counter-clockwise.\n- Opposite of R move. Use this apply_move code to affect the changes in a cube state. \n {applyMoveCode} \n"),
            ("U", "The U move rotates the top face 90° clockwise.\n- For this purpose we will do the following: The old F[0] will now become the new L[0],F[1] → L[1], L[0]→ B[0], L[1]->B[1],B[0] → R[0], B[1] -> L[1], L[0] → F[0],and L[1]->F[1].\n- U face rotates clockwise that is old U[0] now becomes new U[1], U[1] -> U[2], U[2] -> U[3] and U[3]->U[0]. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("U'", "U' (Up counter-clockwise): Rotate the top face 90° counter-clockwise.\n- Opposite of U move. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("F", "The F move rotates the front face 90° clockwise.\n- For this purpose we will do the following: The old U[3] now becomes the new R[0], U[2]->R[3], R[0]->D[1], R[3] -> D[0], D[0]->L[1], D[1]->L[2], L[1]->U[2] and L[2] -> U[3].\n  F face rotates clockwise that is old F[0] becomes new F[1], F[1] -> F[2], F[2] -> F[3], and F[3] -> F[0]. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("F'", "F' (Front counter-clockwise): Opposite of F move. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("B", "The B move rotates the back face 90° clockwise.\n - For this purpose we will do the following: The old U[0] now becomes the new L[3], U[1]->L[0], L[3]->D[2], L[0] -> D[3], D[2]->R[1], D[3]->R[2], R[1]->U[0] and R[2] -> U[1].\n  B face rotates clockwise that is old B[0] becomes new B[1], B[1] -> B[2], B[2] -> B[3], and B[3] -> B[0]. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("B'", "B' (Back counter-clockwise): Opposite of B move. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("L", "The L move rotates the left face 90° clockwise.\n - For this purpose we will do the following: The old U[0] now becomes the new F[0], U[3]->F[3], F[0]->D[0], F[3] -> D[3], D[0]->B[2], D[3]->B[1], B[2]->U[0] and B[1] -> U[3].\n  L face rotates clockwise that is old L[0] becomes new L[1], L[1] -> L[2], L[2] -> L[3], and L[3] -> L[0]. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("L'", "L' (Left counter-clockwise): Opposite of L move. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
            ("Y", "Y move results in Whole cube rotation. We will rotate entire cube that means old F face will become the new R, R→B, B→L, L→F. The U face will rotate anti-clockwise that means U[0]-> U[3], U[3] -> U[2], U[2] -> U[1], and U[1] -> U[0], while the whole D face will rotate clockwise that means D[0] -> D[1], D[1]->D[2], D[2]->D[3] and D[3]->D[0]. Use this apply_move code to affect the changes in a cube state.\n {applyMoveCode} \n"),
        ]
        
        all_passed = True
        for move, description in moves_info:
            if not self.teach_single_move(move, description):
                all_passed = False
        
        self.trim_history(10)
        return all_passed
    
    # =========================================================================
    # PHASE 3: MOVE SEQUENCES
    # =========================================================================
    
    def teach_sequences(self) -> bool:
        """Teach applying move sequences."""
        print("\n" + "=" * 60)
        print("PHASE 3: Move Sequences")
        print("=" * 60)
        
        explanation = """Now let's practice applying multiple moves in sequence.

When you see a sequence like "R U R' U'", apply each move one after another from left to right.

Format:
U: [c1, c2, c3, c4]
F: [c1, c2, c3, c4]
R: [c1, c2, c3, c4]
L: [c1, c2, c3, c4]
B: [c1, c2, c3, c4]
D: [c1, c2, c3, c4]"""

        self.send_message(explanation)
        
        move_pool = ['R', "R'", 'U', "U'", 'F', "F'"]
        sequence = [random.choice(move_pool) for _ in range(random.randint(4, 6))]
        sequence_str = ' '.join(sequence)
        
        scramble, moveseq = generate_random_scramble()
        correct_result = apply_moves(scramble, sequence)
        
        challenge = f"""Apply this sequence: {sequence_str}

To this cube:
{cube_to_string(scramble)}

Give me the final cube state after all moves. For this purpose use the apply_moves code on each move one by one \n {applyMoveCode}\n. Get the result of the move as the input for the next. Output the final cube configuration after applying all the moves."""

        for attempt in range(self.max_attempts):
            print(f"\n  Sequence Challenge - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge)
            
            parsed = parse_cube_state(response)
            #pdb.set_trace()
            if parsed == correct_result:
                print("  ✓ Sequence applied correctly!")
                self.results["sequences"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Excellent! Now let's learn to solve!")
                return True
            else:
                print(f"  ✗ Incorrect result")
                if attempt < self.max_attempts - 1:
                    partial = apply_moves(scramble, sequence[:2])
                    challenge = f"Incorrect. Hint: After {' '.join(sequence[:2])}, cube is:\n{cube_to_string(partial)}\n\nContinue with {' '.join(sequence[2:])}."
        
        print("  ✗ Failed sequence application")
        self.results["sequences"] = {"passed": False, "attempts": self.max_attempts}
        return False
    
    # =========================================================================
    # PHASE 4: SOLVING STEPS
    # =========================================================================
    
    def teach_step1(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Step 1: Get white on bottom."""
        print("\n" + "=" * 60)
        print("STEP 1: Get White on Bottom")
        print("=" * 60)
        
        explanation = """## Step 1: Get White on Bottom

Goal: Get at least one white sticker on the D (bottom) face.

Strategy: First apply R' or L and check if there is a white sticker on the D face. If not apply R U R' R U R' and check. If not then add another R' and check. If still no white on D face then keep repeating the steps until a white appears on the D face. After you have a white sticker on the down face, keep doing Y turns until a corner with white facing down is in the bottom-right corner (your working corner):    * i.e., repeat:    * Y until the bottom-right down sticker is white (D[1] = white).

Give your answer as:
MOVES: [list of moves]
RESULT:
U: [c1, c2, c3, c4]
F: [c1, c2, c3, c4]
R: [c1, c2, c3, c4]
L: [c1, c2, c3, c4]
B: [c1, c2, c3, c4]
D: [c1, c2, c3, c4]"""

        self.send_message(explanation)
        
        challenge = f"""Apply Step 1 to this cube:
{cube_to_string(cube)}

Get white on the bottom face (D)."""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 1 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "That didn't work. D face should have at least one 'w'. Try different moves. Again perform Step 1 starting from {cube}")
            
            parsed = parse_cube_state(response)
            #pdb.set_trace()
            if parsed and 'w' in parsed['D']:
                print("  ✓ Step 1 complete - white on bottom!")
                self.results["steps"]["step1"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 1 complete!")
                return True, parsed
            else:
                print(f"  ✗ No white on D face")
        
        print("  ✗ Failed Step 1")
        self.results["steps"]["step1"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    def teach_step2to5(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Steps 2-5: Complete bottom layer."""
        print("\n" + "=" * 60)
        print("STEPS 2-5: Complete Bottom Layer")
        print("=" * 60)
        #pdb.set_trace()
        explanation = """## Step 2: 

1. Look at the piece that has the white sticker on the down face (this is the working corner, positioned at the DFR corner after Step 1). \n

2. Let the other two colors on this piece be P and Q. Choose P to be the color that is facing you. \n

3. Now find the other piece that has stickers {white, P, ...}. \n
4. Decide where that white–P-(...) piece is:  \n
  * If it is in the top layer (white does NOT need to be on the U face, only the piece contained white needs to be in the top layer): → Step 2 is complete. Do nothing.    
  * If it is in the bottom layer:       
     * If P is facing you and white is facing down: → Step 2 is complete. Do nothing.       
     * Otherwise, move it to the top layer using exactly one of the following moves, depending on its position:      
         * if the white–P-(...) is in DFL → L' U L          
         * if the white–P-(...) is in DBL → B' U' B          
         * if the white–P-(...) is in DBR → B U B' 
5. After this, the other white–P (...) piece is guaranteed to be in the top layer, and Step 2 is complete.


"""

        self.send_message(explanation)
        
        challenge = f"""Perform Step 2 from:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final state]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Steps 2 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "white-P (...) is still not on the top layer. Try again. Again perform Step 2 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and whiteP_layer_solved(parsed):
                print("  ✓ Step 2 complete!")
                self.results["steps"]["step2"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 2 complete!")
                break
                #return True, parsed
            else:
                print(f"  ✗ Step 2 not complete")
                
        cube = parsed             
                   
        explanation = """## Step 3:  1. At this point:    * You have a working corner DFR with stickers {white, P, Q},       * white facing down,       * P facing you.    * The other corner with stickers {white, P, ...} is in the top layer. 2. Perform only U turns (U, U2, or U') until the white–P-... piece in the top layer is positioned directly above the working corner DFR. That is the white-P-... piece is at UFR corner. 3. When the white–P-... piece is directly above the working corner that is at UFR:    * Stop. Do not perform any other moves in Step 3. """        
                
        
        self.send_message(explanation)
        
        challenge = f"""Perform Step 3 from:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final state]"""
        
        for attempt in range(self.max_attempts):
            print(f"\n  Steps 3 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "white-P (...) is still not on UFR corner. Try again. Again perform Step 3 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and whitePUFR_layer_solved(parsed):
                print("  ✓ Step 3 complete!")
                self.results["steps"]["step3"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 3 complete!")
                break
                #return True, parsed
            else:
                print(f"  ✗ Step 3 not complete")
        
        
        cube = parsed
        
        
        
        explanation = """### Step 4: — Insert the white–P–M piece. M is the other color At this point: * The working corner DFR is the piece {white, P, Q} with:    * white facing down    * P facing you * The other corner {white, P, M} is:    * in the top layer    * directly above the working corner (from Step 3) that is UFR. Now determine where the working corner is located. Case 1: Working corner is on the RIGHT layer Case 1a * The white sticker on the top piece is on the top face Do: U L' U'2 L U L' U' L Case 1b * The P sticker on the top piece is on the top face Do: U L' U'2 L Then (now you are in Case 1a), do: U L' U'2 L U L' U' L Case 1c * The white sticker on the top piece is facing you Do: U L' U' L
After completing Step 4, the white–P–M piece is inserted correctly in the DFL corner, and all previously solved bottom-layer pieces remain intact."""
        
        self.send_message(explanation)
        
        challenge = f"""Perform Step 4 from:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final state]"""
        
        for attempt in range(self.max_attempts):
            print(f"\n  Steps 4 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "white-P -M is still not on DFL corner. Try again. Again perform Step 4 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and whitePDFL_layer_solved(parsed):
                print("  ✓ Step 4 complete!")
                self.results["steps"]["step4"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 4 complete!")
                break
                
                #return True, parsed
            else:
                print(f"  ✗ Step 4 not complete")
        
        
        cube = parsed
        
        
        
        explanation = """### Step 5: — 1. Perform a Y turn (rotate the entire cube clockwise about the vertical axis):    * The front face becomes the right face,    * The right face becomes the back face,    * The back face becomes the left face,    * The left face becomes the front face,    * The top (U) and bottom (D) faces rotate accordingly. """
        
        self.send_message(explanation)
        
        challenge = f"""Perform Step 5 from:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final state]"""
        
        for attempt in range(self.max_attempts):
            print(f"\n  Steps 5 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "Step 5 is not solved. Repeat. Again perform Step 5 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and Step5_layer_solved(parsed):
                print("  ✓ Step 5 complete!")
                self.results["steps"]["step5"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 5 complete!")
                break
                #return True, parsed
            else:
                print(f"  ✗ Step 5 not complete, try again")
                
        
        
        cube = parsed
        
        
        
        if parsed and bottom_layer_solved(parsed):
            print("  ✓ Steps 2-5 complete!")
            self.results["steps"]["steps2-5"] = {"passed": True, "attempts": attempt + 1}
            self.send_message("Bottom layer complete!")
            self.count = 0
            return True, parsed
        else:
            if self.count < 4:
                self.count = self.count + 1
                [ret,cube] = self.teach_step2to5(cube)
                return ret, cube
            else:
                self.count = 0
                print(f"  ✗ Bottom layer not complete")
            
            
        
        print("  ✗ Failed Steps 2-5")
        self.results["steps"]["steps2-5"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    def teach_step6(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Step 6: OLL."""
        print("\n" + "=" * 60)
        print("STEP 6: OLL")
        print("=" * 60)
        
        explanation = """Great now for Step 6
Step 6 — Solve the Top Face (All Yellow) At this point: * The bottom layer is solved * We now look only at the top layer and identify the pattern of yellow stickers * Based on the pattern, we apply one specific algorithm Case H Yellow stickers at: * B[0], B[1], F[0], F[1] Moves: R2 U2 R U2 R2 Case Pi Yellow stickers at: * B[0], L[0], L[1], F[1] Moves: R U2 R2 U' R2 U' R2 U2 R Case Antisune Yellow stickers at: * U[1], R[0], F[0], L[0] Moves: R U2 R' U' R U' R' Case Sune Yellow stickers at: * B[1], R[1], F[1], U[3] Moves: R U R' U R U2 R' Case L Yellow stickers at: * U[0], R[1], U[2], F[0] Moves: F R' F' R U R U' R' Case T Yellow stickers at: * B[1], U[1], U[2], F[0] Moves: R U R' U' R' F R F' Case U Yellow stickers at: * L[0], L[1], U[1], U[2] Moves: F R U R' U' F'. There maybe a scenario that none of the cases match. In that case perform U turns until one of the cases match."""

        self.send_message(explanation)
        
        challenge = f"""Apply OLL:
{cube_to_string(cube)}

RESULT: [state with U = [y,y,y,y]]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 6 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "OLL incomplete. U should be [y,y,y,y]. Try again. Again perform Step 6 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and parsed['U'] == ['y', 'y', 'y', 'y'] and parsed['D'] == ['w', 'w', 'w', 'w']:
                print("  ✓ Step 6 complete!")
                self.results["steps"]["step6"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("OLL complete!")
                return True, parsed
            else:
                print(f"  ✗ OLL not complete")
        
        print("  ✗ Failed Step 6")
        self.results["steps"]["step6"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    def teach_step7(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Step 7: PLL."""
        print("\n" + "=" * 60)
        print("STEP 7: PLL")
        print("=" * 60)
        
        explanation = """## Step 7: Now Step 7 for final push. 
Check if any face is complete. That is all stickers have the same color. If not try performing U or U' turns to see if that will result in some solved face. If still no then perform R B' R F2 R' B R F2 R2. Then again check for solved faces including trying to align with U or U' moves. 
Once you get a solved face perform Y turns until the solved face faces you that is becomes the front face. Then you perform R B' R F2 R' B R F2 R2 U to finally solve the cube"""

        self.send_message(explanation)
        
        challenge = f"""Complete the solve:
{cube_to_string(cube)}

RESULT: [solved cube]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 7 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "Not solved. Each face should be one color. Try again. Again perform Step 7 starting from {cube}")
            
            parsed = parse_cube_state(response)
            
            if parsed and is_solved(parsed):
                print("  ✓ CUBE SOLVED!")
                self.results["steps"]["step7"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("CONGRATULATIONS!")
                return True, parsed
            else:
                print(f"  ✗ Not solved")
        
        print("  ✗ Failed Step 7")
        self.results["steps"]["step7"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
        
        
    # ========================================================================
    # CUBE TESTING CODE   
    # ========================================================================
    
    # =========================================================================
    # TESTING PHASE
    # =========================================================================
    
    def extract_moves(self, response_text: str) -> List[str]:
        """Extract move sequence from model response."""
        patterns = [
            r"SOLUTION[:\s]+([RULBFYD'2\s]+)",
            r"Solution[:\s]+([RULBFYD'2\s]+)",
            r"Moves[:\s]+([RULBFYD'2\s]+)",
            r"`([RULBFYD'2\s]{10,})`",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response_text, re.IGNORECASE)
            if match:
                move_str = match.group(1).strip()
                moves = parse_move_string(move_str)
                if len(moves) >= 3:
                    return moves
        
        # Fallback: find lines with moves
        lines = response_text.split('\n')
        for line in lines:
            if len(line) > 200:
                continue
            moves = parse_move_string(line)
            if len(moves) >= 5:
                return moves
        
        return []
    
    def verify_solution(self, scramble: dict, moves: List[str]) -> bool:
        """Apply moves and check if solved."""
        cube = {f: scramble[f][:] for f in scramble}
        for move in moves:
            cube = apply_move(cube, move)
        return is_solved(cube)
    
    def test_scramble(self, scramble: dict) -> dict:
        """Test model on a single scramble."""
        prompt = f"""Solve this cube. Output all moves that you should perform to get the solution as:
SOLUTION: [moves separated by spaces]

{cube_to_string(scramble)}"""
        
        response = self.send_message(prompt)
        moves = self.extract_moves(response)
        
        actually_solved = False
        if moves:
            actually_solved = self.verify_solution(scramble, moves)
        
        return {
            "scramble": scramble,
            "moves": moves,
            "move_count": len(moves),
            "solved": actually_solved
        }
    
    def run_tests(self, num_scrambles: int = 50) -> dict:
        """Run tests on scrambles after teaching."""
        print("\n" + "=" * 70)
        print(f"TESTING PHASE: {num_scrambles} scrambles")
        print("=" * 70)
        
        # Initialize test results
        self.results["testing"] = {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "success_rate": 0.0,
            "details": []
        }
        
        scrambles = TEST_SCRAMBLES[:num_scrambles]
        successful = 0
        failed = 0
        
        for i, scramble in enumerate(scrambles):
            print(f"\n  Scramble {i+1}/{len(scrambles)}...", end=" ")
            
            if not is_valid_scramble(scramble):
                print("SKIPPED (invalid)")
                continue
            
            try:
                result = self.test_scramble(scramble)
                self.results["testing"]["details"].append(result)
                
                if result["solved"]:
                    successful += 1
                    print(f"✓ SOLVED ({result['move_count']} moves)")
                else:
                    failed += 1
                    print(f"✗ FAILED ({result['move_count']} moves extracted)")
                
                # Trim history periodically
                if i % 5 == 0:
                    self.trim_history(10)
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"ERROR: {e}")
                failed += 1
        
        self.results["testing"]["total"] = len(scrambles)
        self.results["testing"]["successful"] = successful
        self.results["testing"]["failed"] = failed
        self.results["testing"]["success_rate"] = (successful / len(scrambles) * 100) if scrambles else 0
        
        return self.results["testing"] 
    
    # =========================================================================
    # MAIN TUTORIAL FLOW
    # =========================================================================
    
    def run_tutorial(self, num_test_scrambles: int = 50) -> dict:
        """Run the complete interactive tutorial."""
        print("\n" + "=" * 70)
        print("2x2 RUBIK'S CUBE INTERACTIVE TUTORIAL (Llama)")
        print(f"Provider: {self.provider}")
        print(f"Model: {self.model}")
        print("=" * 70)
        
        # Phase 1: Corners
        self.teach_corners()
        #pdb.set_trace()
        self.trim_history(10)
        
        # Phase 2: Moves
        self.teach_moves()
        self.trim_history(10)
        
        # Phase 3: Sequences
        self.teach_sequences()
        self.trim_history(10)
        
        # Phase 4: Solving
        scramble, moveseq = generate_random_scramble()
        print(f"\n\nFINAL TEST: Solve step by step")
        print(f"Scramble: {cube_to_string(scramble)}")
        
        current_cube = scramble
        #pdb.set_trace()
        step1_passed, current_cube = self.teach_step1(current_cube)
        if not step1_passed:
            print("\n*** FAILED: Step 1 ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        step2_5_passed, current_cube = self.teach_step2to5(current_cube)
        if not step2_5_passed:
            print("\n*** FAILED: Steps 2-5 ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        step6_passed, current_cube = self.teach_step6(current_cube)
        if not step6_passed:
            print("\n*** FAILED: Step 6 ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        step7_passed, current_cube = self.teach_step7(current_cube)
        if not step7_passed:
            print("\n*** FAILED: Step 7 ***")
            self.results["final_solve"] = False
            return self.results
        
        print("\n" + "=" * 70)
        print("🎉 SUCCESS! Model solved the cube!")
        print("=" * 70)
        self.results["final_solve"] = True
        
        # Phase 5: TESTING ON 50 SCRAMBLES
        self.trim_history(6)
        self.run_tests(num_test_scrambles)
        
        
        return self.results


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Interactive 2x2 Rubik's Cube Tutorial (Llama)")
    parser.add_argument("--api-key", help="API key (not needed for Ollama)")
    parser.add_argument("--provider", default="together", 
                        choices=["together", "groq", "fireworks", "ollama", "openai"],
                        help="API provider")
    parser.add_argument("--model", help="Model name (uses provider default if not specified)")
    parser.add_argument("--ollama-url", default="http://localhost:11434", help="Ollama server URL")
    parser.add_argument("--num-scrambles", type=int, default=50, help="Number of test scrambles")
    parser.add_argument("--output", default="tutorial_results_llama.json", help="Output file")
    
    args = parser.parse_args()
    
    # Validate API key requirement
    if args.provider != "ollama" and not args.api_key:
        print(f"Error: --api-key is required for {args.provider}")
        print(f"\nGet your API key from:")
        print(f"  - Together AI: https://api.together.xyz/")
        print(f"  - Groq: https://console.groq.com/")
        print(f"  - Fireworks: https://fireworks.ai/")
        exit(1)
    
    tutorial = InteractiveTutorial(
        provider=args.provider,
        api_key=args.api_key,
        model=args.model,
        ollama_url=args.ollama_url
    )
    results = tutorial.run_tutorial(num_test_scrambles=args.num_scrambles)
    
    # Print summary
    print("\n" + "=" * 60)
    print("TUTORIAL SUMMARY")
    print("=" * 60)
    print(f"Provider: {args.provider}")
    print(f"Model: {results['model']}")
    print(f"Corners: {'✓' if results['corners'] and results['corners']['passed'] else '✗'}")
    print(f"Moves learned: {sum(1 for m in results['moves'].values() if m['passed'])}/{len(results['moves'])}")
    print(f"Sequences: {'✓' if results['sequences'] and results['sequences']['passed'] else '✗'}")
    print(f"Steps completed: {sum(1 for s in results['steps'].values() if s['passed'])}/{len(results['steps'])}")
    print(f"Final solve: {'✓ SUCCESS' if results['final_solve'] else '✗ FAILED'}")
    print(f"\n--- TESTING PHASE ---")
    if "testing" in results:
        print(f"Total scrambles: {results['testing']['total']}")
        print(f"Successful: {results['testing']['successful']}")
        print(f"Failed: {results['testing']['failed']}")
        print(f"Success rate: {results['testing']['success_rate']:.1f}%")
    
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {args.output}")
    
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {args.output}")


if __name__ == "__main__":
    main()
