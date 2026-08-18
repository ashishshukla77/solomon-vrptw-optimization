import csv,time
from pathlib import Path
from .vrptw import read_solomon, solution_metrics
from .heuristics import feasible_insertion, savings_heuristic, two_opt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"solomon"; RESULTS=ROOT/"results"

def run_instance(path):
    inst=read_solomon(path); rows=[]
    methods=[
        ("feasible_insertion",feasible_insertion),
        ("insertion_plus_2opt",lambda x:two_opt(feasible_insertion(x),x)),
        ("savings_plus_2opt",lambda x:two_opt(savings_heuristic(x),x)),
    ]
    for method,fn in methods:
        t0=time.perf_counter(); routes=fn(inst); elapsed=time.perf_counter()-t0
        v,d,load=solution_metrics(routes,inst)
        rows.append({"instance":inst.name,"customers":len(inst.customers)-1,
                     "method":method,"vehicles":v,"distance":round(d,6),
                     "total_demand":load,"runtime_sec":round(elapsed,6)})
    return rows

def main():
    RESULTS.mkdir(exist_ok=True); rows=[]
    for f in sorted(DATA.glob("*.txt")): rows.extend(run_instance(f))
    with open(RESULTS/"heuristic_results.csv","w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"Completed {len(set(r['instance'] for r in rows))} instances and {len(rows)} method runs.")
if __name__=="__main__": main()
