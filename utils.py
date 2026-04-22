import math

def distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def route_cost(route, c, d):
    if not route:
        return 0
    cost = c[0][route[0]] + d[route[0]]
    for i in range(len(route) - 1):
        cost += c[route[i]][route[i+1]] + d[route[i+1]]
    cost += c[route[-1]][0]
    return cost

def total_cost(routes, c, d):
    return sum(route_cost(r, c, d) for r in routes)

def is_feasible(routes, W, L, q, c, d):
    for r in routes:
        if not r:
            continue
        if sum(q[cust] for cust in r) > W + 0.001:
            return False
        if route_cost(r, c, d) > L + 0.001:
            return False
    return True