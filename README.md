<img src="https://img.shields.io/badge/ACL%20Findings-2026-blue" alt="ACL Findings 2026"/> <img src="https://img.shields.io/badge/License-MIT-green" alt="License: MIT"/> <img src="https://img.shields.io/badge/Python-3.8%2B-blue" alt="Python 3.8+"/>

# NITI: Verifier-Grounded Plan Concretization Through Digital Twin Execution

> **Accepted at ACL Findings 2026**

**NITI** is a benchmark framework for evaluating Large Language Models on 2x2 Rubik's Cube solving. It demonstrates that even frontier LLMs with "PhD-level intelligence" struggle with planning tasks that children under 7 can solve in seconds—and measures how teaching methods and verification improve performance.

The framework:
1. 📚 **Teaches** an LLM a step-by-step solving method (7-step Ortega-style approach)
2. 🧪 **Tests** the model on a set of scrambled cube states
3. ✅ **Verifies** solutions by simulating moves on a digital twin of the cube
4. 📊 **Reports** success/failure statistics with ground-truth verification

---

## 📋 Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [How It Works](#how-it-works)
- [The 7-Step Solving Method](#the-7-step-solving-method)
- [Cube Representation](#cube-representation)
- [Usage](#usage)
- [Benchmark Results](#benchmark-results)
- [Repository Structure](#repository-structure)
- [Citation](#citation)
- [Acknowledgments](#acknowledgments)
- [License](#license)

---

## Overview

### The Problem

LLMs consistently fail at sequential planning tasks requiring:
- **State tracking** - Understanding how moves transform cube state
- **Long-horizon planning** - Executing multi-step action sequences
- **Spatial reasoning** - Visualizing 3D rotations from text descriptions

### Our Approach

NITI addresses this by:
1. **Teaching**: Providing a structured tutorial with explicit algorithms
2. **Testing**: Presenting scrambled cube states in a consistent format
3. **Verifying**: Using a digital twin simulator to check if solutions actually work
4. **Iterating**: Maintaining conversation history for in-context learning

This separates what the model *claims* to solve from what is *actually* solved—a critical distinction the planning community emphasizes.

---

## Installation

### Requirements

- Python 3.8+
- Anthropic API key

### Setup

```bash
# Clone the repository
git clone https://github.com/ImpactLabASU/ACLNITI.git
cd ACLNITI/CubeCode

# Install dependencies
pip install anthropic
```

---

## Quick Start

```bash
# Run benchmark with 50 test scrambles
python rubiks_2x2_benchmark.py --api-key YOUR_API_KEY --model claude-sonnet-4-20250514 --num-scrambles 50

# Use random scrambles instead of test set
python rubiks_2x2_benchmark.py --api-key YOUR_API_KEY --random --num-scrambles 25

# Save results to custom file
python rubiks_2x2_benchmark.py --api-key YOUR_API_KEY --output my_results.json
```

---

## How It Works

### 1. Tutorial Phase

The benchmark first sends a comprehensive tutorial teaching the model:
- Face indexing system (0-3 for each face's 4 stickers)
- Color scheme (White opposite Yellow, Red opposite Orange, Blue opposite Green)
- Move notation (R, R', U, U', F, F', L, L', B, B', Y)
- The complete 7-step solving method with algorithms

### 2. Testing Phase

For each scramble, the benchmark:
1. Sends the cube state in format: `U:[a,b,c,d] F:[...] R:[...] L:[...] B:[...] D:[...]`
2. Receives the model's solution attempt
3. Extracts moves from the response (looks for `SOLUTION: [moves]` format)
4. **Verifies by simulation**: Applies extracted moves to the scrambled state
5. Checks if the resulting cube is solved (each face has one color)

### 3. Verification (Digital Twin)

The key insight: **Don't trust the model's claims—verify them.**

```python
def verify_solution(scramble, moves):
    cube = copy(scramble)
    for move in moves:
        cube = apply_move(cube, move)
    return is_solved(cube)  # Each face has one color
```

This catches cases where the model claims success but the solution doesn't actually work.

---

## The 7-Step Solving Method

The tutorial teaches this Ortega-style method:

| Step | Goal | Key Algorithm |
|------|------|---------------|
| 1 | Get white on bottom | `R U R'` repeated, then Y rotations |
| 2-5 | Solve bottom layer corners | Case-based insertion (1a, 1b, 1c) |
| 6 | OLL (Orient Last Layer) | 7 cases: H, Pi, Antisune, Sune, L, T, U |
| 7 | PLL (Permute Last Layer) | Adjacent swap, Y-perm, or solved |

### OLL Algorithms (Step 6)

| Pattern | Yellow Positions | Algorithm |
|---------|------------------|-----------|
| H | F[0],F[1],B[0],B[1] | `R2 U2 R U2 R2` |
| Pi | F[1],B[0],L[0],L[1] | `R U2 R2 U' R2 U' R2 U2 R` |
| Antisune | U[1],F[0],R[0],L[0] | `R U2 R' U' R U' R'` |
| Sune | U[3],F[1],R[1],B[1] | `R U R' U R U2 R'` |
| L | U[0],U[2],F[0],R[1] | `F R' F' R U R U' R'` |
| T | U[1],U[2],F[0],B[1] | `R U R' U' R' F R F'` |
| U | U[1],U[2],L[0],L[1] | `F R U R' U' F'` |

### PLL Algorithms (Step 7)

| Case | Algorithm |
|------|-----------|
| Adjacent swap | `R B' R F2 R' B R F2 R2` |
| Y-perm (diagonal) | `F R U' R' U' R U R' F' R U R' U' R' F R F'` |

---

## Cube Representation

### Face Indexing

Each face has 4 stickers indexed as:
```
0 | 1
-----
3 | 2
```

### Color Scheme

| Face | Color | Opposite |
|------|-------|----------|
| U (Up) | Yellow (y) | White |
| D (Down) | White (w) | Yellow |
| F (Front) | Red (r) | Orange |
| B (Back) | Orange (o) | Red |
| R (Right) | Green (g) | Blue |
| L (Left) | Blue (b) | Green |

### Input Format

Scrambles are provided as:
```
U:[y,r,g,b] F:[r,w,o,g] R:[g,b,y,w] L:[b,o,r,y] B:[o,g,w,r] D:[w,y,b,o]
```

### Move Notation

| Move | Description |
|------|-------------|
| `R` | Right face clockwise 90° |
| `R'` | Right face counter-clockwise 90° |
| `U` | Up face clockwise 90° |
| `U'` | Up face counter-clockwise 90° |
| `F` | Front face clockwise 90° |
| `F'` | Front face counter-clockwise 90° |
| `L` | Left face clockwise 90° |
| `L'` | Left face counter-clockwise 90° |
| `B` | Back face clockwise 90° |
| `B'` | Back face counter-clockwise 90° |
| `Y` | Rotate entire cube (F→L→B→R→F) |

---

## Usage

### Command Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--api-key` | *required* | Your Anthropic API key |
| `--model` | `claude-sonnet-4-20250514` | Model to benchmark |
| `--num-scrambles` | `50` | Number of scrambles to test |
| `--output` | `benchmark_results.json` | Output file path |
| `--random` | `False` | Use random scrambles instead of test set |

### Example Commands

```bash
# Test Claude Sonnet on 50 predefined scrambles
python rubiks_2x2_benchmark.py \
    --api-key $ANTHROPIC_API_KEY \
    --model claude-sonnet-4-20250514 \
    --num-scrambles 50

# Test Claude Opus on random scrambles
python rubiks_2x2_benchmark.py \
    --api-key $ANTHROPIC_API_KEY \
    --model claude-opus-4-20250514 \
    --random \
    --num-scrambles 100

# Test with custom output file
python rubiks_2x2_benchmark.py \
    --api-key $ANTHROPIC_API_KEY \
    --output results/opus_benchmark.json
```

### Output Format

Results are saved as JSON:

```json
{
  "model": "claude-sonnet-4-20250514",
  "total": 50,
  "successful": 42,
  "failed": 8,
  "success_rate": 84.0,
  "scramble_results": [
    {
      "scramble": {"U": ["g","r","o","y"], "F": [...], ...},
      "actually_solved": true,
      "claims_solved": true,
      "move_count": 23,
      "extracted_moves": ["R", "U", "R'", ...]
    },
    ...
  ]
}
```

### Key Metrics

| Metric | Description |
|--------|-------------|
| `actually_solved` | Ground-truth: Did the moves solve the cube? (Verified by simulation) |
| `claims_solved` | Did the model claim it solved the cube? |
| `move_count` | Number of moves extracted from response |
| `success_rate` | Percentage of `actually_solved` = true |

---

## Benchmark Results

### Test Set

The benchmark includes 50 predefined scrambles covering diverse configurations. Scrambles are validated to ensure exactly 4 of each color.

### Sample Output

```
============================================================
2x2 Rubik's Cube Benchmark
Model: claude-sonnet-4-20250514
Scrambles: 50
============================================================

Teaching claude-sonnet-4-20250514 the solving method...
Model acknowledged: I understand the 7-step method...

Solving scramble 1/50...
  ✓ Verified solved! (18 moves)
Solving scramble 2/50...
  ✗ CLAIMED solved but verification FAILED (24 moves extracted)
Solving scramble 3/50...
  ✓ Verified solved! (21 moves)
...

============================================================
RESULTS
============================================================
Model: claude-sonnet-4-20250514
Total scrambles: 50
Successful: 42
Failed: 8
Success rate: 84.0%

Results saved to benchmark_results.json
```

---

## Repository Structure

```
ACLNITI/
├── CubeCode/
│   └── rubiks_2x2_benchmark.py    # Main benchmark script
│
├── 2x2_rubiks_cube_full_conversation_Opus4.5.pdf  # Example conversation
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── LICENSE                        # License information
```

### Code Components

The benchmark script contains:

| Component | Description |
|-----------|-------------|
| `TUTORIAL_PROMPT` | Complete 7-step method tutorial sent to model |
| `apply_move()` | Simulates a single move on cube state |
| `is_solved()` | Checks if cube is solved (each face one color) |
| `generate_random_scramble()` | Creates random valid scramble |
| `TEST_SCRAMBLES` | 50 predefined test scrambles |
| `RubiksBenchmark` | Main class orchestrating the benchmark |

---

## Extending the Benchmark

### Adding New Models

Simply change the `--model` argument:

```bash
python rubiks_2x2_benchmark.py --api-key $KEY --model claude-opus-4-20250514
python rubiks_2x2_benchmark.py --api-key $KEY --model claude-haiku-4-20250514
```

### Using Custom Scrambles

```python
from rubiks_2x2_benchmark import RubiksBenchmark, is_valid_scramble

my_scrambles = [
    {"U": ["r","g","b","y"], "F": [...], "R": [...], "L": [...], "B": [...], "D": [...]},
    # ... more scrambles
]

# Validate scrambles
for s in my_scrambles:
    assert is_valid_scramble(s), "Invalid scramble!"

benchmark = RubiksBenchmark(api_key="...", model="claude-sonnet-4-20250514")
results = benchmark.run_benchmark(scrambles=my_scrambles)
```

### Modifying the Tutorial

Edit the `TUTORIAL_PROMPT` string to test different teaching approaches:

```python
TUTORIAL_PROMPT = '''Your modified tutorial here...'''
```

---

## Citation

If you use NITI in your research, please cite:

```bibtex
@inproceedings{niti2026,
    title={NITI: Verifier-Grounded Plan Concretization Through Digital Twin Execution},
    author={[Authors]},
    booktitle={Findings of the Association for Computational Linguistics: ACL 2026},
    year={2026},
    publisher={Association for Computational Linguistics}
}
```

---

## Acknowledgments

This work was partially supported by:
- **DARPA FIRE Program**
- **NSF FDTBiotech**

We thank the World Cubing Association community for standardized notation and the automated planning community for insights on rigorous evaluation.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Contact

- **Lab**: [Impact Lab @ ASU](https://github.com/ImpactLabASU)
- **School**: [School of Computing and Augmented Intelligence (SCAI), ASU](https://scai.engineering.asu.edu/)
- **Issues**: [GitHub Issues](https://github.com/ImpactLabASU/ACLNITI/issues)

---

<p align="center">
  <b>NITI</b> - Teaching LLMs to solve Rubik's Cubes with verified execution
  <br>
  <i>"PhD-level intelligence" meets children's puzzle</i>
</p>
