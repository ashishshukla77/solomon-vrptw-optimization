"""
Small-instance exact MILP for VRPTW using scipy.optimize.milp.

Purpose:
- Demonstrate an exact mathematical optimization formulation on a reduced
  C101 instance where an exact solve is computationally practical.
- Full 100-customer instances are handled by the scalable heuristics.

Variables:
x[i,j] = 1 if arc i->j is used
t[i]   = service start time at customer i
u[i]   = cumulative load after serving customer i
"""
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
from .vrptw import read_solomon, dist

def solve_small(path, n_customers=10, vehicles=2, time_limit=60):
    inst=read_solomon(path)
    nodes=list(range(n_customers+1))  # depot + first n customers
    cust=inst.customers
    arcs=[(i,j) for i in nodes for j in nodes if i!=j]
    x_index={a:k for k,a in enumerate(arcs)}
    t_index={i:len(arcs)+i-1 for i in nodes if i!=0}
    u_index={i:len(arcs)+n_customers+i-1 for i in nodes if i!=0}
    nvar=len(arcs)+2*n_customers

    c=np.zeros(nvar)
    for (i,j),k in x_index.items():
        c[k]=dist(cust[i],cust[j])

    integrality=np.zeros(nvar)
    for k in x_index.values(): integrality[k]=1
    lb=np.zeros(nvar); ub=np.full(nvar,np.inf)
    for k in x_index.values(): ub[k]=1

    rows=[]; lows=[]; highs=[]
    def add(coeff, lo, hi):
        rows.append(coeff); lows.append(lo); highs.append(hi)

    # Each customer has exactly one predecessor and successor.
    for j in range(1,n_customers+1):
        coeff={x_index[(i,j)]:1 for i in nodes if i!=j}
        add(coeff,1,1)
        coeff={x_index[(j,k)]:1 for k in nodes if k!=j}
        add(coeff,1,1)

    # Exactly K routes leave/return to depot.
    add({x_index[(0,j)]:1 for j in range(1,n_customers+1)},vehicles,vehicles)
    add({x_index[(i,0)]:1 for i in range(1,n_customers+1)},vehicles,vehicles)

    Q=inst.capacity
    Mtime=2000
    Mload=Q+max(c.demand for c in cust)
    # Time windows.
    for i in range(1,n_customers+1):
        cst=cust[i]
        add({t_index[i]:1},cst.ready,cst.due)
    # Travel + service time.
    for i,j in arcs:
        if j==0: continue
        coeff={t_index[j]:1}
        if i!=0: coeff[t_index[i]]=-1
        rhs=Mtime-cust[i].service-dist(cust[i],cust[j])
        # t_j - t_i >= service_i + travel - M(1-x)
        # -> t_j - t_i - M*x >= service+travel-M
        coeff[x_index[(i,j)]]=-Mtime
        lo=cust[i].service+dist(cust[i],cust[j])-Mtime
        add(coeff,lo,np.inf)
    # Capacity / subtour elimination via cumulative load.
    for i in range(1,n_customers+1):
        add({u_index[i]:1},cust[i].demand,Q)
    for i,j in arcs:
        if i==0 or j==0: continue
        coeff={u_index[j]:1,u_index[i]:-1,x_index[(i,j)]:-Mload}
        lo=cust[j].demand-Mload
        add(coeff,lo,np.inf)

    A=lil_matrix((len(rows),nvar))
    for r,d in enumerate(rows):
        for k,v in d.items(): A[r,k]=v
    res=milp(c, integrality=integrality, bounds=Bounds(lb,ub),
             constraints=LinearConstraint(A.tocsr(),np.array(lows),np.array(highs)),
             options={"time_limit":time_limit})
    return res, inst, arcs, x_index

if __name__=="__main__":
    root=__import__("pathlib").Path(__file__).resolve().parents[1]
    res,inst,arcs,xidx=solve_small(root/"data/solomon/c101.txt")
    print("status:",res.message)
    print("objective:",None if res.fun is None else round(res.fun,4))
