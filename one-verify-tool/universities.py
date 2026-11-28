"""
Curated High-Success University List - PLATINUM EDITION
Rotated list to avoid saturation. Includes High-Acceptance Targets.
"""

import random
from typing import Dict

UNIVERSITIES = {
    # Large Public Universities (High Trust)
    "University of Florida": {"id": 2548, "domain": "ufl.edu"},
    "The Ohio State University": {"id": 2552, "domain": "osu.edu"},
    "Purdue University": {"id": 2576, "domain": "purdue.edu"},
    "University of Arizona": {"id": 2530, "domain": "arizona.edu"},
    "University of Illinois Urbana-Champaign": {"id": 2544, "domain": "illinois.edu"},
    "Michigan State University": {"id": 2546, "domain": "msu.edu"},
    
    # High-Volume Online Friendly (The "Green" Zone)
    "Liberty University": {"id": 1224, "domain": "liberty.edu"},
    "Southern New Hampshire University": {"id": 8326, "domain": "snhu.edu"},
    "Grand Canyon University": {"id": 5069, "domain": "gcu.edu"},
    "Utah Valley University": {"id": 14216, "domain": "uvu.edu"},
    
    # Additional US Universities
    "Pennsylvania State University-Main Campus": {"id": 2565, "domain": "psu.edu"},
    "University of California, Los Angeles": {"id": 3499, "domain": "ucla.edu"},
    "University of California, Berkeley": {"id": 3491, "domain": "berkeley.edu"},
    "Massachusetts Institute of Technology": {"id": 1953, "domain": "mit.edu"},
    "Stanford University": {"id": 3113, "domain": "stanford.edu"},
    "New York University": {"id": 2285, "domain": "nyu.edu"},
    "Harvard University": {"id": 1426, "domain": "harvard.edu"},
    "Yale University": {"id": 590759, "domain": "yale.edu"},
    "Princeton University": {"id": 2626, "domain": "princeton.edu"},
    "Columbia University": {"id": 698, "domain": "columbia.edu"},
    "University of Chicago": {"id": 3508, "domain": "uchicago.edu"},
    "Duke University": {"id": 943, "domain": "duke.edu"},
    "Cornell University": {"id": 751, "domain": "cornell.edu"},
    "Northwestern University": {"id": 2420, "domain": "northwestern.edu"},
    "University of Michigan": {"id": 3568, "domain": "umich.edu"},
    "University of Texas at Austin": {"id": 3686, "domain": "utexas.edu"},
    "Georgia Institute of Technology": {"id": 1217, "domain": "gatech.edu"},
    "Carnegie Mellon University": {"id": 602, "domain": "cmu.edu"},
    "University of California, San Diego": {"id": 3477, "domain": "ucsd.edu"},
    "University of North Carolina at Chapel Hill": {"id": 3600, "domain": "unc.edu"},
    "University of Southern California": {"id": 3645, "domain": "usc.edu"},
    "University of Pennsylvania": {"id": 3629, "domain": "upenn.edu"},
    "Indiana University Bloomington": {"id": 1603, "domain": "iu.edu"},
    "Ohio State University": {"id": 2506, "domain": "osu.edu"},
    "University of Washington": {"id": 3761, "domain": "uw.edu"},
    "University of Wisconsin-Madison": {"id": 3770, "domain": "wisc.edu"},
    "University of Maryland": {"id": 3562, "domain": "umd.edu"},
    "Boston University": {"id": 519, "domain": "bu.edu"},
    "Arizona State University": {"id": 378, "domain": "asu.edu"},
    "University of Florida": {"id": 3521, "domain": "ufl.edu"},
    "University of California, Davis": {"id": 3483, "domain": "ucdavis.edu"},
    "Santa Monica College": {"id": 2874, "domain": "smc.edu"},
    "Northern Virginia Community College": {"id": 2350, "domain": "nvcc.edu"},
}


def get_random_university() -> Dict:
    """Select a random university from the curated list"""
    import random as _random
    name = _random.choice(list(UNIVERSITIES.keys()))
    data = UNIVERSITIES[name]
    
    return {
        "name": name,
        "id": data["id"],
        "idExtended": str(data["id"]),
        "domain": data["domain"]
    }
