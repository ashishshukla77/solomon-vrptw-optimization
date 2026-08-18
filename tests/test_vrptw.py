from pathlib import Path
from src.vrptw import read_solomon, route_metrics
from src.heuristics import feasible_insertion, two_opt

ROOT=Path(__file__).resolve().parents[1]

def test_parser():
    inst=read_solomon(ROOT/"data/solomon/c101.txt")
    assert len(inst.customers)==101
    assert inst.capacity==200

def test_heuristic_feasible():
    inst=read_solomon(ROOT/"data/solomon/c101.txt")
    routes=feasible_insertion(inst)
    assert sorted(sum(routes, []))==list(range(1,101))
    assert all(route_metrics(r,inst) is not None for r in routes)

def test_two_opt_feasible():
    inst=read_solomon(ROOT/"data/solomon/c101.txt")
    routes=two_opt(feasible_insertion(inst),inst)
    assert sorted(sum(routes, []))==list(range(1,101))
    assert all(route_metrics(r,inst) is not None for r in routes)
