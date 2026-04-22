import random

r = random.Random(777)

CUSTOM_MAPS = {
    "Map_P1": {
        "depot": (45, 45),
        "nodes": [
            (12,85,15), (92,34,10), (5,12,20), (78,95,12), (33,67,18),
            (61,10,25), (44,82,14), (19,23,11), (88,56,16), (27,41,9),
            (55,92,13), (8,74,17), (95,15,22), (40,33,10), (72,48,15),
            (15,55,12), (83,8,20), (22,98,11), (66,21,13), (38,77,9),
            (50,5,16), (10,38,22), (90,80,17), (31,12,10), (58,58,15),
            (4,95,18), (85,42,25), (47,25,11), (25,88,13), (69,69,9)
        ]
    },
    "Map_P2": {
        "depot": (10, 10),
        "nodes": [(r.randint(0,100), r.randint(0,100), r.randint(5,30)) for _ in range(45)]
    },
    "Map_P3": {
        "depot": (50, 50),
        "nodes": [(r.randint(0,100), r.randint(0,100), r.randint(5,30)) for _ in range(55)]
    },
    "Map_P4": {
        "depot": (80, 20),
        "nodes": [(r.randint(0,100), r.randint(0,100), r.randint(5,30)) for _ in range(65)]
    },
    "Map_P5": {
        "depot": (30, 70),
        "nodes": [(r.randint(0,100), r.randint(0,100), r.randint(5,30)) for _ in range(75)]
    }
}

EXPERIMENT_SET = {
    "P1": {"n": 30, "W": 100, "L": 500, "map": "Map_P1"},
    "P2": {"n": 45, "W": 120, "L": 800, "map": "Map_P2"},
    "P3": {"n": 55, "W": 150, "L": float('inf'), "map": "Map_P3"},
    "P4": {"n": 65, "W": 180, "L": 1200, "map": "Map_P4"},
    "P5": {"n": 75, "W": 200, "L": float('inf'), "map": "Map_P5"},
}