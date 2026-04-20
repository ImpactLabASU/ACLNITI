# 2x2 Rubik's Cube Solver Benchmark Suite

This package contains tools to teach Claude models how to solve 2x2 Rubik's cubes and benchmark their performance.

## Files

1. **rubiks_2x2_benchmark.py** - API-based benchmark tool that teaches and tests Claude models
2. **rubiks_2x2_solver.py** - Standalone solver that implements the algorithm directly
3. **rubiks_2x2_scrambles.json** - Collection of 50 test scrambles

## Requirements

```bash
pip install anthropic
```

## Usage

### Option 1: Benchmark a Claude Model via API

```bash
python rubiks_2x2_benchmark.py --api-key YOUR_API_KEY --model claude-sonnet-4-20250514 --num-scrambles 50
```

Arguments:
- `--api-key`: Your Anthropic API key (required)
- `--model`: Model to test (default: claude-sonnet-4-20250514)
- `--num-scrambles`: Number of scrambles to test (default: 50)
- `--output`: Output file for results (default: benchmark_results.json)
- `--random`: Use random scrambles instead of the test set

### Option 2: Run Standalone Solver (No API needed)

```bash
# Run all test scrambles
python rubiks_2x2_solver.py

# Solve a specific scramble
python rubiks_2x2_solver.py '{"U":["r","b","o","b"], "F":["w","g","g","g"], "R":["w","r","g","w"], "L":["w","o","y","o"], "B":["y","b","b","y"], "D":["r","r","o","y"]}'
```

## The Solving Method

The solver uses a 7-step layer-by-layer method:

1. **Step 1**: Get white on the bottom face (D)
2. **Steps 2-5**: Solve each bottom layer corner one at a time
3. **Step 6**: OLL (Orient Last Layer) - Get all yellow facing up
4. **Step 7**: PLL (Permute Last Layer) - Position corners correctly

### OLL Cases
- Solved, H, Pi, Antisune, Sune, L, T, U

### PLL Cases
- None (skip), Adjacent swap, Adjacent x2, Y-perm

## Cube Notation

### Face Indexing
```
0 | 1
-----
3 | 2
```

### Colors
- w = white (bottom when solved)
- y = yellow (top when solved)
- r = red
- o = orange
- b = blue
- g = green

### Input Format
```json
{
  "U": ["color", "color", "color", "color"],
  "F": ["color", "color", "color", "color"],
  "R": ["color", "color", "color", "color"],
  "L": ["color", "color", "color", "color"],
  "B": ["color", "color", "color", "color"],
  "D": ["color", "color", "color", "color"]
}
```

## Expected Results

With the layer-by-layer method, solutions typically range from 40-100 moves.
Success rate should be 100% for valid scrambles (no corner twists).

## Comparing Models

To compare different Claude models:

```bash
# Test Opus
python rubiks_2x2_benchmark.py --api-key $KEY --model claude-opus-4-20250514 --output opus_results.json

# Test Sonnet
python rubiks_2x2_benchmark.py --api-key $KEY --model claude-sonnet-4-20250514 --output sonnet_results.json

# Test Haiku
python rubiks_2x2_benchmark.py --api-key $KEY --model claude-haiku-4-20250514 --output haiku_results.json
```

Then compare the JSON result files for success rates and any differences in solving approach.
