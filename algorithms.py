import random
from utils import route_cost, total_cost, is_feasible

def split_procedure(n, W, L, q, c, d, S):
    V = [float('inf')] * (n + 1)
    P = [0] * (n + 1)
    V[0] = 0
    
    for i in range(1, n + 1):
        load = 0
        cost = 0
        j = i
        while j <= n:
            cust = S[j]
            load += q[cust]
            if load > W:
                break
            if i == j:
                cost = c[0][cust] + d[cust] + c[cust][0]
            else:
                prev = S[j-1]
                cost = cost - c[prev][0] + c[prev][cust] + d[cust] + c[cust][0]
            if cost <= L + 0.001:
                if V[i-1] + cost < V[j]:
                    V[j] = V[i-1] + cost
                    P[j] = i - 1
                j += 1
            else:
                break
    return V, P

def extract_routes(n, S, P):
    routes = []
    curr = n
    while curr > 0:
        prev = P[curr]
        if prev == curr:
            break
        routes.append([S[k] for k in range(prev + 1, curr + 1)])
        curr = prev
    routes.reverse()
    return routes

def clarke_wright(n, W, L, q, c, d):
    savings = []
    for i in range(1, n+1):
        for j in range(i+1, n+1):
            savings.append((c[i][0] + c[j][0] - c[i][j], i, j))
    savings.sort(key=lambda x: x[0], reverse=True)
    
    routes = [[i] for i in range(1, n+1)]
    for _, i, j in savings:
        ri = next((r for r in routes if i in r), None)
        rj = next((r for r in routes if j in r), None)
        if ri and rj and ri != rj:
            if (ri[0] == i or ri[-1] == i) and (rj[0] == j or rj[-1] == j):
                if ri[-1] == i and rj[0] == j:
                    new = ri + rj
                elif ri[0] == i and rj[-1] == j:
                    new = rj + ri
                elif ri[0] == i and rj[0] == j:
                    new = ri[::-1] + rj
                elif ri[-1] == i and rj[-1] == j:
                    new = ri + rj[::-1]
                else:
                    continue
                if sum(q[c] for c in new) <= W:
                    cost = route_cost(new, c, d)
                    if cost <= L + 0.001:
                        routes.remove(ri)
                        routes.remove(rj)
                        routes.append(new)
    return routes

def two_opt(route, c, d):
    best = route[:]
    improved = True
    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 1, len(best)):
                new = best[:i] + best[i:j+1][::-1] + best[j+1:]
                if route_cost(new, c, d) < route_cost(best, c, d) - 0.001:
                    best = new
                    improved = True
    return best

def apply_move_M1(routes, ru, pu, rv, pv):
    if ru >= len(routes) or pu >= len(routes[ru]):
        return False
    cust = routes[ru].pop(pu)
    if ru == rv and pu < pv:
        pv -= 1
    if rv >= len(routes):
        routes.append([cust])
    else:
        routes[rv].insert(pv + 1, cust)
    return True

def apply_move_M4(routes, ru, pu, rv, pv):
    if ru >= len(routes) or rv >= len(routes):
        return False
    if pu >= len(routes[ru]) or pv >= len(routes[rv]):
        return False
    cust_u = routes[ru][pu]
    cust_v = routes[rv][pv]
    routes[ru][pu] = cust_v
    routes[rv][pv] = cust_u
    return True

def apply_move_M7(routes, ru, pu, pv):
    if ru >= len(routes):
        return False
    if pu > pv:
        pu, pv = pv, pu
    if pv - pu < 1:
        return False
    routes[ru] = routes[ru][:pu] + routes[ru][pu:pv+1][::-1] + routes[ru][pv+1:]
    return True

def apply_move_M8(routes, ru, pu, rv, pv):
    if ru >= len(routes) or rv >= len(routes):
        return False
    if pu + 1 >= len(routes[ru]) or pv + 1 >= len(routes[rv]):
        return False
    u = routes[ru][pu]
    x = routes[ru][pu+1]
    v = routes[rv][pv]
    y = routes[rv][pv+1]
    routes[ru][pu:pu+2] = [v, y]
    routes[rv][pv:pv+2] = [u, x]
    return True

def apply_move_M9(routes, ru, pu, rv, pv):
    if ru >= len(routes) or rv >= len(routes):
        return False
    if pu + 1 >= len(routes[ru]) or pv + 1 >= len(routes[rv]):
        return False
    u = routes[ru][pu]
    x = routes[ru][pu+1]
    v = routes[rv][pv]
    y = routes[rv][pv+1]
    routes[ru][pu:pu+2] = [u, y]
    routes[rv][pv:pv+2] = [x, v]
    return True

def local_search_prins(n, W, L, q, c, d, routes, max_iter=50):
    best_routes = [r[:] for r in routes]
    best_cost = total_cost(best_routes, c, d)
    
    for _ in range(max_iter):
        improved = False
        customers = []
        for r_idx, r in enumerate(best_routes):
            for pos, cust in enumerate(r):
                customers.append((cust, r_idx, pos))
        random.shuffle(customers)
        
        for u, ru, pu in customers:
            if ru >= len(best_routes):
                continue
            x = None
            if pu + 1 < len(best_routes[ru]):
                x = best_routes[ru][pu + 1]
            
            for rv in range(len(best_routes)):
                for pv in range(len(best_routes[rv]) + 1):
                    v = best_routes[rv][pv] if pv < len(best_routes[rv]) else None
                    y = None
                    if pv + 1 < len(best_routes[rv]):
                        y = best_routes[rv][pv + 1]
                    
                    new_routes = [r[:] for r in best_routes]
                    if apply_move_M1(new_routes, ru, pu, rv, pv):
                        if is_feasible(new_routes, W, L, q, c, d):
                            new_cost = total_cost(new_routes, c, d)
                            if new_cost < best_cost - 0.01:
                                best_routes, best_cost, improved = new_routes, new_cost, True
                                break
                    
                    if v is not None:
                        new_routes = [r[:] for r in best_routes]
                        if apply_move_M4(new_routes, ru, pu, rv, pv):
                            if is_feasible(new_routes, W, L, q, c, d):
                                new_cost = total_cost(new_routes, c, d)
                                if new_cost < best_cost - 0.01:
                                    best_routes, best_cost, improved = new_routes, new_cost, True
                                    break
                    
                    if ru == rv and abs(pu - pv) > 1:
                        new_routes = [r[:] for r in best_routes]
                        if apply_move_M7(new_routes, ru, pu, pv):
                            if is_feasible(new_routes, W, L, q, c, d):
                                new_cost = total_cost(new_routes, c, d)
                                if new_cost < best_cost - 0.01:
                                    best_routes, best_cost, improved = new_routes, new_cost, True
                                    break
                    
                    if ru != rv and x is not None and y is not None:
                        new_routes = [r[:] for r in best_routes]
                        if apply_move_M8(new_routes, ru, pu, rv, pv):
                            if is_feasible(new_routes, W, L, q, c, d):
                                new_cost = total_cost(new_routes, c, d)
                                if new_cost < best_cost - 0.01:
                                    best_routes, best_cost, improved = new_routes, new_cost, True
                                    break
                        
                        new_routes = [r[:] for r in best_routes]
                        if apply_move_M9(new_routes, ru, pu, rv, pv):
                            if is_feasible(new_routes, W, L, q, c, d):
                                new_cost = total_cost(new_routes, c, d)
                                if new_cost < best_cost - 0.01:
                                    best_routes, best_cost, improved = new_routes, new_cost, True
                                    break
                if improved:
                    break
            if improved:
                break
        if not improved:
            break
    
    return [two_opt(r, c, d) for r in best_routes]