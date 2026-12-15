"""Rebuild the fictional loan applications used in Part 2."""

import csv
import math
import random
from pathlib import Path


OUTPUT = Path(__file__).with_name("loan_applications.csv")
COLUMNS = ("income", "credit_score", "loan_amount", "loan_term", "employment_status", "loan_approved")

# Preserve the three examples and their original decisions from the brief.
EXAMPLES = [
    (50000, 600, 10000, 36, "employed", 1),
    (30000, 550, 5000, 24, "self-employed", 0),
    (70000, 750, 30000, 60, "employed", 1),
]


def generate_application(rng):
    income = rng.randrange(20000, 120001, 1000)
    credit_score = rng.randint(450, 850)
    loan_amount = rng.randrange(2000, 50001, 500)
    loan_term = rng.choice([12, 24, 36, 48, 60])
    employment_status = rng.choice(["employed", "self-employed"])

    # Approximate the share of monthly income needed to repay principal.
    monthly_payment = loan_amount / loan_term
    payment_share = monthly_payment / (income / 12)

    # These invented weights describe a simulation, not a lending policy.
    # A random draw lets similar applications receive different decisions.
    score = (credit_score - 650) / 80 + (0.20 - payment_share) * 6
    probability = 1 / (1 + math.exp(-score))
    approved = int(rng.random() < probability)

    return income, credit_score, loan_amount, loan_term, employment_status, approved


def main():
    rng = random.Random(42)
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(EXAMPLES)
        for _ in range(1000 - len(EXAMPLES)):
            writer.writerow(generate_application(rng))


if __name__ == "__main__":
    main()
