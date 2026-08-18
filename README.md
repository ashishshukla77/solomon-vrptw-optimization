# Vehicle Routing with Time Windows: Heuristic & Exact Optimization

**IEOR / Operations Research Self Project — 2026**

A reproducible study of the capacitated **Vehicle Routing Problem with Time Windows (VRPTW)** using the standard **Solomon 100-customer benchmark**.

## What this project demonstrates
- Combinatorial optimization
- Vehicle routing and scheduling
- Hard vehicle-capacity and customer time-window feasibility
- Feasible insertion construction heuristic
- 2-opt local search
- Exact MILP on a reduced benchmark instance
- Benchmark comparison against published best-known values
- Reproducible experiment outputs

## Dataset
The repository contains the **56 standard Solomon 100-customer instances** supplied from the benchmark backup ZIP. The instances cover the C, R and RC families.

Authoritative benchmark page:
https://www.sintef.no/projectweb/top/vrptw/100-customers/

SINTEF describes the benchmark's hierarchical objective as:
1. minimize number of vehicles;
2. subject to that, minimize total Euclidean distance.

Distance and travel time are calculated with double precision; published distances are rounded to two decimals.

## Our experiment
We ran two scalable policies on all **56 × 100-customer instances**:
1. feasible insertion construction;
2. feasible insertion + 2-opt local search.

Results are stored in:
- `results/heuristic_results.csv`
- `results/benchmark_comparison.csv`
- `results/benchmark_aggregate.json`

The experiment found that 2-opt:
- improved total route distance on **36/56 instances (64.3%)**;
- reduced average route distance by **1.40%**;
- achieved a **1.30% weighted reduction** across all 56 instances;
- reached a maximum single-instance reduction of **6.71%**;
- preserved the vehicle count on every instance.

These are **our computed results**, generated from the included raw instances and source code.

## Exact optimization
`src/exact_milp.py` formulates a reduced **10-customer C101 sub-instance** as a MILP with:
- binary arc variables;
- customer predecessor/successor constraints;
- fixed vehicle count;
- time-window constraints;
- travel-time propagation;
- cumulative-load constraints.

HiGHS solved the reduced instance to **optimality**, with objective value **85.2465** under the implemented formulation.

This exact result is deliberately restricted to a small instance; the 100-customer benchmark is evaluated with scalable heuristics.

## Reproduce
```bash
pip install -r requirements.txt
python -m pytest -q
python -m src.run_benchmark
python -m src.exact_milp
python src/plot_results.py
```

## Traceability
Every experimental metric in `results/` is generated from:
`data/solomon/*.txt` → `src/vrptw.py` → `src/heuristics.py` → `src/run_benchmark.py`.

Published reference values are kept separately in:
`results/sintef_best_known_reference.csv`

They are never presented as our own results.

## Data provenance
See `docs/data_provenance.md` for source and attribution details.
