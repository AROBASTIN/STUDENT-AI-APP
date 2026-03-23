def calculate_cgpa(marks):
    if not marks:
        return 0.0

    average = sum(marks) / len(marks)
    return round(average / 10, 2)
