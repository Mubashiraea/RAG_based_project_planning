import math


def estimate_loc_from_modules(modules):
    """
    Estimate total LOC based on module complexity
    """

    loc_table = {
        "simple": 300,
        "medium": 700,
        "complex": 1500
    }

    total_loc = 0

    for module in modules:

        name = module.lower()

        if "auth" in name or "login" in name:
            total_loc += loc_table["simple"]

        elif "dashboard" in name or "analytics" in name:
            total_loc += loc_table["complex"]

        elif "notification" in name or "report" in name:
            total_loc += loc_table["medium"]

        else:
            total_loc += loc_table["medium"]

    return total_loc


def calculate_kloc(total_loc):
    """
    Convert LOC to KLOC
    """

    return total_loc / 1000


def cocomo_effort(kloc, project_type="organic"):
    """
    Basic COCOMO effort estimation
    """

    cocomo_constants = {

        "organic": (2.4, 1.05),
        "semi_detached": (3.0, 1.12),
        "embedded": (3.6, 1.20)

    }

    a, b = cocomo_constants.get(project_type, (2.4, 1.05))

    effort = a * (kloc ** b)

    return effort


def traditional_resource_estimation(modules, project_duration_months=6):

    # Step 1: Estimate LOC
    total_loc = estimate_loc_from_modules(modules)

    # Step 2: Convert to KLOC
    kloc = calculate_kloc(total_loc)

    # Step 3: Calculate effort
    effort = cocomo_effort(kloc)

    # Step 4: Calculate team size
    team_size = max(1, round(effort / project_duration_months))

    return {

        "Estimated_LOC": total_loc,
        "KLOC": round(kloc, 2),
        "Effort_Person_Months": round(effort, 2),
        "Traditional_Team_Size": team_size

    }