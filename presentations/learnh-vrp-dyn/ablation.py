"""Qué aporta cada mejora: v1 (fiel al paper), solo dos sentidos, solo 2-opt y v2 (las dos).

Control: la solución estática con el mismo 2-opt al final, guiado por el coste exacto (sin aprender nada
durante la construcción). Separa lo que gana la búsqueda local de lo que gana la learnheuristic.

    python ablation.py   # → results/ablation.csv (mejor DRC de 5 semillas × 100 construcciones, como main.py)
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise, product

import numpy as np
from main import DATA_DIR, N_ITER, RESULTS_DIR, SEEDS, P
from src.cws import Savings, check
from src.dynamic import d_br_cws as d
from src.dynamic.black_box import BlackBox
from src.dynamic.white_box import WhiteBox
from src.static import br_cws
from src.utils import cvrplib
from src.utils.output import write_csv
from src.utils.plot_bks import bks_real_cost
from src.vrp_objects import Route, Solution, create_nodes_and_edges

# variante: (dos sentidos de unión, 2-opt)
VARIANTS = {"v1": (False, False), "directions": (True, False), "two_opt": (False, True), "v2": (True, True)}
FULL_SAVINGS, FULL_SEARCH = d.compute_savings, d.local_search


def one_direction_savings(solution: Solution, white_box: WhiteBox) -> Savings:
    """Algorithm 2 tal cual: solo se predice la ruta unida … i | j …"""
    nodes = d.get_exterior_nodes(solution)
    i, j = np.triu_indices(len(nodes), k=1)
    routes = d.Routes.of(nodes)
    i_route, j_route = routes.get_route(i), routes.get_route(j)
    savings = i_route.cost + j_route.cost - white_box.predict_cost(*d.merge_routes(i_route, j_route))
    keep = savings > 0
    order = np.argsort(-savings[keep], kind="stable")
    columns = (i_route.node, j_route.node, savings)
    return Savings(list(zip(*(column[keep][order].tolist() for column in columns), strict=True)))


class ExactBox(WhiteBox):
    """La ecuación (2) sin ruido: b0 = 1/2, b1 = 1."""

    def predict_cost(self, dist: np.ndarray, w: np.ndarray) -> np.ndarray:
        return 0.5 * dist + w / self.capacity


def static_with_local_search(name: str) -> float:
    """Coste real de la mejor solución estática (por distancia, como en main.py) tras el 2-opt."""
    inst = cvrplib.read_instance(DATA_DIR / f"{name}.vrp")
    solution = min((br_cws.multi_start(inst, P, N_ITER, seed) for seed in SEEDS), key=lambda s: s.cost)
    nodes, edges = create_nodes_and_edges(inst)
    box = BlackBox(inst, 0)
    total = 0.0
    for built in solution.routes:
        seq = [nodes[0], *(nodes[i] for i in built.nodes), nodes[0]]
        route = Route()
        route.edges = [d.get_edge(u, v, edges) for u, v in pairwise(seq)]
        route.demand = built.demand
        d.two_opt(route, edges, ExactBox(inst.capacity))
        assert sorted(route.nodes) == sorted(built.nodes)
        total += box.get_real_cost(route)
    return total


def best_drc(task: tuple[str, str]) -> float:
    name, variant = task
    both, two_opt = VARIANTS[variant]
    d.compute_savings = FULL_SAVINGS if both else one_direction_savings
    d.local_search = FULL_SEARCH if two_opt else lambda *_: None
    inst = cvrplib.read_instance(DATA_DIR / f"{name}.vrp")
    best = float("inf")
    for seed in SEEDS:
        solution = d.multi_start(inst, P, N_ITER, seed, BlackBox(inst, seed), WhiteBox(inst.capacity))
        check(solution, inst, distances=False)
        best = min(best, solution.cost)
    return best


def main() -> None:
    tasks = list(product(cvrplib.INSTANCES, VARIANTS))
    with ProcessPoolExecutor() as pool:
        costs = dict(zip(tasks, pool.map(best_drc, tasks), strict=True))
        static_ls = dict(zip(cvrplib.INSTANCES, pool.map(static_with_local_search, cvrplib.INSTANCES), strict=True))
    rows = [
        {"instance": name}
        | {variant: round(costs[name, variant], 2) for variant in VARIANTS}
        | {"static_two_opt": round(static_ls[name], 2)}
        | {"bks_real": round(bks_real_cost(name), 2)}
        for name in cvrplib.INSTANCES
    ]
    write_csv(rows, RESULTS_DIR / "ablation.csv")


if __name__ == "__main__":
    main()
