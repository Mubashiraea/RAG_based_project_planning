def generate_timeline(total_days, architecture, tech_stack, sdlc):

    # BASE WEIGHTS
    if sdlc == "agile":
        weights = {"Requirement":8,"Design":12,"Development":45,"Testing":25,"Deployment":10}

    elif sdlc == "waterfall":
        weights = {"Requirement":15,"Design":20,"Development":40,"Testing":15,"Deployment":10}

    elif sdlc == "spiral":
        weights = {"Requirement":12,"Design":20,"Development":35,"Testing":23,"Deployment":10}

    else:  # incremental
        weights = {"Requirement":10,"Design":15,"Development":45,"Testing":20,"Deployment":10}


    # ARCHITECTURE ADJUSTMENT
    if architecture == "microservices":
        weights["Design"] += 5
        weights["Testing"] += 5
        weights["Development"] -= 10

    elif architecture == "event_driven":
        weights["Testing"] += 7
        weights["Development"] -= 5
        weights["Deployment"] -= 2

    elif architecture == "space_based":
        weights["Deployment"] += 5
        weights["Design"] += 3
        weights["Development"] -= 8

    elif architecture == "microkernel":
        weights["Design"] += 7
        weights["Development"] -= 5
        weights["Testing"] -= 2


    # TECH STACK ADJUSTMENT
    if tech_stack == "ai_ml":
        weights["Development"] += 8
        weights["Testing"] += 5
        weights["Deployment"] -= 13

    elif tech_stack == "springboot":
        weights["Design"] += 4
        weights["Development"] -= 2
        weights["Testing"] -= 2

    elif tech_stack == "django":
        weights["Development"] -= 3
        weights["Testing"] += 3

    elif tech_stack == "mern":
        weights["Development"] += 3
        weights["Testing"] += 2
        weights["Deployment"] -= 5


    # CALCULATE DAYS
    timeline = {}

    for phase in weights:
        timeline[phase] = round(total_days * weights[phase] / 100)

    return timeline