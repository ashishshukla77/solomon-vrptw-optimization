from .vrptw import route_metrics

def feasible_insertion(inst):
    """Scalable deterministic insertion heuristic.

    Customers are processed by earliest due date. Each customer is inserted at
    the feasible position with minimum incremental route distance. If no
    existing route can accept it, a new route is opened.
    """
    unserved = sorted(range(1, len(inst.customers)),
                      key=lambda i: (inst.customers[i].due, inst.customers[i].ready, i))
    routes=[]
    for i in unserved:
        best=None
        for r_idx, route in enumerate(routes):
            old=route_metrics(route, inst)[0]
            for pos in range(len(route)+1):
                cand=route[:pos]+[i]+route[pos:]
                m=route_metrics(cand, inst)
                if m is not None:
                    key=(m[0]-old, r_idx, pos)
                    if best is None or key<best[0]:
                        best=(key,r_idx,pos)
        solo=route_metrics([i],inst)
        if solo is not None:
            newkey=(solo[0], len(routes), 0)
            if best is None:
                best=(newkey,len(routes),0)
        if best is None:
            raise RuntimeError(f"Customer {i} cannot be routed feasibly")
        _,r,pos=best
        if r==len(routes):
            routes.append([i])
        else:
            routes[r].insert(pos,i)
    return routes

def two_opt(routes, inst):
    routes=[r[:] for r in routes]
    improved=True
    while improved:
        improved=False
        for k,r in enumerate(routes):
            if len(r)<4: continue
            base=route_metrics(r,inst)[0]
            best=None
            for i in range(len(r)-2):
                for j in range(i+2,len(r)):
                    cand=r[:i]+list(reversed(r[i:j+1]))+r[j+1:]
                    m=route_metrics(cand,inst)
                    if m is not None and m[0] < base-1e-9:
                        key=(m[0],i,j)
                        if best is None or key<best[0]:
                            best=(key,cand)
            if best is not None:
                routes[k]=best[1]
                improved=True
                break
    return routes


def savings_heuristic(inst):
    """Clarke-Wright savings with capacity/time-window feasibility checks."""
    routes=[[i] for i in range(1,len(inst.customers))]
    savings=[]
    depot=inst.customers[0]
    for i in range(1,len(inst.customers)):
        for j in range(1,len(inst.customers)):
            if i==j: continue
            s=route_dist(inst,[i],depot)+route_dist(inst,[j],depot)-route_dist(inst,[i,j],depot)
            savings.append((s,i,j))
    savings.sort(reverse=True)
    for _,i,j in savings:
        ri=rj=None
        for k,r in enumerate(routes):
            if i in r: ri=k
            if j in r: rj=k
            if ri is not None and rj is not None: break
        if ri is None or rj is None or ri==rj: continue
        a,b=routes[ri],routes[rj]
        candidates=[]
        if a[-1]==i and b[0]==j: candidates.append(a+b)
        if a[0]==i and b[-1]==j: candidates.append(b+a)
        if a[-1]==i and b[-1]==j: candidates.append(a+list(reversed(b)))
        if a[0]==i and b[0]==j: candidates.append(list(reversed(a))+b)
        best=None
        for cand in candidates:
            m=route_metrics(cand,inst)
            if m is not None and (best is None or m[0]<best[0]):
                best=(m[0],cand)
        if best:
            new=best[1]
            for idx in sorted([ri,rj],reverse=True): routes.pop(idx)
            routes.append(new)
    return routes

def route_dist(inst,route,depot):
    if not route: return 0
    prev=depot; d=0
    for i in route:
        c=inst.customers[i]; d+=((prev.x-c.x)**2+(prev.y-c.y)**2)**0.5; prev=c
    d+=((prev.x-depot.x)**2+(prev.y-depot.y)**2)**0.5
    return d
