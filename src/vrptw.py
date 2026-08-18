from dataclasses import dataclass
from pathlib import Path
import math

@dataclass(frozen=True)
class Customer:
    id: int
    x: float
    y: float
    demand: float
    ready: float
    due: float
    service: float

@dataclass
class Instance:
    name: str
    vehicles: int
    capacity: float
    customers: list[Customer]

def read_solomon(path):
    lines = Path(path).read_text().splitlines()
    name = lines[0].strip()
    v = cap = None
    customers = []
    for line in lines:
        p = line.split()
        if len(p) == 2 and p[0].isdigit() and v is None:
            v, cap = int(p[0]), float(p[1])
        elif len(p) == 7 and p[0].lstrip("-").isdigit():
            customers.append(Customer(*(int(p[0]), *map(float, p[1:]))))
    if not customers or v is None:
        raise ValueError(f"Could not parse Solomon instance: {path}")
    return Instance(name, v, cap, customers)

def dist(a, b):
    return math.hypot(a.x-b.x, a.y-b.y)

def route_metrics(route, inst):
    depot = inst.customers[0]
    t = depot.ready
    load = 0.0
    distance = 0.0
    prev = depot
    for idx in route:
        c = inst.customers[idx]
        distance += dist(prev, c)
        t = max(t + dist(prev, c), c.ready)
        if t > c.due + 1e-9:
            return None
        t += c.service
        load += c.demand
        prev = c
    distance += dist(prev, depot)
    t += dist(prev, depot)
    if load > inst.capacity + 1e-9 or t > depot.due + 1e-9:
        return None
    return distance, load, t

def solution_metrics(routes, inst):
    vals = [route_metrics(r, inst) for r in routes]
    if any(v is None for v in vals):
        raise ValueError("Infeasible route set")
    return len(routes), sum(v[0] for v in vals), sum(v[1] for v in vals)
