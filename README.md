# Exact Cover Blitz: Fastest 64-Board Solver Wins

[![make.fun · u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![rank](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/geekyfoxlab/exact-cover-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![reward](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/geekyfoxlab/exact-cover-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)

High-speed pure-Python 3.13 lexicographically-smallest exact cover solver for [make.fun's Exact Cover Blitz](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b) ($21.90+ USDC bounty).

## Overview

- **Entrypoint**: `main.py` (Python 3.13 standard library only, `-P -s` safe)
- **Algorithm**: Duplicate-mask pruning + 64-bit row-compatibility bit-parallel MRV + 30-bit column-subset memoization (`STRATEGY.md`).
- **License**: MIT (`LICENSE`)
