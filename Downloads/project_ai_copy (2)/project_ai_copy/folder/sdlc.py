def select_sdlc(project_type, project_size, requirement_stability):

    if project_type == "AI":
        return "Agile"

    if project_size == "Large" and requirement_stability == "Stable":
        return "Waterfall"

    if requirement_stability == "Changing":
        return "Agile"

    if project_type == "Safety Critical":
        return "V-Model"

    return "Agile"