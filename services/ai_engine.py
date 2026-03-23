def get_risk_level(cgpa, study_time):

    if cgpa < 6 or study_time < 10:
        return "High"
    elif cgpa < 7:
        return "Medium"
    else:
        return "Low"


def get_career_guidance(cgpa):

    if cgpa < 6:
        return "Focus on basics + skill building"
    elif cgpa < 7:
        return "Internships + improve consistency"
    else:
        return "Core jobs / higher studies"


def get_recovery_plan(cgpa, risk):

    if risk == "High":
        return {
            "duration": "90 Days",
            "focus": "Strong foundation",
            "daily": "5 hrs/day"
        }

    elif risk == "Medium":
        return {
            "duration": "60 Days",
            "focus": "Improve weak subjects",
            "daily": "3 hrs/day"
        }

    else:
        return {
            "duration": "30 Days",
            "focus": "Skill upgrade",
            "daily": "2 hrs/day"
        }