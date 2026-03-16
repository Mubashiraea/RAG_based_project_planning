from user_model import User
import math


# -----------------------------
# NORMALIZATION FUNCTION
# -----------------------------
def normalize(value, max_value):
    if max_value == 0:
        return 0
    return value / max_value


# -----------------------------
# SOFT SKILL SIMILARITY
# -----------------------------
def skill_similarity(worker_skills, required_skills):

    if not worker_skills:
        return 0

    worker_set = set([s.strip().lower() for s in worker_skills.split(",")])
    required_set = set([s.strip().lower() for s in required_skills])

    if not required_set:
        return 0

    overlap = worker_set.intersection(required_set)
    return len(overlap) / len(required_set)


# -----------------------------
# INTELLIGENT FAIR ASSIGNMENT
# -----------------------------
def assign_worker(required_skills, complexity):

    developers = User.query.filter_by(role="Developer").all()

    if not developers:
        print("❌ No developers available")
        return None

    # -----------------------------
    # Get max values for normalization
    # -----------------------------
    max_exp = max([dev.experience_years or 0 for dev in developers]) or 1
    max_perf = max([dev.efficiency_score or 0 for dev in developers]) or 1
    max_workload = max([dev.current_workload or 0 for dev in developers]) or 1

    # -----------------------------
    # Adaptive Weights (Bias Reduced)
    # -----------------------------
    if complexity == "High":
        w_skill, w_exp, w_perf, w_work = 0.45, 0.35, 0.15, 0.05
        exploration_bonus_value = 0

    elif complexity == "Medium":
        w_skill, w_exp, w_perf, w_work = 0.4, 0.3, 0.2, 0.1
        exploration_bonus_value = 5

    else:  # Low complexity
        w_skill, w_exp, w_perf, w_work = 0.35, 0.2, 0.2, 0.1
        exploration_bonus_value = 10

    best_worker = None
    best_score = -math.inf
    best_similarity = 0

    # -----------------------------
    # Evaluate Each Developer
    # -----------------------------
    for dev in developers:

        skill_score = skill_similarity(dev.skills or "", required_skills)
        exp_score = normalize(dev.experience_years or 0, max_exp)
        perf_score = normalize(dev.efficiency_score or 0, max_perf)
        workload_penalty = normalize(dev.current_workload or 0, max_workload)

        # Exploration bonus for freshers
        exploration_bonus = (
            exploration_bonus_value if (dev.total_projects or 0) < 2 else 0
        )

        final_score = (
            w_skill * skill_score
            + w_exp * exp_score
            + w_perf * perf_score
            - w_work * workload_penalty
            + exploration_bonus
        )

        # Track best similarity for fallback logic
        if skill_score > best_similarity:
            best_similarity = skill_score

        if final_score > best_score:
            best_score = final_score
            best_worker = dev

    # -----------------------------
    # Fallback Strategy
    # -----------------------------

    # Level 1: Strong match
    if best_similarity >= 0.6:
        return best_worker

    # Level 2: Partial match
    elif best_similarity > 0:
        print("⚠ Partial skill match — assigning closest capable worker")
        return best_worker

    # Level 3: No match → lowest workload
    else:
        print("⚠ No skill match — assigning lowest workload developer")

        lowest_load_dev = min(
            developers,
            key=lambda d: d.current_workload or 0
        )

        return lowest_load_dev
