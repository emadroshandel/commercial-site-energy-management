"""Integer particle swarm optimisation (paper, Section II-F)."""

import numpy as np


def optimise(cost, upper, swarm, seed=1, verbose=False):
    """Minimise `cost` over whole numbers from 0 to `upper` in each dimension.

    cost  : function that takes an integer array (P, N) and returns P costs
    upper : N upper limits
    swarm : a config.Swarm object

    Returns (best position, best cost, best cost after each generation).

    The inertia weight falls linearly from `inertia` to `inertia * damping`:
    the swarm explores at first and settles later. The paper lists a damping
    factor without giving its formula; this is the interpretation used here.
    """
    rng = np.random.default_rng(seed)
    upper = np.asarray(upper, dtype=float)
    shape = (swarm.particles, len(upper))

    known = {}  # designs repeat often, so each one is simulated only once

    def cached_cost(designs):
        keys = [tuple(row) for row in designs]
        new = [key for key in dict.fromkeys(keys) if key not in known]
        if new:
            known.update(zip(new, cost(np.array(new))))
        return np.array([known[key] for key in keys])

    position = rng.uniform(0, upper, shape)
    velocity = rng.uniform(-0.1, 0.1, shape) * upper
    designs = np.rint(position).astype(int)
    costs = cached_cost(designs)

    personal, personal_cost = designs.copy(), costs.copy()
    best = personal[personal_cost.argmin()].copy()
    history = [personal_cost.min()]

    for generation in range(swarm.generations):
        progress = generation / max(swarm.generations - 1, 1)
        inertia = swarm.inertia * (1 - (1 - swarm.damping) * progress)

        velocity = (inertia * velocity
                    + swarm.cognitive * rng.random(shape) * (personal - position)
                    + swarm.social * rng.random(shape) * (best - position))
        position = position + velocity
        # Particles that leave the search space are stopped at its edge.
        outside = (position < 0) | (position > upper)
        velocity[outside] = 0.0
        position = np.clip(position, 0, upper)

        designs = np.rint(position).astype(int)
        costs = cached_cost(designs)
        improved = costs < personal_cost
        personal[improved] = designs[improved]
        personal_cost[improved] = costs[improved]
        best = personal[personal_cost.argmin()].copy()
        history.append(personal_cost.min())
        if verbose:
            print(f"generation {generation + 1:3d}: best cost {history[-1]:.5f}")

    return best, history[-1], np.array(history)
