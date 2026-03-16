def estimate_ucp(module_names, non_functional):

    # -----------------------------
    # Convert modules → use cases
    # -----------------------------

    total_modules = len(module_names)

    simple_uc = int(total_modules * 0.4)
    average_uc = int(total_modules * 0.4)
    complex_uc = int(total_modules * 0.2)

    # -----------------------------
    # Actors (assumption)
    # -----------------------------

    simple_actors = 1
    average_actors = 2
    complex_actors = 2

    # -----------------------------
    # Use Case Weight
    # -----------------------------

    UUCW = (
        simple_uc * 5 +
        average_uc * 10 +
        complex_uc * 15
    )

    # -----------------------------
    # Actor Weight
    # -----------------------------

    UAW = (
        simple_actors * 1 +
        average_actors * 2 +
        complex_actors * 3
    )

    # -----------------------------
    # Technical Complexity
    # -----------------------------

    technical_score = len(non_functional) * 5

    TCF = 0.6 + (0.01 * technical_score)

    # -----------------------------
    # Environmental Factor
    # -----------------------------

    environmental_score = 20

    ECF = 1.4 + (-0.03 * environmental_score)

    # -----------------------------
    # Use Case Points
    # -----------------------------

    UCP = (UUCW + UAW) * TCF * ECF

    # -----------------------------
    # Effort estimation
    # -----------------------------

    effort_hours = UCP * 20

    # -----------------------------
    # Team size estimation
    # -----------------------------

    team_size = max(1, round(effort_hours / 160))

    # -----------------------------
    # Timeline estimation
    # -----------------------------

    months =round((effort_hours ** 0.33) * 2.5, 1)

    return {
        "UCP": round(UCP, 2),
        "effort_hours": round(effort_hours),
        "team_size": team_size,
        "estimated_months": months
    }