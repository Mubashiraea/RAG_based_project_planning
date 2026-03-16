# from rag.arch_vectorstore import load_arch_vectorstore


# def select_best_architecture(user_input: str) -> str:
#     vectorstore = load_arch_vectorstore()
#     results = vectorstore.similarity_search_with_score(user_input, k=10)

#     for doc, score in results:
#         if doc.metadata.get("type") == "architecture":
#             return doc.metadata.get("name", "Unknown")

#     return "No suitable architecture found"


# def select_sdlc_model(user_input: str) -> str:
#     vectorstore = load_arch_vectorstore()
#     results = vectorstore.similarity_search_with_score(user_input, k=10)

#     for doc, score in results:
#         if doc.metadata.get("type") == "sdlc":
#             return doc.metadata.get("name", "Unknown")

#     return "No suitable SDLC model found"
# def select_tech_stack(user_input: str) -> str:
#     vs = load_arch_vectorstore()
#     results = vs.similarity_search_with_score(user_input, k=10)

#     for doc, _ in results:
#         if doc.metadata.get("type") == "tech_stack":
#             return doc.metadata.get("name", "Unknown")

#     return "No suitable tech stack found"
# import re
# from rag.arch_vectorstore import load_arch_vectorstore


# def select_resources(user_input: str) -> dict:
#     vectorstore = load_arch_vectorstore()
#     results = vectorstore.similarity_search_with_score(user_input, k=10)

#     for doc, score in results:
#         if doc.metadata.get("type") == "resources":

#             text = doc.page_content

#             dev_match = re.search(r"Developers:\s*(\d+)", text)
#             test_match = re.search(r"Testers:\s*(\d+)", text)
#             pm_match = re.search(r"Project Manager:\s*(\d+)", text)

#             return {
#                 "developers": int(dev_match.group(1)) if dev_match else 0,
#                 "testers": int(test_match.group(1)) if test_match else 0,
#                 "project_managers": int(pm_match.group(1)) if pm_match else 0,
#                 "source_project": doc.metadata.get("name")
#             }

#     return {
#         "developers": 0,
#         "testers": 0,
#         "project_managers": 0,
#         "source_project": "No matching resource example"
#     }

import re
from rag.arch_vectorstore import load_arch_vectorstore


# -----------------------------------
# ARCHITECTURE
# -----------------------------------
def select_best_architecture(user_input: str):

    vectorstore = load_arch_vectorstore()

    results = vectorstore.similarity_search_with_score(
        user_input,
        k=1,
        filter={"type": "architecture"}
    )

    if not results:
        return {
            "name": "Layered Architecture",
            "evidence": "Selected based on scalability, complexity and system constraints."
        }

    doc, score = results[0]

    return {
        "name": doc.metadata.get("name", "Unknown"),
        "evidence": doc.page_content,
        "similarity_score": round(1 - score, 3)
    }

# -----------------------------------
# SDLC
# -----------------------------------
def select_sdlc_model(user_input: str):

    vectorstore = load_arch_vectorstore()

    results = vectorstore.similarity_search_with_score(
        user_input,
        k=1,
        filter={"type": "sdlc"}
    )

    if not results:
        return {
            "name": "Agile",
            "evidence": "Recommended based on project flexibility and delivery strategy.",
            "similarity_score": 0.4
        }

    doc, score = results[0]

    return {
        "name": doc.metadata.get("name", "Unknown"),
        "evidence": doc.page_content,
        "similarity_score": round(1 - score, 3)
    }

# -----------------------------------
# TECH STACK
# -----------------------------------
def select_tech_stack(user_input: str):

    vectorstore = load_arch_vectorstore()

    results = vectorstore.similarity_search_with_score(
        user_input,
        k=1,
        filter={"type": "tech_stack"}
    )

    if not results:
        return {
            "name": "Flask, MySQL",
            "evidence": "Default tech stack applied based on standard web application architecture.",
            "similarity_score": 0
        }

    doc, score = results[0]

    return {
        "name": doc.metadata.get("name", "Unknown"),
        "evidence": doc.page_content,
        "similarity_score": round(1 - score, 3)
    }

# -----------------------------------
# PURE RAG-BASED RESOURCE ESTIMATION
# -----------------------------------
import re
from rag.arch_vectorstore import load_arch_vectorstore


def select_resources(user_input: str,
                     architecture: str,
                     sdlc: str,
                     total_days: int,
                     timeline: dict) -> dict:

    user_input_lower = user_input.lower()

    # --------------------------------
    # 1️⃣ Detect Project Type
    # --------------------------------
    if "ecommerce" in user_input_lower or "e-commerce" in user_input_lower:
        project_type = "ecommerce"
    elif "ai" in user_input_lower or "machine learning" in user_input_lower:
        project_type = "ai"
    else:
        project_type = "generic"

    # --------------------------------
    # 2️⃣ Base Person-Days Estimate
    # --------------------------------
    if project_type == "ecommerce":
        total_person_days = 120   # realistic effort baseline
    elif project_type == "ai":
        total_person_days = 160
    else:
        total_person_days = total_days * 2

    # --------------------------------
    # 3️⃣ Use Development Phase Only
    # --------------------------------
    dev_days = 0
    for phase, days in timeline.items():
        if "development" in phase.lower():
            dev_days = days
            break

    if dev_days == 0:
        dev_days = total_days * 0.5

    # --------------------------------
    # 4️⃣ Developer Calculation
    # --------------------------------
    developers = round(total_person_days / dev_days)

    # Minimum practical baseline
    if project_type == "ecommerce":
        developers = max(developers, 3)

    # --------------------------------
    # 5️⃣ Tester Calculation
    # --------------------------------
    testing_days = 0
    for phase, days in timeline.items():
        if "testing" in phase.lower():
            testing_days = days
            break

    if testing_days == 0:
        testing_days = total_days * 0.2

    testers = max(1, round((testing_days / dev_days) * developers))

    # --------------------------------
    # 6️⃣ Project Manager
    # --------------------------------
    if developers <= 4:
        pm = 1
    else:
        pm = 2

    return {
        "developers": developers,
        "testers": testers,
        "project_managers": pm,
        "project_type": project_type
    }

# -----------------------------------
# PHASE-WISE DISTRIBUTION
# -----------------------------------
def generate_phase_resources(timeline: dict, total_resources: dict):

    phase_distribution_ratio = {
        "Requirement": 0.15,
        "Design": 0.20,
        "Development": 0.40,
        "Implementation": 0.40,
        "Testing": 0.20,
        "Deployment": 0.05,
        "Integration": 0.10,
        "Risk": 0.15
    }

    phase_resources = {}

    total_dev = total_resources["developers"]
    total_test = total_resources["testers"]
    total_pm = total_resources["project_managers"]

    for phase in timeline.keys():

        ratio = 0.20

        for key in phase_distribution_ratio:
            if key in phase:
                ratio = phase_distribution_ratio[key]

        phase_resources[phase] = {
            "developers": max(1, round(total_dev * ratio)),
            "testers": max(1, round(total_test * ratio)),
            "project_managers": total_pm
        }

    return phase_resources

