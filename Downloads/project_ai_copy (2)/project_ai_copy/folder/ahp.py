def ahp_select_tech_stack(performance, scalability, cost, developer_skill):

    tech_options = {
        "MERN": {
            "performance": 4,
            "scalability": 4,
            "cost": 5,
            "developer_skill": 4
        },
        "Django": {
            "performance": 4,
            "scalability": 3,
            "cost": 4,
            "developer_skill": 4
        },
        "Spring Boot": {
            "performance": 5,
            "scalability": 5,
            "cost": 3,
            "developer_skill": 3
        }
    }

    weights = {
        "performance": performance,
        "scalability": scalability,
        "cost": cost,
        "developer_skill": developer_skill
    }

    scores = {}

    for tech, values in tech_options.items():

        score = (
            values["performance"] * weights["performance"] +
            values["scalability"] * weights["scalability"] +
            values["cost"] * weights["cost"] +
            values["developer_skill"] * weights["developer_skill"]
        )

        scores[tech] = score

    best_stack = max(scores, key=scores.get)

    return {
        "scores": scores,
        "recommended_stack": best_stack
    }