"""Reproduce the trafford-store-coverage analysis from the archived inputs."""

import json
from pathlib import Path
import pandas as pd
import numpy as np
from itertools import combinations
from optim import maximum_coverage

ROOT = Path(__file__).resolve().parent
SRC = ROOT
OUT = ROOT / "results"


def write(df, filename):
    df.to_csv(OUT / filename, index=False, float_format="%.9f")


def stores():
    n = pd.read_csv(SRC / "demand_oa.csv").set_index("OA21CD").population
    d = pd.read_csv(SRC / "distances.csv").pivot(
        index="oa", columns="store", values="network_m"
    )
    area = d.reindex(n.index).le(2000)
    assert area.shape == (738, 10) and d.notna().all().all()
    older = pd.read_csv(SRC / "demand_oa.csv").set_index("OA21CD").loc[n.index, "age65"]
    for k in range(1, 5):
        chosen, total, _ = maximum_coverage(
            area.to_numpy(), k, n.to_numpy(), older.to_numpy()
        )
        print(k, area.columns[list(chosen)].tolist(), total)

    def mask(group):
        return area[list(group)].any(axis=1)

    def count(group):
        return int(n[mask(group)].sum())

    def best(k, fixed=()):
        pool = [c for c in combinations(area.columns, k) if set(fixed).issubset(c)]
        maximum = max(map(count, pool))
        winners = [s for s in pool if count(s) == maximum]
        return winners[0], len(winners)

    old, tie3 = best(3)
    forced, _ = best(4, old)
    new, tie4 = best(4)
    assert (count(old), count(forced), count(new)) == (72153, 89605, 90490)
    reached = mask(new) & ~mask(forced)
    left = ~mask(new) & mask(forced)
    assert n[reached].sum() - n[left].sum() == count(new) - count(forced)
    current = mask(old)
    candidates = []
    for group in combinations(area.columns, 4):
        covered = mask(group)
        candidates.append(
            {
                "sites": " / ".join(group),
                "lost_from_original_three": int(n[current & ~covered].sum()),
                "added_to_original_three": int(n[~current & covered].sum()),
                "total": int(n[covered].sum()),
            }
        )
    table = pd.DataFrame(candidates).sort_values(
        ["lost_from_original_three", "total", "sites"], ascending=[True, False, True]
    )
    best_at_loss = table.drop_duplicates("lost_from_original_three")
    frontier = best_at_loss[
        best_at_loss.total.gt(best_at_loss.total.cummax().shift(fill_value=-1))
    ]
    write(table, "all_plans.csv")
    write(frontier, "Coop_retention_frontier.csv")
    assert (
        frontier.iloc[-1].total == count(new)
        and frontier.iloc[0].lost_from_original_three == 0
    )
    write(
        pd.DataFrame(
            {
                "oa": area.index,
                "population": n,
                "best_three": mask(old),
                "extend_three": mask(forced),
                "best_four": mask(new),
            }
        ),
        "Coop_area_switch.csv",
    )
    assert frontier.iloc[0].total == count(forced)
    return {
        "best_three": old,
        "three_ties": tie3,
        "extend_three": forced,
        "best_four": new,
        "four_ties": tie4,
        "gained": int(n[reached].sum()),
        "lost": int(n[left].sum()),
        "gained_oa": int(reached.sum()),
        "lost_oa": int(left.sum()),
        "net": count(new) - count(forced),
    }


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    result = stores()
    (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
