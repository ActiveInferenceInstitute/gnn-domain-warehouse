"""Two-robot narrow-aisle passing-bay planner and collision checker for Study 19."""

from __future__ import annotations

import random
from collections import Counter, deque

MAIN_CELLS = tuple(range(7))
BAY = 7
CELLS = 8
ROBOTS = ("R1", "R2")
POLICIES = ("reactive_no_intent", "intent_sharing", "central_reservation")
HORIZON = 120
SEEDS = 48
SEED_BASE = 19100
STALL_LIMIT = 20


def neighbors(cell: int) -> tuple[int, ...]:
    if cell == BAY:
        return (3,)
    options = []
    if cell > 0:
        options.append(cell - 1)
    if cell < 6:
        options.append(cell + 1)
    if cell == 3:
        options.append(BAY)
    return tuple(options)


def all_distances() -> dict[int, dict[int, int]]:
    table = {}
    for start in range(CELLS):
        dist = {start: 0}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            for nxt in neighbors(cell):
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
        table[start] = dist
    return table


DIST = all_distances()


def is_safe_transition(old: tuple[int, int], new: tuple[int, int]) -> bool:
    if old == new:
        return True
    if len(set(new)) != 2:
        return False
    # No simultaneous edge swap.
    if new[0] == old[1] and new[1] == old[0]:
        return False
    for index in range(2):
        if new[index] != old[index] and new[index] not in neighbors(old[index]):
            return False
    return True


def reactive_moves(old: tuple[int, int], goals: dict[str, int], *, counts: Counter | None = None) -> tuple[tuple[int, int], bool]:
    proposed = []
    for index, robot in enumerate(ROBOTS):
        if counts is not None:
            counts["robot_plans"] += 1
        pos = old[index]
        goal = goals[robot]
        if pos == goal:
            proposed.append(pos)
            continue
        direction = 1 if goal > pos else -1
        nxt = pos + direction
        if nxt in (0, 1, 2, 3, 4, 5, 6) and nxt not in old:
            proposed.append(nxt)
        else:
            proposed.append(pos)
    candidate = (proposed[0], proposed[1])
    if counts is not None:
        counts["candidates"] += 1
    if is_safe_transition(old, candidate):
        return candidate, False
    return old, True


def planned_moves(old: tuple[int, int], goals: dict[str, int], mode: str, *, counts: Counter | None = None) -> tuple[tuple[int, int], bool]:
    if mode == "reactive_no_intent":
        return reactive_moves(old, goals, counts=counts)
    # Full information joint one-step planner with passing-bay yielding.
    temp_goal = {robot: goals[robot] for robot in ROBOTS}
    if BAY not in old:
        p1, p2 = old
        d1 = 1 if goals["R1"] > p1 else -1
        d2 = 1 if goals["R2"] > p2 else -1
        head_on = (p1 < p2 and d1 > 0 and d2 < 0) or (p2 < p1 and d2 > 0 and d1 < 0)
        if head_on and BAY not in old:
            if abs(p1 - 3) <= abs(p2 - 3):
                yielder = "R1"
            else:
                yielder = "R2"
            temp_goal[yielder] = BAY
    else:
        bay_robot = "R1" if old[0] == BAY else "R2"
        temp_goal[bay_robot] = 3
    options = []
    for index, robot in enumerate(ROBOTS):
        if counts is not None:
            counts["robot_plans"] += 1
        choices = [old[index]] + list(neighbors(old[index]))
        options.append(sorted(set(choices)))
    best_score = None
    best_new = old
    blocked = False
    for a in options[0]:
        for b in options[1]:
            candidate = (a, b)
            if counts is not None:
                counts["candidates"] += 1
            if not is_safe_transition(old, candidate):
                continue
            # Primary: progress toward temporary goals; secondary: true goals.
            score = 0.0
            for index, robot in enumerate(ROBOTS):
                pos_new = candidate[index]
                score -= 10.0 * DIST[pos_new].get(temp_goal[robot], 99)
                score -= 0.25 * DIST[pos_new].get(goals[robot], 99)
                if pos_new == BAY and temp_goal[robot] != BAY:
                    score -= 1.0
            # Deterministic tie-break: lexicographically larger cell tuple.
            key = (score, candidate)
            if best_score is None or key > best_score:
                best_score = key
                best_new = candidate
    if best_new == old and any(old[i] != goals[ROBOTS[i]] for i in range(2)):
        blocked = True
    return best_new, blocked


def simulate_episode(start_left: int, start_right: int, policy: str, horizon: int = HORIZON) -> dict:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy}")
    # Start left robot targets right end and vice versa; after delivery goals flip.
    left_robot, right_robot = ("R1", "R2") if start_left < start_right else ("R2", "R1")
    positions = {left_robot: start_left, right_robot: start_right}
    goals = {left_robot: 6, right_robot: 0}
    old = (positions["R1"], positions["R2"])
    deliveries = {robot: 0 for robot in ROBOTS}
    cycles = {robot: [] for robot in ROBOTS}
    last_delivery = {robot: 0 for robot in ROBOTS}
    stall = 0
    max_stall = 0
    collision_violations = 0
    blocked_moves = 0
    counts = Counter()
    for tick in range(1, horizon + 1):
        # Deliveries at tick start if a robot is at its goal.
        for robot in ROBOTS:
            index = ROBOTS.index(robot)
            if old[index] == goals[robot]:
                deliveries[robot] += 1
                cycles[robot].append(tick - last_delivery[robot])
                last_delivery[robot] = tick
                goals[robot] = 6 if goals[robot] == 0 else 0
        new, blocked = planned_moves(old, goals, policy, counts=counts)
        if blocked:
            blocked_moves += 1
        if not is_safe_transition(old, new):
            collision_violations += 1
            new = old
        if new == old:
            stall += 1
            max_stall = max(max_stall, stall)
        else:
            stall = 0
        old = new
    total_deliveries = sum(deliveries.values())
    all_cycles = cycles["R1"] + cycles["R2"]
    all_cycles.sort()
    tail_delay = (
        all_cycles[min(len(all_cycles) - 1, int(0.95 * len(all_cycles)))]
        if all_cycles
        else horizon
    )
    deadlock = int(total_deliveries == 0 or max_stall >= STALL_LIMIT)
    starvation = int(any(deliveries[robot] == 0 for robot in ROBOTS) and total_deliveries > 0)
    intent_messages = 0 if policy == "reactive_no_intent" else 2
    return {
        "policy": policy,
        "start_left": start_left,
        "start_right": start_right,
        "horizon": horizon,
        "deliveries_total": total_deliveries,
        "deliveries_R1": deliveries["R1"],
        "deliveries_R2": deliveries["R2"],
        "throughput_per_100_ticks": round(100.0 * total_deliveries / horizon, 9),
        "mean_cycle_time": round(sum(all_cycles) / len(all_cycles), 9) if all_cycles else float(horizon),
        "tail_delay": tail_delay,
        "deadlock": deadlock,
        "starvation": starvation,
        "max_stall_ticks": max_stall,
        "collision_violations": collision_violations,
        "blocked_moves": blocked_moves,
        "intent_messages_per_tick": intent_messages,
        # Historical field counts robot plans, distinct from joint candidates.
        "planner_evaluations_per_tick": (
            counts["robot_plans"] // horizon if counts["robot_plans"] % horizon == 0
            else counts["robot_plans"] / horizon
        ),
    }
