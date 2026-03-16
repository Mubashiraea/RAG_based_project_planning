import re

def generate_Intelligent_Modules(description):

    description = description.lower()

    modules = []

    # Core modules for almost every system
    modules.extend([
        "User Authentication",
        "User Management",
        "Database Management",
        "Notification System",
        "Dashboard"
    ])

    # AI related modules
    if "ai" in description or "machine learning" in description:
        modules.extend([
            "Data Collection",
            "Model Training",
            "Prediction Engine",
            "Model Evaluation"
        ])

    # E-commerce modules
    if "ecommerce" in description or "shopping" in description or "store" in description:
        modules.extend([
            "Product Management",
            "Cart Management",
            "Order Processing",
            "Payment Gateway"
        ])

    # Healthcare modules
    if "medical" in description or "hospital" in description or "patient" in description:
        modules.extend([
            "Patient Records",
            "Doctor Management",
            "Appointment Scheduling",
            "Medical Report Analysis"
        ])

    # IoT modules
    if "iot" in description or "sensor" in description:
        modules.extend([
            "Device Management",
            "Sensor Data Processing",
            "Real-Time Monitoring",
            "Alert System"
        ])

    # Analytics modules
    if "analytics" in description or "prediction" in description:
        modules.extend([
            "Data Analytics",
            "Visualization Dashboard",
            "Reporting System"
        ])

    # remove duplicates
    modules = list(set(modules))

    return modules