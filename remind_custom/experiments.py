
import csv
import time
from pathlib import Path

from env import SpacedRepetitionEnv, N_ACTIONS, N_STATES
from qlearning import QLearningAgent, train
from schedulers import evaluate, from_agent, Leitner, leitner_plus, fixed


EPISODES = [40000, 100000, 250000, 500000]
SEEDS = [1, 2, 3]

RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

env_factory = lambda seed: SpacedRepetitionEnv(seed=seed)

results = []


def record(name, episodes, seed, metrics, seconds=0):
    row = {
        "scheduler": name,
        "episodes": episodes,
        "seed": seed,
        "reviews": metrics["reviews"],
        "retention": metrics["retention"],
        "exam_pass": metrics["exam_pass"],
        "training_seconds": round(seconds, 2),
    }

    results.append(row)

    print(
        f"{name:20s} | "
        f"Reviews: {row['reviews']:.3f} | "
        f"Retention: {row['retention']:.2%} | "
        f"Exam: {row['exam_pass']:.2%}"
    )


# 1. Evaluate baseline schedulers

baselines = {
    "Fixed 2-day": fixed(2),
    "Fixed 4-day": fixed(4),
    "Leitner": Leitner,
    "Advanced Leitner": leitner_plus,
}

print("\nBASELINE SCHEDULERS\n")

for name, scheduler in baselines.items():
    metrics = evaluate(scheduler, env_factory)
    record(name, 0, None, metrics)


# 2. Evaluate the existing pretrained agent

print("\nEXISTING PRETRAINED AGENT\n")

existing_agent = QLearningAgent.load("q_table.json")

metrics = evaluate(
    from_agent(existing_agent),
    env_factory
)

record("Existing RL", 40000, None, metrics)


# 3. Train independent agents

for episodes in EPISODES:
    for seed in SEEDS:

        print(f"\nTraining: {episodes:,} episodes | Seed: {seed}")

        env = SpacedRepetitionEnv(seed=seed)

        agent = QLearningAgent(
            N_STATES,
            N_ACTIONS,
            seed=seed
        )

        start = time.perf_counter()

        train(
            env,
            agent,
            episodes=episodes,
            log_every=max(5000, episodes // 5)
        )

        elapsed = time.perf_counter() - start

        # Save each policy separately.
        path = RESULTS_DIR / f"q_{episodes}_seed{seed}.json"
        agent.save(str(path))

        # Evaluate the trained policy.
        metrics = evaluate(
            from_agent(agent),
            env_factory
        )

        record(
            f"RL-{episodes}",
            episodes,
            seed,
            metrics,
            elapsed
        )

        # Save intermediate results after every run.
        with open(RESULTS_DIR / "benchmark.csv", "w", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=results[0].keys()
            )
            writer.writeheader()
            writer.writerows(results)


# 4. Aggregate results across training seeds

print("\n" + "=" * 65)
print("AVERAGE PERFORMANCE ACROSS TRAINING SEEDS")
print("=" * 65)

for episodes in EPISODES:

    rows = [
        r for r in results
        if r["scheduler"] == f"RL-{episodes}"
    ]

    n = len(rows)

    reviews = sum(r["reviews"] for r in rows) / n
    retention = sum(r["retention"] for r in rows) / n
    exam = sum(r["exam_pass"] for r in rows) / n

    print(
        f"{episodes:>8,} episodes | "
        f"Reviews: {reviews:.3f} | "
        f"Retention: {retention:.2%} | "
        f"Exam: {exam:.2%}"
    )

print("\nResults saved to results/benchmark.csv")
