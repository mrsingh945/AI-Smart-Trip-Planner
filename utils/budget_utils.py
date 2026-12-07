# ----------------------------------
# BUDGET CALCULATOR
# ----------------------------------

BUDGET_ALLOCATIONS = {
    "Budget": {
        "Accommodation": 30,
        "Food": 25,
        "Transportation": 30,
        "Activities": 10,
        "Miscellaneous": 5
    },
    "Balanced": {
        "Accommodation": 35,
        "Food": 25,
        "Transportation": 25,
        "Activities": 10,
        "Miscellaneous": 5
    },
    "Luxury": {
        "Accommodation": 40,
        "Food": 20,
        "Transportation": 20,
        "Activities": 15,
        "Miscellaneous": 5
    }
}


def calculate_budget(total_budget, travelers, total_days, travel_style):

    if total_budget <= 0:
        raise ValueError("Budget must be greater than zero.")

    if travelers <= 0:
        raise ValueError("Number of travelers must be greater than zero.")

    if total_days <= 0:
        raise ValueError("Trip duration must be greater than zero.")

    if travel_style not in BUDGET_ALLOCATIONS:
        raise ValueError("Invalid travel style.")

    allocations = BUDGET_ALLOCATIONS[travel_style]

    budget_breakdown = {}

    for category, percentage in allocations.items():

        amount = round(total_budget * percentage / 100)

        budget_breakdown[category] = {
            "percentage": percentage,
            "amount": amount
        }

    # Ensure the category amounts add up exactly to the total budget.
    difference = total_budget - sum(
        item["amount"] for item in budget_breakdown.values()
    )

    budget_breakdown["Miscellaneous"]["amount"] += difference

    return {
        "total_budget": total_budget,
        "travelers": travelers,
        "total_days": total_days,
        "travel_style": travel_style,
        "per_person_budget": round(total_budget / travelers),
        "per_day_budget": round(total_budget / total_days),
        "budget_breakdown": budget_breakdown
    }