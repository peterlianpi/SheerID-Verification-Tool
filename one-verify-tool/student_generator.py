"""
Student Data Generator - PLATINUM EDITION
Generates realistic student profiles with Faker
"""

import random
from datetime import datetime, timedelta
from typing import Dict, Optional

try:
    from faker import Faker
    HAS_FAKER = True
except ImportError:
    HAS_FAKER = False

import universities


def generate_student_profile(university: Optional[Dict] = None) -> Dict:
    """
    Generate a full student profile with realistic data
    """
    if not university:
        university = universities.get_random_university()

    if HAS_FAKER:
        fake = Faker('en_US')
        first_name = fake.first_name()
        last_name = fake.last_name()
    else:
        first_names = ["James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph",
                       "Thomas", "Christopher", "Charles", "Daniel", "Matthew", "Anthony", "Mark",
                       "Donald", "Steven", "Andrew", "Paul", "Joshua", "Kenneth", "Kevin", "Brian",
                       "George", "Timothy", "Ronald", "Edward", "Jason", "Jeffrey", "Ryan",
                       "Mary", "Patricia", "Jennifer", "Linda", "Barbara", "Elizabeth", "Susan",
                       "Jessica", "Sarah", "Karen", "Lisa", "Nancy", "Betty", "Margaret", "Sandra",
                       "Ashley", "Kimberly", "Emily", "Donna", "Michelle", "Dorothy", "Carol",
                       "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura",
                       "Emma", "Olivia", "Ava", "Isabella", "Sophia", "Mia", "Charlotte", "Amelia"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                      "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
                      "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
                      "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
                      "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
                      "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell",
                      "Mitchell", "Carter", "Roberts", "Turner", "Phillips", "Evans", "Parker", "Edwards"]
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)

    # Generate DOB (18-24 years old)
    age = random.randint(18, 24)
    dob_date = datetime.now() - timedelta(days=age * 365 + random.randint(0, 364))
    birth_date = dob_date.strftime("%Y-%m-%d")

    # Generate Email based on University Domain
    domain = university.get("domain", "edu")
    digits = "".join([str(random.randint(0, 9)) for _ in range(random.choice([2, 3]))])

    # Randomize email format
    fmt = random.choice(["dot", "shrd", "fl"])
    if fmt == "dot":
        email = f"{first_name.lower()}.{last_name.lower()}{digits}@{domain}"
    elif fmt == "shrd":
        email = f"{first_name[0].lower()}{last_name.lower()}{digits}@{domain}"
    else:
        email = f"{first_name.lower()}{last_name[0].lower()}{digits}@{domain}"

    return {
        "firstName": first_name,
        "lastName": last_name,
        "birthDate": birth_date,
        "email": email,
        "organization": university,
        "metadata": {
            "locale": "en-US"
        },
        "display_info": {
            "full_name": f"{first_name} {last_name}",
            "age": age,
            "university": university["name"]
        }
    }
