"""Pluggable crossover strategies for custom CVRP GA (Open/Closed & DIP)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np

from shared.algorithms.vrp.models import CVRPInstance


class CVRPCrossoverOperator(Protocol):
    """Strategy interface for recombining two depot-delimited CVRP chromosomes."""

    @property
    def name(self) -> str: ...

    def crossover(
        self,
        parent1: list[int],
        parent2: list[int],
        instance: CVRPInstance,
        rng: np.random.Generator,
    ) -> tuple[list[int], list[int]]: ...


def split_customers_into_routes(customers: list[int], instance: CVRPInstance) -> list[int]:
    """Encode a customer permutation into a feasible 0-delimited chromosome."""
    chrom = [0]
    load = 0.0
    for c in customers:
        d = float(instance.demands[c])
        if load + d > instance.capacity + 1e-9 and chrom[-1] != 0:
            chrom.append(0)
            load = 0.0
        chrom.append(c)
        load += d
    if chrom[-1] != 0:
        chrom.append(0)
    return chrom


def repair_and_clean_chromosome(chrom: list[int], instance: CVRPInstance) -> list[int]:
    """Remove duplicate customers, insert missing ones, and remove consecutive 0s (slide 49)."""
    seen: set[int] = set()
    cleaned: list[int] = []
    for gene in chrom:
        if gene == 0:
            if not cleaned or cleaned[-1] != 0:
                cleaned.append(0)
        elif 1 <= gene < instance.dimension and gene not in seen:
            seen.add(gene)
            cleaned.append(gene)

    missing = [c for c in range(1, instance.dimension) if c not in seen]
    # Re-split cleanly to guarantee capacity feasibility and eliminate empty routes
    customers = [g for g in cleaned if g != 0] + missing
    return split_customers_into_routes(customers, instance)


@dataclass(frozen=True)
class TwoPointRepairCrossover:
    """Classical two-point crossover followed by infeasibility repair (baseline solve-vrp-25.py)."""

    @property
    def name(self) -> str:
        return "TwoPoint+Repair"

    def crossover(
        self,
        parent1: list[int],
        parent2: list[int],
        instance: CVRPInstance,
        rng: np.random.Generator,
    ) -> tuple[list[int], list[int]]:
        min_len = min(len(parent1), len(parent2))
        if min_len < 4:
            return list(parent1), list(parent2)
        p1, p2 = sorted(rng.choice(range(1, min_len - 1), size=2, replace=False).tolist())
        c1 = parent1[:p1] + parent2[p1:p2] + parent1[p2:]
        c2 = parent2[:p1] + parent1[p1:p2] + parent2[p2:]
        return repair_and_clean_chromosome(c1, instance), repair_and_clean_chromosome(c2, instance)


@dataclass(frozen=True)
class OrderSplitCrossover:
    """Order Crossover (OX) on customer permutations followed by capacity-aware splitting."""

    @property
    def name(self) -> str:
        return "OrderCrossover(OX)"

    def _ox_perm(self, seq1: list[int], seq2: list[int], rng: np.random.Generator) -> list[int]:
        n = len(seq1)
        a, b = sorted(rng.choice(range(n), size=2, replace=False).tolist())
        child = [-1] * n
        child[a : b + 1] = seq1[a : b + 1]
        used = set(child[a : b + 1])
        fill = [x for x in seq2[b + 1 :] + seq2[: b + 1] if x not in used]
        pos = (b + 1) % n
        for val in fill:
            child[pos] = val
            pos = (pos + 1) % n
        return child

    def crossover(
        self,
        parent1: list[int],
        parent2: list[int],
        instance: CVRPInstance,
        rng: np.random.Generator,
    ) -> tuple[list[int], list[int]]:
        s1 = [g for g in parent1 if g != 0]
        s2 = [g for g in parent2 if g != 0]
        c1 = split_customers_into_routes(self._ox_perm(s1, s2, rng), instance)
        c2 = split_customers_into_routes(self._ox_perm(s2, s1, rng), instance)
        return c1, c2


@dataclass(frozen=True)
class RouteExchangeCrossover:
    """Best-Cost Route Crossover (BCRC): inherits whole routes and greedily reinserts missing nodes."""

    @property
    def name(self) -> str:
        return "RouteExchange(BCRC)"

    @staticmethod
    def _extract_routes(chrom: list[int]) -> list[list[int]]:
        routes: list[list[int]] = []
        curr: list[int] = []
        for g in chrom:
            if g == 0:
                if curr:
                    routes.append(curr)
                    curr = []
            else:
                curr.append(g)
        if curr:
            routes.append(curr)
        return routes

    def _bcrc_child(
        self,
        donor: list[int],
        receiver: list[int],
        instance: CVRPInstance,
        rng: np.random.Generator,
    ) -> list[int]:
        donor_routes = self._extract_routes(donor)
        rec_routes = self._extract_routes(receiver)
        chosen_route = donor_routes[int(rng.integers(0, len(donor_routes)))]
        chosen_set = set(chosen_route)

        # Keep remaining customers from receiver routes
        kept_routes: list[list[int]] = []
        for r in rec_routes:
            filtered = [c for c in r if c not in chosen_set]
            if filtered:
                kept_routes.append(filtered)

        # Insert chosen customers into best feasible position (greedy insertion)
        dm = instance.dist_matrix
        to_insert = list(chosen_route)
        rng.shuffle(to_insert)

        for cust in to_insert:
            c_dem = float(instance.demands[cust])
            best_delta = float("inf")
            best_spot: tuple[int, int] | None = None
            for r_idx, r in enumerate(kept_routes):
                if sum(instance.demands[x] for x in r) + c_dem > instance.capacity + 1e-9:
                    continue
                for pos in range(len(r) + 1):
                    prev_n = 0 if pos == 0 else r[pos - 1]
                    next_n = 0 if pos == len(r) else r[pos]
                    delta = float(dm[prev_n, cust] + dm[cust, next_n] - dm[prev_n, next_n])
                    if delta < best_delta:
                        best_delta = delta
                        best_spot = (r_idx, pos)
            if best_spot is not None:
                r_idx, pos = best_spot
                kept_routes[r_idx].insert(pos, cust)
            else:
                kept_routes.append([cust])

        chrom = [0]
        for r in kept_routes:
            chrom.extend(r)
            chrom.append(0)
        return chrom

    def crossover(
        self,
        parent1: list[int],
        parent2: list[int],
        instance: CVRPInstance,
        rng: np.random.Generator,
    ) -> tuple[list[int], list[int]]:
        c1 = self._bcrc_child(parent1, parent2, instance, rng)
        c2 = self._bcrc_child(parent2, parent1, instance, rng)
        return c1, c2
