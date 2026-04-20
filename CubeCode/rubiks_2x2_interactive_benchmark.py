#!/usr/bin/env python3
"""
2x2 Rubik's Cube Interactive Tutorial Benchmark

This script teaches a Claude model step-by-step with verification challenges:
1. Understanding corners - verify corner identification
2. Learning moves (R, R', U, U', F, F', B, B', L, L', Y) - verify each move
3. Move sequences - verify applying multiple moves
4. Steps 1-7 of solving - verify each step progressively

Each step requires correct answers (or 10 failed attempts) before proceeding.

Usage:
    python rubiks_2x2_interactive_benchmark.py --api-key YOUR_API_KEY [--model claude-sonnet-4-20250514]

Requirements:
    pip install anthropic
"""

import argparse
import json
import random
import re
import time
from typing import List, Dict, Tuple, Optional
from collections import Counter

try:
    import anthropic
except ImportError:
    print("Please install anthropic: pip install anthropic")
    exit(1)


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


def get_corner_colors_ordered(cube: dict, corner: str) -> Tuple[str, str, str]:
    """Get the colors at a corner position in order (U/D, F/B, R/L)."""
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
    return tuple(cube[f][i] for f, i in positions[corner])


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


def generate_random_scramble() -> dict:
    """Generate a random valid scramble."""
    cube = {
        'U': ['y', 'y', 'y', 'y'],
        'F': ['r', 'r', 'r', 'r'],
        'R': ['g', 'g', 'g', 'g'],
        'L': ['b', 'b', 'b', 'b'],
        'B': ['o', 'o', 'o', 'o'],
        'D': ['w', 'w', 'w', 'w']
    }
    
    moves = ['R', "R'", 'U', "U'", 'F', "F'", 'B', "B'", 'L', "L'"]
    for _ in range(random.randint(15, 25)):
        cube = apply_move(cube, random.choice(moves))
    
    return cube


def cube_to_string(cube: dict) -> str:
    """Convert cube state to string format."""
    return f"U:{cube['U']} F:{cube['F']} R:{cube['R']} L:{cube['L']} B:{cube['B']} D:{cube['D']}"


def white_on_bottom(cube: dict) -> bool:
    """Check if there's at least one white on the bottom face."""
    return 'w' in cube['D']


def bottom_layer_solved(cube: dict) -> bool:
    """Check if bottom layer is complete."""
    return (cube['D'] == ['w', 'w', 'w', 'w'] and
            cube['F'][2] == cube['F'][3] and
            cube['R'][2] == cube['R'][3] and
            cube['B'][2] == cube['B'][3] and
            cube['L'][2] == cube['L'][3])


def oll_solved(cube: dict) -> bool:
    """Check if OLL is complete (all yellow on top)."""
    return cube['U'] == ['y', 'y', 'y', 'y']


# =============================================================================
# RESPONSE PARSING
# =============================================================================

def parse_corner_response(response: str) -> Dict[str, set]:
    """Parse corner identification from response."""
    corners = {}
    # Look for patterns like "UFR: r, g, w" or "UFR: {r, g, w}" or "UFR = r g w"
    corner_names = ['UFR', 'UFL', 'UBR', 'UBL', 'DFR', 'DFL', 'DBR', 'DBL']
    
    for corner in corner_names:
        # Try multiple patterns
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
    cube = {}
    faces = ['U', 'F', 'R', 'L', 'B', 'D']
    
    for face in faces:
        # Look for patterns like "U: ['r', 'b', 'g', 'w']" or "U: [r, b, g, w]" or "U:[r,b,g,w]"
        patterns = [
            rf"{face}\s*[:\s=]+\s*\[[\'\"]?([rwbogy])[\'\"]?\s*,\s*[\'\"]?([rwbogy])[\'\"]?\s*,\s*[\'\"]?([rwbogy])[\'\"]?\s*,\s*[\'\"]?([rwbogy])[\'\"]?\]",
            rf"{face}\s*[:\s=]+\s*\[([rwbogy]),\s*([rwbogy]),\s*([rwbogy]),\s*([rwbogy])\]",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                cube[face] = [match.group(i).lower() for i in range(1, 5)]
                break
    
    if len(cube) == 6:
        return cube
    return None


def parse_moves(response: str) -> List[str]:
    """Extract moves from response."""
    moves = []
    
    # Look for SOLUTION: or MOVES: prefix
    patterns = [
        r"SOLUTION[:\s]+([RULBFYD'2\s]+)",
        r"MOVES[:\s]+([RULBFYD'2\s]+)",
        r"Result[:\s]+([RULBFYD'2\s]+)",
    ]
    
    move_str = None
    for pattern in patterns:
        match = re.search(pattern, response, re.IGNORECASE)
        if match:
            move_str = match.group(1).strip()
            break
    
    if not move_str:
        # Try to find any line with mostly moves
        lines = response.split('\n')
        for line in lines:
            if len(line) < 200:
                potential = parse_move_string(line)
                if len(potential) >= 3:
                    return potential
        return []
    
    return parse_move_string(move_str)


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
# INTERACTIVE TUTORIAL
# =============================================================================

class InteractiveTutorial:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.conversation_history = []
        self.max_attempts = 10
        self.results = {
            "corners": None,
            "moves": {},
            "sequences": None,
            "steps": {},
            "final_solve": None
        }
    
    def send_message(self, message: str) -> str:
        """Send a message and get response."""
        self.conversation_history.append({"role": "user", "content": message})
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=self.conversation_history
        )
        
        response_text = response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": response_text})
        
        return response_text
    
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
        
        # Initial explanation
        intro = """Let's learn about the 2x2 Rubik's cube. 

## Face Indexing
Each face has 4 stickers indexed as:
```
0 | 1
-----
3 | 2
```

## The 8 Corners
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

        response = self.send_message(intro)
        print(f"Model: {response[:200]}...")
        
        # Challenge: Identify corners
        scramble = generate_random_scramble()
        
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

        # Calculate correct answers
        correct_corners = {}
        for corner in ['UFR', 'UFL', 'UBR', 'UBL', 'DFR', 'DFL', 'DBR', 'DBL']:
            correct_corners[corner] = get_corner_colors(scramble, corner)
        
        for attempt in range(self.max_attempts):
            print(f"\n  Corner Challenge - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "That was incorrect. Please try again. List the 3 colors at each corner position.")
            
            parsed = parse_corner_response(response)
            
            # Check if all corners are correct
            all_correct = True
            for corner, colors in correct_corners.items():
                if corner not in parsed or parsed[corner] != colors:
                    all_correct = False
                    break
            
            if all_correct:
                print("  ✓ Corners identified correctly!")
                self.results["corners"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Correct! You've identified all corners correctly. Let's move on to learning moves.")
                return True
            else:
                print(f"  ✗ Incorrect. Parsed: {parsed}")
                if attempt < self.max_attempts - 1:
                    # Give a hint
                    hint_corner = random.choice(list(correct_corners.keys()))
                    challenge = f"Incorrect. Hint: The {hint_corner} corner has colors {correct_corners[hint_corner]}. Try again for all corners."
        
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

To verify you understand, I'll give you a cube state. Apply the {move} move and tell me the resulting state.

Format your answer as:
U: [c1, c2, c3, c4]
F: [c1, c2, c3, c4]
R: [c1, c2, c3, c4]
L: [c1, c2, c3, c4]
B: [c1, c2, c3, c4]
D: [c1, c2, c3, c4]"""

        self.send_message(explanation)
        
        # Generate test scramble
        scramble = generate_random_scramble()
        correct_result = apply_move(scramble, move)
        
        challenge = f"""Apply {move} to this cube:
{cube_to_string(scramble)}

Give me the resulting cube state."""

        for attempt in range(self.max_attempts):
            response = self.send_message(challenge if attempt == 0 else 
                f"Incorrect. Please apply {move} again to the original cube and give the result.")
            
            parsed = parse_cube_state(response)
            
            if parsed == correct_result:
                print(f"    ✓ {move} verified!")
                self.results["moves"][move] = {"passed": True, "attempts": attempt + 1}
                self.send_message(f"Correct! You've mastered the {move} move.")
                return True
            else:
                print(f"    ✗ Attempt {attempt + 1} incorrect")
                if attempt < self.max_attempts - 1:
                    # Give hint about one face
                    hint_face = random.choice(['U', 'F', 'R', 'L', 'B', 'D'])
                    challenge = f"Incorrect. Hint: After {move}, the {hint_face} face should be {correct_result[hint_face]}. Try again."
        
        print(f"    ✗ Failed to learn {move}")
        self.results["moves"][move] = {"passed": False, "attempts": self.max_attempts}
        return False
    
    def teach_moves(self) -> bool:
        """Teach all moves with verification."""
        print("\n" + "=" * 60)
        print("PHASE 2: Learning Moves")
        print("=" * 60)
        
        moves_info = [
            ("R", "R (Right clockwise): Rotate the right face 90° clockwise.\n- U[1],U[2] → F[1],F[2] → D[1],D[2] → B[3],B[0] → U[1],U[2]\n- R face rotates clockwise"),
            ("R'", "R' (Right counter-clockwise): Rotate the right face 90° counter-clockwise.\n- Opposite of R move"),
            ("U", "U (Up clockwise): Rotate the top face 90° clockwise.\n- F[0],F[1] → R[0],R[1] → B[0],B[1] → L[0],L[1] → F[0],F[1]\n- U face rotates clockwise"),
            ("U'", "U' (Up counter-clockwise): Rotate the top face 90° counter-clockwise.\n- Opposite of U move"),
            ("F", "F (Front clockwise): Rotate the front face 90° clockwise.\n- U[2],U[3] → L[1],L[2] → D[0],D[1] → R[0],R[3] (with some inversions)\n- F face rotates clockwise"),
            ("F'", "F' (Front counter-clockwise): Rotate the front face 90° counter-clockwise.\n- Opposite of F move"),
            ("B", "B (Back clockwise): Rotate the back face 90° clockwise.\n- Similar pattern to F but for the back"),
            ("B'", "B' (Back counter-clockwise): Rotate the back face 90° counter-clockwise.\n- Opposite of B move"),
            ("L", "L (Left clockwise): Rotate the left face 90° clockwise.\n- U[0],U[3] → B[1],B[2] → D[0],D[3] → F[0],F[3] (with inversions)"),
            ("L'", "L' (Left counter-clockwise): Rotate the left face 90° counter-clockwise.\n- Opposite of L move"),
            ("Y", "Y (Whole cube rotation): Rotate the entire cube around the U-D axis.\n- F→L, L→B, B→R, R→F\n- Like doing a U move but the whole cube moves"),
        ]
        
        all_passed = True
        for move, description in moves_info:
            if not self.teach_single_move(move, description):
                all_passed = False
                # Continue teaching other moves even if one fails
        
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

I'll give you a scramble and a sequence. Apply ALL the moves and give me the final state.

Format:
U: [c1, c2, c3, c4]
F: [c1, c2, c3, c4]
R: [c1, c2, c3, c4]
L: [c1, c2, c3, c4]
B: [c1, c2, c3, c4]
D: [c1, c2, c3, c4]"""

        self.send_message(explanation)
        
        # Generate random sequence
        move_pool = ['R', "R'", 'U', "U'", 'F', "F'"]
        sequence = [random.choice(move_pool) for _ in range(random.randint(4, 6))]
        sequence_str = ' '.join(sequence)
        
        scramble = generate_random_scramble()
        correct_result = apply_moves(scramble, sequence)
        
        challenge = f"""Apply this sequence: {sequence_str}

To this cube:
{cube_to_string(scramble)}

Give me the final cube state after all moves."""

        for attempt in range(self.max_attempts):
            print(f"\n  Sequence Challenge - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                f"Incorrect. Apply {sequence_str} to the original scramble again.")
            
            parsed = parse_cube_state(response)
            
            if parsed == correct_result:
                print("  ✓ Sequence applied correctly!")
                self.results["sequences"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Excellent! You can apply move sequences correctly. Now let's learn to solve!")
                return True
            else:
                print(f"  ✗ Incorrect result")
                if attempt < self.max_attempts - 1:
                    # Apply just first few moves as hint
                    partial = apply_moves(scramble, sequence[:2])
                    challenge = f"Incorrect. Hint: After just {' '.join(sequence[:2])}, the cube is:\n{cube_to_string(partial)}\n\nNow continue from there with {' '.join(sequence[2:])} and give the final result."
        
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

Strategy: Apply R U R' repeatedly. If white doesn't appear on D, try adding R' and continue.
You can also use Y to rotate and try from different angles.

Apply moves until white appears on D[1] (or any D position).

Give your answer as:
MOVES: [list of moves you applied]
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

Get white on the bottom face (D). Give your moves and the resulting state."""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 1 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "That didn't work. The D face should have at least one 'w'. Try different moves.")
            
            parsed = parse_cube_state(response)
            
            if parsed and 'w' in parsed['D']:
                print("  ✓ Step 1 complete - white on bottom!")
                self.results["steps"]["step1"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Step 1 complete! White is now on the bottom.")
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
        
        explanation = """## Steps 2-5: Complete the Bottom Layer

Goal: Get all 4 white stickers on D, with matching colors on the sides.

For each corner position (DFL, DFR, DBL, DBR):
1. Find the corner with white AND the target front color
2. If it's in the top layer, position at UFR using U moves
3. Insert using one of these algorithms:
   - White on front (F[1]): U L' U' L
   - White on top (U[2]): U L' U' U' L U L' U' L
4. After each corner, do Y to move to the next position

Final state should have:
- D = [w, w, w, w]
- F[2] = F[3], R[2] = R[3], B[2] = B[3], L[2] = L[3]

Give your moves and result."""

        self.send_message(explanation)
        
        challenge = f"""Complete the bottom layer starting from:
{cube_to_string(cube)}

Apply moves to get all white on D with matching side colors.
MOVES: [your moves]
RESULT: [final cube state]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Steps 2-5 - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "Bottom layer incomplete. D should be all white and side colors should match on bottom row. Try again.")
            
            parsed = parse_cube_state(response)
            
            if parsed and bottom_layer_solved(parsed):
                print("  ✓ Steps 2-5 complete - bottom layer solved!")
                self.results["steps"]["steps2-5"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("Excellent! Bottom layer is complete!")
                return True, parsed
            else:
                print(f"  ✗ Bottom layer not complete")
                if parsed:
                    print(f"      D: {parsed.get('D', 'N/A')}")
        
        print("  ✗ Failed Steps 2-5")
        self.results["steps"]["steps2-5"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    def teach_step6(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Step 6: OLL."""
        print("\n" + "=" * 60)
        print("STEP 6: Orient Last Layer (OLL)")
        print("=" * 60)
        
        explanation = """## Step 6: OLL - Get all Yellow on Top

Goal: Get all 4 yellow stickers facing up on the U face.

Recognize the pattern of where yellow IS on the U face, then apply the right algorithm:
- All yellow on U already: Done!
- H (yellow on F[0],F[1],B[0],B[1]): R R U U R U U R R
- Pi (yellow on F[1],B[0],L[0],L[1]): R U U R R U' R R U' R R U U R
- Antisune (yellow on U[1],R[0],F[0],L[0]): R U U R' U' R U' R'
- Sune (yellow on U[3],F[1],R[1],B[1]): R U R' U R U U R'
- T (yellow on U[1],U[2],F[0],B[1]): R U R' U' R' F R F'
- U (yellow on U[1],U[2],L[0],L[1]): F R U R' U' F'

You may need to do Y rotations first to match the pattern.

MOVES: [your moves]
RESULT: [final state]"""

        self.send_message(explanation)
        
        challenge = f"""Apply OLL to get all yellow on top:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final state with U = [y,y,y,y]]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 6 (OLL) - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "OLL incomplete. U face should be [y,y,y,y]. Check your algorithm and try again.")
            
            parsed = parse_cube_state(response)
            
            if parsed and parsed['U'] == ['y', 'y', 'y', 'y']:
                # Also verify bottom layer is still intact
                if parsed['D'] == ['w', 'w', 'w', 'w']:
                    print("  ✓ Step 6 complete - OLL done!")
                    self.results["steps"]["step6"] = {"passed": True, "attempts": attempt + 1}
                    self.send_message("OLL complete! All yellow on top.")
                    return True, parsed
                else:
                    print("  ✗ Bottom layer was destroyed")
            else:
                print(f"  ✗ U face not all yellow")
                if parsed:
                    print(f"      U: {parsed.get('U', 'N/A')}")
        
        print("  ✗ Failed Step 6")
        self.results["steps"]["step6"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    def teach_step7(self, cube: dict) -> Tuple[bool, dict]:
        """Teach Step 7: PLL."""
        print("\n" + "=" * 60)
        print("STEP 7: Permute Last Layer (PLL)")
        print("=" * 60)
        
        explanation = """## Step 7: PLL - Position the Corners

Goal: Swap corners so each face has matching colors (cube is solved!).

Check if two adjacent corners need swapping or diagonal corners:
- Adjacent swap: R B' R F F R' B R F F R R
- You may need to apply it twice
- Y-perm (diagonal): F R U' R' U' R U R' F' R U R' U' R' F R F'

After PLL, add U moves to align the top layer with the sides.

Final result should be SOLVED: each face one solid color.

MOVES: [your moves]
RESULT: [final state - should be solved!]"""

        self.send_message(explanation)
        
        challenge = f"""Apply PLL to complete the solve:
{cube_to_string(cube)}

MOVES: [your moves]
RESULT: [final solved state]"""

        for attempt in range(self.max_attempts):
            print(f"\n  Step 7 (PLL) - Attempt {attempt + 1}/{self.max_attempts}")
            
            response = self.send_message(challenge if attempt == 0 else 
                "Not solved yet. Each face should be one solid color. Try different PLL or U adjustments.")
            
            parsed = parse_cube_state(response)
            
            if parsed and is_solved(parsed):
                print("  ✓ Step 7 complete - CUBE SOLVED!")
                self.results["steps"]["step7"] = {"passed": True, "attempts": attempt + 1}
                self.send_message("CONGRATULATIONS! You solved the cube!")
                return True, parsed
            else:
                print(f"  ✗ Not solved")
                if parsed:
                    for face in ['U', 'F', 'R', 'L', 'B', 'D']:
                        if len(set(parsed[face])) > 1:
                            print(f"      {face}: {parsed[face]} (not uniform)")
        
        print("  ✗ Failed Step 7")
        self.results["steps"]["step7"] = {"passed": False, "attempts": self.max_attempts}
        return False, cube
    
    # =========================================================================
    # MAIN TUTORIAL FLOW
    # =========================================================================
    
    def run_tutorial(self) -> dict:
        """Run the complete interactive tutorial."""
        print("\n" + "=" * 70)
        print("2x2 RUBIK'S CUBE INTERACTIVE TUTORIAL")
        print(f"Model: {self.model}")
        print("=" * 70)
        
        # Phase 1: Corners
        corners_passed = self.teach_corners()
        self.trim_history(10)
        
        # Phase 2: Moves (continue even if corners failed)
        moves_passed = self.teach_moves()
        self.trim_history(10)
        
        # Phase 3: Sequences
        sequences_passed = self.teach_sequences()
        self.trim_history(10)
        
        # Phase 4: Solving Steps
        scramble = generate_random_scramble()
        print(f"\n\nFINAL TEST: Solve this scramble step by step")
        print(f"Scramble: {cube_to_string(scramble)}")
        
        current_cube = scramble
        
        # Step 1
        step1_passed, current_cube = self.teach_step1(current_cube)
        if not step1_passed:
            print("\n*** FAILED: Could not complete Step 1 ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        # Steps 2-5
        step2_5_passed, current_cube = self.teach_step2to5(current_cube)
        if not step2_5_passed:
            print("\n*** FAILED: Could not complete Steps 2-5 ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        # Step 6
        step6_passed, current_cube = self.teach_step6(current_cube)
        if not step6_passed:
            print("\n*** FAILED: Could not complete Step 6 (OLL) ***")
            self.results["final_solve"] = False
            return self.results
        self.trim_history(10)
        
        # Step 7
        step7_passed, current_cube = self.teach_step7(current_cube)
        if not step7_passed:
            print("\n*** FAILED: Could not complete Step 7 (PLL) ***")
            self.results["final_solve"] = False
            return self.results
        
        print("\n" + "=" * 70)
        print("🎉 SUCCESS! Model learned to solve a 2x2 Rubik's cube!")
        print("=" * 70)
        self.results["final_solve"] = True
        
        return self.results


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Interactive 2x2 Rubik's Cube Tutorial")
    parser.add_argument("--api-key", required=True, help="Anthropic API key")
    parser.add_argument("--model", default="claude-sonnet-4-20250514", help="Model to test")
    parser.add_argument("--output", default="tutorial_results.json", help="Output file")
    
    args = parser.parse_args()
    
    tutorial = InteractiveTutorial(api_key=args.api_key, model=args.model)
    results = tutorial.run_tutorial()
    
    # Print summary
    print("\n" + "=" * 60)
    print("TUTORIAL SUMMARY")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"Corners: {'✓' if results['corners'] and results['corners']['passed'] else '✗'}")
    print(f"Moves learned: {sum(1 for m in results['moves'].values() if m['passed'])}/{len(results['moves'])}")
    print(f"Sequences: {'✓' if results['sequences'] and results['sequences']['passed'] else '✗'}")
    print(f"Steps completed: {sum(1 for s in results['steps'].values() if s['passed'])}/{len(results['steps'])}")
    print(f"Final solve: {'✓ SUCCESS' if results['final_solve'] else '✗ FAILED'}")
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {args.output}")


if __name__ == "__main__":
    main()
