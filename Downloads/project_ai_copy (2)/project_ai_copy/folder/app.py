from flask import Flask, request, render_template, redirect, url_for, session
from user_model import db, User, Task, Notification, Performance
from user_model import db, User, Task, Notification, Performance, ProjectModule
import random

# RAG imports
from rag.timeline_generator import generate_timeline
from rag.architecture_selector import (
    select_best_architecture,
    select_sdlc_model,
    select_tech_stack,
    select_resources,
    generate_phase_resources
)

app = Flask(__name__)
app.secret_key = "supersecretkey"
from atam import evaluate_architecture
from ahp import ahp_select_tech_stack
from sdlc import select_sdlc


@app.route("/traditional_estimation", methods=["POST"])
def traditional_estimation():

    performance = int(request.form["performance"])
    security = int(request.form["security"])
    scalability = int(request.form["scalability"])
    maintainability = int(request.form["maintainability"])
    reliability = int(request.form["reliability"])

    cost = int(request.form["cost"])
    dev_skill = int(request.form["dev_skill"])

    project_type = request.form["project_type"]
    project_size = request.form["project_size"]
    requirement_stability = request.form["requirement_stability"]

    atam_result = evaluate_architecture(
        performance,
        security,
        scalability,
        maintainability,
        reliability
    )

    ahp_result =  ahp_select_tech_stack(
        performance,
        scalability,
        cost,
        dev_skill
    )

    sdlc_result = select_sdlc(
        project_type,
        project_size,
        requirement_stability
    )

    rag_arch = session.get("architecture")
    rag_stack = session.get("tech_stack")
    rag_sdlc = session.get("sdlc")

    return render_template(
        "comparison.html",
        atam=atam_result,
        ahp=ahp_result,
        sdlc=sdlc_result,
        rag_arch=rag_arch,
        rag_stack=rag_stack,
        rag_sdlc=rag_sdlc
    )
# -------------------------
# DATABASE CONFIG
# -------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def determine_complexity(total_days):
    if total_days >= 90:
        return "High"
    elif total_days >= 60:
        return "Medium"
    else:
        return "Low"
def estimate_total_days(architecture, tech_stack, sdlc):

    base_days = 90

    arch_scores = {
        "layered":1.0,
        "microkernel":1.1,
        "event_driven":1.2,
        "space_based":1.25,
        "microservices":1.3
    }

    tech_scores = {
        "lamp":1.0,
        "django":1.05,
        "mern":1.1,
        "springboot":1.15,
        "ai_ml":1.3
    }

    sdlc_scores = {
        "waterfall":1.0,
        "incremental":1.05,
        "agile":1.1,
        "spiral":1.2
    }

    arch = arch_scores.get(architecture.lower(),1)
    tech = tech_scores.get(tech_stack.lower(),1)
    model = sdlc_scores.get(sdlc.lower(),1)

    total_days = int(base_days * arch * tech * model)

    return total_days

def skill_similarity(worker_skills, required_skills):
    if not worker_skills or not required_skills:
        return 0

    worker_set = set(s.strip().lower() for s in worker_skills.split(","))
    required_set = set(s.strip().lower() for s in required_skills)

    if not required_set:
        return 0

    return len(worker_set.intersection(required_set)) / len(required_set)


# =====================================================
# STACK → SKILL MAP
# =====================================================

STACK_SKILL_MAP = {
    "ai": ["python", "tensorflow", "pytorch", "sklearn",
           "keras", "numpy", "pandas", "deep learning"],
    "ml": ["python", "tensorflow", "pytorch", "sklearn",
           "keras", "numpy", "pandas", "deep learning"],
    "springboot": ["java", "spring", "hibernate",
                   "rest api", "microservices", "mysql"],
    "lamp": ["linux", "apache", "mysql", "php", "laravel"],
    "mern": ["mongodb", "express", "react", "node", "redux"],
    "django": ["python", "django", "postgresql", "redis"]
}


# =====================================================
# WORKER RANKING
# =====================================================

def rank_workers(users, required_skills, complexity):

    if not users:
        return []

    max_exp = max([u.experience_years or 0 for u in users]) or 1
    max_workload = max([u.current_workload or 0 for u in users]) or 1

    ranked = []

    for user in users:
        skill_score = skill_similarity(user.skills or "", required_skills)

        if skill_score == 0:
            continue

        exp_score = (user.experience_years or 0) / max_exp
        workload_penalty = (user.current_workload or 0) / max_workload

        if complexity == "High":
            final_score = 0.5 * skill_score + 0.4 * exp_score - 0.1 * workload_penalty
        elif complexity == "Medium":
            final_score = 0.5 * skill_score + 0.3 * exp_score - 0.1 * workload_penalty
        else:
            final_score = 0.6 * skill_score + 0.2 * exp_score - 0.1 * workload_penalty

        ranked.append((user, final_score))

    ranked.sort(key=lambda x: x[1], reverse=True)
    return [r[0] for r in ranked]

@app.route("/assign/<int:user_id>", methods=["POST"])
def assign_employee(user_id):

    if "user_id" not in session or session["role"] != "Manager":
        return redirect(url_for("login"))

    user = User.query.get(user_id)
    if not user:
        return "User not found"

    required_skills = session.get("required_skills")
    complexity = session.get("complexity")

    # 🔹 Check if already assigned
    existing_task = Task.query.filter_by(
        title="Project Assignment",
        assigned_to=user.id
    ).first()

    if existing_task:
        # ✅ ONLY send notification
        project_name = session.get("project_name")
        deadline = session.get("deadline")
        tech_stack = session.get("tech_stack")
        complexity = session.get("complexity")

        notification_message = f"""
        🎉 You have been assigned to a new project.

        📌 Project: {project_name}
        ⚙ Tech Stack: {tech_stack}
        ⏳ Deadline: {deadline} Days
        📊 Complexity: {complexity}

        Please check your dashboard for details.
        """

        notification = Notification(
            user_id=user.id,
            message=notification_message
        )
        db.session.add(notification)
        db.session.commit()
        return redirect(url_for("team"))

    # 🔹 Add to session manual assignments
    manual_assigned = session.get("manual_assigned", [])

    if user_id not in manual_assigned:
        manual_assigned.append(user_id)

    session["manual_assigned"] = manual_assigned

    # 🔹 Create Task
    task = Task(
    title=session.get("project_name"),
    required_skills=", ".join(required_skills),
    complexity=complexity,
    assigned_to=user.id
)

    # 🔹 Increase workload
    user.current_workload = (user.current_workload or 0) + 1

    # 🔹 Send notification
    notification = Notification(
        user_id=user.id,
        message="🎉 You have been newly assigned to the project."
    )

    db.session.add(task)
    db.session.add(notification)
    db.session.commit()

    return redirect(url_for("team"))





@app.route("/notifications")
def notifications():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    # ALL notifications
    notifications = Notification.query.filter_by(
        user_id=user.id
    ).order_by(Notification.id.desc()).all()

    return render_template(
        "notifications.html",
        notifications=notifications
    )

@app.route("/modules")
def modules_page():

    # 🔹 If no project description in session → redirect
    if "project_description" not in session:
        return redirect(url_for("home"))

    description = session.get("project_description")

    # 🔹 Check if modules already exist for this project
    existing_modules = ProjectModule.query.filter_by(
        project_description=description
    ).all()

    # 🔹 If not generated yet → generate once
    if not existing_modules:

        predicted_modules = generate_Intelligent_Modules(description)

        for module in predicted_modules:

            # Handle both dict and string safely
            if isinstance(module, dict):
                module_name = module.get("name")
            else:
                module_name = module

            new_module = ProjectModule(
                project_description=description,
                module_name=module_name,
                assigned_to=None
            )

            db.session.add(new_module)

        db.session.commit()

        # Fetch again after insert
        existing_modules = ProjectModule.query.filter_by(
            project_description=description
        ).all()

    # 🔹 Get developers with workload
    developers = User.query.filter_by(role="Developer").all()

    return render_template(
        "modules.html",
        modules=existing_modules,
        developers=developers
    )
@app.route("/assign_module/<int:module_id>", methods=["POST"])
def assign_module(module_id):

    if "user_id" not in session or session["role"] != "Manager":
        return redirect(url_for("login"))

    module = ProjectModule.query.get(module_id)
    developer_id = request.form.get("developer_id")

    if module and developer_id:

        developer = User.query.get(int(developer_id))

        # assign module
        module.assigned_to = developer.id

        # increase workload
        developer.current_workload = (developer.current_workload or 0) + 1

        # 🔔 create notification
        notification_message = f"""
        📌 New Module Assigned

        Module: {module.module_name}
        Project: {session.get('project_name')}

        Please start working on the assigned module.
        """

        notification = Notification(
            user_id=developer.id,
            message=notification_message
        )

        db.session.add(notification)
        db.session.commit()

    return redirect(url_for("modules_page"))

    return redirect(url_for("modules_page"))
from Intelligent_Module_Engine import generate_Intelligent_Modules

engine = generate_Intelligent_Modules


from Intelligent_Module_Engine import  generate_Intelligent_Modules
from user_model import Module
from user_model import User
from app import db
from traditional_estimator import traditional_resource_estimation

engine = generate_Intelligent_Modules
#=================================
from ucp_estimator import estimate_ucp

#====================
@app.route('/generate_modules', methods=['POST'])
def generate_modules():

    project_description = request.form.get("description")

    # Generate module names
    generated_module_names = generate_Intelligent_Modules(project_description)

    # Clear previous modules
    ProjectModule.query.delete()
    db.session.commit()

    # Save new modules
    for name in generated_module_names:
        new_module = ProjectModule(
            project_description=project_description,
            module_name=name,
            assigned_to=None
        )
        db.session.add(new_module)

    db.session.commit()

    modules = ProjectModule.query.all()
    developers = User.query.filter_by(role="Developer").all()

    return render_template(
        "modules.html",
        modules=modules,
        developers=developers
    )
# =====================================================
# HOME (Project Planning)
# =====================================================

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        if "user_id" not in session:
            return redirect(url_for("login"))

        # ----------------------------
        # Get inputs
        # ----------------------------

        description = request.form.get("description")
        deadline = int(request.form.get("deadline"))

        # ----------------------------
        # RAG Predictions
        # ----------------------------

        arch_data = select_best_architecture(description)
        sdlc_data = select_sdlc_model(description)
        tech_data = select_tech_stack(description)

        # Generate modules
        modules = generate_Intelligent_Modules(description)

        # ----------------------------
        # AI Timeline (NOT deadline based)
        # ----------------------------

       # Estimate optimal project duration
        total_days = estimate_total_days(
            arch_data["name"],
            tech_data["name"],
            sdlc_data["name"]
        )

        # Generate phase-wise timeline
        timeline = generate_timeline(
            total_days,
            arch_data["name"],
            tech_data["name"],
            sdlc_data["name"]
        )

        rag_days = sum(timeline.values())
        # Productivity based effort estimation
        productivity_factor = 18   # hours per day

        # AI efficiency improvement
        ai_efficiency = 0.85

        rag_effort = int(rag_days * productivity_factor * ai_efficiency)

        # Productivity based effort estimation
        productivity_factor = 18   # hours per day

# AI efficiency improvement
        ai_efficiency = 0.85

        
        # ----------------------------
        # Resource Allocation
        # ----------------------------

        resources = select_resources(
            description,
            arch_data["name"],
            sdlc_data["name"],
            rag_days,
            timeline
        )

        complexity = determine_complexity(rag_days)

        # ----------------------------
        # Expand Tech Stack → Skills
        # ----------------------------

        stack_name = tech_data["name"].lower().replace("-", "").replace(" ", "")
        expanded_skills = []

        for key, skills in STACK_SKILL_MAP.items():
            if key in stack_name:
                expanded_skills.extend(skills)

        if not expanded_skills:
            expanded_skills = tech_data["name"].lower().split()

        # ----------------------------
        # Clean similarity scores
        # ----------------------------

        architecture_score = float(arch_data["similarity_score"])
        sdlc_score = float(sdlc_data["similarity_score"])
        tech_score = float(tech_data["similarity_score"])

        clean_timeline = {k: int(v) for k, v in timeline.items()}

        # ----------------------------
        # Store in session
        # ----------------------------

        session["resources"] = resources
        session["required_skills"] = expanded_skills
        session["complexity"] = complexity

        session["architecture"] = arch_data["name"]
        session["architecture_evidence"] = arch_data["evidence"]
        session["architecture_score"] = architecture_score

        session["sdlc"] = sdlc_data["name"]
        session["sdlc_evidence"] = sdlc_data["evidence"]
        session["sdlc_score"] = sdlc_score

        session["tech_stack"] = tech_data["name"]
        session["tech_evidence"] = tech_data["evidence"]
        session["tech_score"] = tech_score

        # AI generated timeline
        session["timeline"] = clean_timeline
        session["rag_days"] = rag_days
        session["rag_effort"] = rag_effort

        # User deadline only for comparison
        session["deadline"] = deadline

        session["project_description"] = description
        session["project_name"] = description[:50]

        return redirect(url_for("dashboard"))

    return render_template("index.html")
    

# =====================================================
# DASHBOARD (RESULT PAGE)
# =====================================================
from Intelligent_Module_Engine import generate_Intelligent_Modules
from ucp_estimator import estimate_ucp
from risk_predictor import predict_project_risk

@app.route("/dashboard")
def dashboard():

    if "architecture" not in session:
        return redirect(url_for("home"))

    resources = session.get("resources")
    timeline = session.get("timeline")

    rag_arch = session.get("architecture")
    rag_stack = session.get("tech_stack")
    rag_sdlc = session.get("sdlc")

    rag_days = session.get("rag_days")
    rag_effort_hours = session.get("rag_effort")

    project_name = session.get("project_name")

    # ----------------------------
    # Recompute effort if missing
    # ----------------------------

    if rag_effort_hours is None and timeline and resources:

        rag_days = sum(timeline.values())

        rag_total_team = max(2, round(rag_effort_hours / (rag_days * 8)))
        rag_effort = rag_days * 8 * rag_total_team * ai_efficiency

        rag_effort_hours = rag_total_team * rag_days * 8

    rag_months = round(rag_days / 30, 1) if rag_days else None

    # ----------------------------
    # Modules
    # ----------------------------

    # ----------------------------
# Modules
# ----------------------------

    modules = ProjectModule.query.all()
    module_names = [m.module_name for m in modules]

    # Safety fallback if modules not generated yet
    if not module_names:
        module_names = ["Authentication", "Dashboard", "Reporting"]

# ----------------------------
# RAG Estimation (Use Case Points)
# ----------------------------

    # ----------------------------
# RAG Estimation (UCP)
# ----------------------------

    ucp_result = estimate_ucp(
        module_names,
        non_functional=["security", "performance"]
    )

    rag_resources = ucp_result["team_size"]
    rag_months_ucp = ucp_result["estimated_months"]

    # ----------------------------
    # Traditional Estimation (COCOMO)
    # ----------------------------
    """
    LOC	= modules × avg LOC
KLOC=	LOC / 1000
Effort =(months)	2.4 × (KLOC^1.05)
Team Size=	effort / months
Effort (hours)=	team × months × 160"""

    traditional_result = traditional_resource_estimation(
        module_names,
        rag_months_ucp
    )

    traditional_developers = traditional_result["Traditional_Team_Size"]

    traditional_testers = max(1, round(traditional_developers * 0.3))
    traditional_managers = 1

    traditional_team = (
        traditional_developers +
        traditional_testers +
        traditional_managers
    )

    # Set months first
    traditional_months = rag_months_ucp

    # Limit traditional timeline to realistic range
    traditional_months = min(traditional_months, 12)

    # Calculate effort
    traditional_effort = traditional_developers * traditional_months * 160

    # ----------------------------
    # Traditional Estimation (COCOMO)
    # ----------------------------

    

    # ----------------------------
    # RAG Team Size
    # ----------------------------

    rag_total_team = max(2, round(rag_effort_hours / (rag_days * 8)))
    rag_team_for_comparison = resources["developers"]

    team_difference = traditional_team - rag_team_for_comparison
    effort_difference = traditional_effort - rag_effort_hours
    timeline_difference = round(traditional_months - rag_months, 1)

    # ----------------------------
    # Efficiency Insight
    # ----------------------------

    if rag_total_team < traditional_team:
        efficiency = "RAG uses fewer resources"
    elif rag_total_team > traditional_team:
        efficiency = "Traditional estimation uses fewer resources"
    else:
        efficiency = "Both estimations recommend the same team size"

    # ----------------------------
    # Traditional Architecture Selection
    # ----------------------------

    atam_result = evaluate_architecture(
        performance=4,
        security=4,
        scalability=5,
        maintainability=4,
        reliability=4
    )

    ahp_result = ahp_select_tech_stack(
        performance=4,
        scalability=5,
        cost=3,
        developer_skill=4
    )

    sdlc_rule = select_sdlc(
        project_type="AI",
        project_size="Large",
        requirement_stability="Changing"
    )

    # ----------------------------
    # Risk Prediction
    # ----------------------------

    # ----------------------------
# Risk Prediction
# ----------------------------

    # ----------------------------
# Risk Prediction
# ----------------------------

    deadline = session.get("deadline")

    modules = len(module_names)

    complexity = max(1, min(10, int(modules / 4) + 1))

    modules = max(2, min(int(modules / 2), 16))

    developers = User.query.filter_by(role="Developer").all()

    if developers:
        avg_experience = sum(d.experience_years or 0 for d in developers) / len(developers)
    else:
        avg_experience = 3

    avg_experience = max(3, min(int(avg_experience), 10))

    if developers:
        avg_workload = sum(d.current_workload or 0 for d in developers) / len(developers)
    else:
        avg_workload = 2

    avg_workload = max(1, min(int(avg_workload), 10))

    required_skills = session.get("required_skills", [])

    skill_scores = []

    for dev in developers:
        score = skill_similarity(dev.skills, required_skills)
        skill_scores.append(score)

    if skill_scores:
        skill_match = sum(skill_scores) / len(skill_scores) * 100
    else:
        skill_match = 70

    skill_match = max(70, min(int(skill_match), 100))

    timeline_days = max(30, min(deadline, 180))

    print("RISK INPUT:", complexity, timeline_days, modules, avg_experience, avg_workload, skill_match)

    risk = predict_project_risk(
        complexity,
        timeline_days,
        modules,
        avg_experience,
        avg_workload,
        skill_match
    )
    # ----------------------------
    # Render Dashboard
    # ----------------------------

    return render_template(

        "dashboard.html",

        project_name=project_name,

        # RAG Architecture
        architecture=rag_arch,
        architecture_evidence=session.get("architecture_evidence"),

        # SDLC
        sdlc=rag_sdlc,
        sdlc_evidence=session.get("sdlc_evidence"),

        # Tech Stack
        tech_stack=rag_stack,
        tech_evidence=session.get("tech_evidence"),

        # Timeline
        timeline=timeline,
        rag_days=rag_days,

        # Resources
        developers=resources["developers"],
        testers=resources["testers"],
        project_managers=resources["project_managers"],

        # Traditional Estimation
        traditional_team=traditional_team,
        traditional_effort=traditional_effort,
        traditional_months=traditional_months,

        # RAG Estimation
        rag_total_team=rag_total_team,
        rag_effort_hours=rag_effort_hours,
        rag_months=rag_months,

        # Comparison
        team_difference=team_difference,
        effort_difference=effort_difference,
        timeline_difference=timeline_difference,
        rag_team_for_comparison=rag_team_for_comparison,

        efficiency=efficiency,

        # Extra analytics
        ucp=ucp_result,

        # Risk
        risk=risk,

        # Traditional methods
        atam_arch=atam_result["recommended_architecture"],
        ahp_stack=ahp_result["recommended_stack"],
        sdlc_rule=sdlc_rule
    )
import joblib
import numpy as np


@app.route("/predict_risk", methods=["POST"])
def predict_risk():

    complexity = int(request.form["complexity"])
    timeline = int(request.form["timeline"])
    modules = int(request.form["modules"])
    experience = int(request.form["experience"])
    workload = int(request.form["workload"])
    skills = int(request.form["skills"])

    risk = predict_project_risk(
        complexity,
        timeline,
        modules,
        experience,
        workload,
        skills
    )

    return render_template(
        "dashboard.html",
        risk=risk
    )

# =====================================================
# TEAM PAGE
# =====================================================

@app.route("/team")
def team():

    if "user_id" not in session or session["role"] != "Manager":
        return redirect(url_for("login"))

    required_resources = session.get("resources")
    required_skills = session.get("required_skills")
    complexity = session.get("complexity")

    if not required_resources:
        return redirect(url_for("home"))

    # Get all users by role
    developers = User.query.filter_by(role="Developer").all()
    testers = User.query.filter_by(role="Tester").all()
    managers = User.query.filter_by(role="Manager").all()

    # Rank workers
    ranked_devs = rank_workers(developers, required_skills, complexity)
    ranked_testers = rank_workers(testers, required_skills, complexity)
    ranked_pm = rank_workers(managers, required_skills, complexity)

    developers_needed = required_resources["developers"]
    testers_needed = required_resources["testers"]
    pm_needed = required_resources["project_managers"]

    # Recommended employees
    recommended = {
        "developers": ranked_devs[:developers_needed],
        "testers": ranked_testers[:testers_needed],
        "managers": ranked_pm[:pm_needed]
    }

    # 🔥 Collect recommended IDs
    recommended_ids = set()

    for role_list in recommended.values():
        for user in role_list:
            recommended_ids.add(user.id)

    # 🔥 Get ALL users except recommended
    all_users = User.query.all()

    all_employees = [
        user for user in all_users
        if user.id not in recommended_ids
    ]

    # Shortage calculation
    dev_shortage = max(0, developers_needed - len(ranked_devs))
    tester_shortage = max(0, testers_needed - len(ranked_testers))
    pm_shortage = max(0, pm_needed - len(ranked_pm))

    return render_template(
        "team.html",
        recommended=recommended,
        all_employees=all_employees,
        dev_shortage=dev_shortage,
        tester_shortage=tester_shortage,
        pm_shortage=pm_shortage
    )


# =====================================================
# LOGIN / LOGOUT
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()

        if user and user.check_password(request.form["password"]):
            session["user_id"] = user.id
            session["role"] = user.role
            session["user_name"] = user.name

            if user.role == "Manager":
                return redirect(url_for("home"))
            else:
                return redirect(url_for("worker_dashboard"))

        return "Invalid credentials"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
@app.route("/worker_dashboard")
def worker_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    tasks = Task.query.filter_by(assigned_to=user.id).all()

    modules = ProjectModule.query.filter_by(
        assigned_to=user.id
    ).all()

    # ONLY ONE latest notification
    latest_notification = Notification.query.filter_by(
        user_id=user.id
    ).order_by(Notification.id.desc()).first()

    performance = Performance.query.filter_by(
        user_id=user.id
    ).first()

    return render_template(
        "worker_dashboard.html",
        user=user,
        tasks=tasks,
        modules=modules,
        latest_notification=latest_notification,
        performance=performance
    )
if __name__ == "__main__":
    app.run(debug=True)