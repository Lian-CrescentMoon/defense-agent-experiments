"""100 에피소드 단위 집계 CSV에서 조건별 보상 차이와 구간 민감도를 계산한다."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "episode-rewards.csv"


def load_rows(path: Path = DATA_PATH) -> dict[tuple[int, int], dict[str, float]]:
    bins: dict[tuple[int, int], dict[str, float]] = defaultdict(dict)
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            seed = int(row["seed"])
            first_ep = int(row["first_episode"])
            last_ep = int(row["last_episode"])
            cond = row["memory_and_messages"]
            bins[(first_ep, last_ep)][f"{cond}_seed{seed}"] = float(row["mean_reward"])
    return dict(sorted(bins.items()))


def summarize() -> None:
    bins = load_rows()
    seeds = (1, 2, 3)

    print("구간(0-based) | Seed1(OFF/ON/차이)       | Seed2(OFF/ON/차이)       | Seed3(OFF/ON/차이)       | 3시드 평균 차이")
    print("-" * 105)
    for (first_ep, last_ep), vals in bins.items():
        parts = []
        diffs = []
        for s in seeds:
            off_v = vals[f"off_seed{s}"]
            on_v = vals[f"on_seed{s}"]
            diff = on_v - off_v
            diffs.append(diff)
            parts.append(f"{off_v:7.2f}/{on_v:7.2f}({diff:+7.2f})")
        print(f"{first_ep:>3}~{last_ep:<3}      | " + " | ".join(parts) + f" | {mean(diffs):+7.2f}")

    print("\n최초 역전 구간 (ON > OFF):")
    for s in seeds:
        first_pos = next(
            (f"{a}~{b}" for (a, b), v in bins.items() if v[f"on_seed{s}"] > v[f"off_seed{s}"]),
            "없음",
        )
        print(f"  Seed {s}: {first_pos}")

    print("\n평가 구간 폭에 따른 평균 보상 차이 (ON - OFF):")
    windows = [
        ("마지막 100회 (900~999)", 900),
        ("마지막 300회 (700~999)", 700),
        ("수렴 이후 400회 (600~999)", 600),
    ]
    for label, start_ep in windows:
        per_seed = []
        for s in seeds:
            vals = [
                v[f"on_seed{s}"] - v[f"off_seed{s}"]
                for (a, _), v in bins.items()
                if a >= start_ep
            ]
            per_seed.append(mean(vals))
        print(
            f"  {label:<26}: "
            f"Seed 1 {per_seed[0]:+7.2f}, Seed 2 {per_seed[1]:+7.2f}, "
            f"Seed 3 {per_seed[2]:+7.2f} | 3시드 평균 {mean(per_seed):+7.2f}"
        )


if __name__ == "__main__":
    summarize()
