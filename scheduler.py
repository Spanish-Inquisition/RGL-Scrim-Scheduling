import networkx as nx

# ============================================================
# INPUTS
# ============================================================

SLOTS = [
    "Saturday 8:30",
    "Saturday 9:30",
    "Sunday 8:30",
    "Sunday 9:30",
    "Monday 8:30",
]

# Best scrims get scheduled first.
# Output will still print in normal weekend order.
SCHEDULING_ORDER = [
    "Monday 8:30",
    "Sunday 9:30",
    "Sunday 8:30",
    "Saturday 9:30",
    "Saturday 8:30",
]

TEAMS = [
    "Team 1", "Team 2", "Team 3", "Team 4", "Team 5", "Team 6",
    "Team 7", "Team 8", "Team 9", "Team 10", "Team 11", "Team 12",
    "Team 13", "Team 14", "Team 15", "Team 16", "Team 17", "Team 18",
    "Team 19", "Team 20", "Team 21", "Team 22", "Team 23", "Team 24",
]

RANKS = {
    "Team 1": 1,
    "Team 2": 2,
    "Team 3": 3,
    "Team 4": 4,
    "Team 5": 5,
    "Team 6": 6,
    "Team 7": 7,
    "Team 8": 8,
    "Team 9": 9,
    "Team 10": 10,
    "Team 11": 11,
    "Team 12": 12,
    "Team 13": 13,
    "Team 14": 14,
    "Team 15": 15,
    "Team 16": 16,
    "Team 17": 17,
    "Team 18": 18,
    "Team 19": 19,
    "Team 20": 20,
    "Team 21": 21,
    "Team 22": 22,
    "Team 23": 23,
    "Team 24": 24,
}

WEEK_MATCHES = [
    ("Team 1", "Team 24"),
    ("Team 2", "Team 23"),
    ("Team 3", "Team 22"),
    ("Team 4", "Team 21"),
    ("Team 5", "Team 20"),
    ("Team 6", "Team 19"),
    ("Team 7", "Team 18"),
    ("Team 8", "Team 17"),
    ("Team 9", "Team 16"),
    ("Team 10", "Team 15"),
    ("Team 11", "Team 14"),
    ("Team 12", "Team 13"),
]

SCRIM_REQUESTS = {
    team: SLOTS[:] for team in TEAMS
}

# Example:
# SCRIM_REQUESTS["Team 1"] = [
#     "Saturday 8:30",
#     "Sunday 9:30",
#     "Monday 8:30",
# ]


# ============================================================
# SETTINGS
# ============================================================

MAX_TRUE_RANK_GAP_BEFORE_REPEAT = 8

REPEAT_PENALTY = 100
# Repeats are heavily punished even when allowed.

UNPAIRED_PENALTY = 1000


# ============================================================
# SCHEDULER
# ============================================================

def pair_key(a, b):
    return tuple(sorted((a, b)))


def build_week_opponents(matches):
    opponents = {}

    for a, b in matches:
        opponents[a] = b
        opponents[b] = a

    return opponents


def effective_ranks(available_teams, ranks):
    ordered = sorted(available_teams, key=lambda t: ranks[t])
    return {team: i + 1 for i, team in enumerate(ordered)}


def true_rank_gap(a, b, ranks):
    return abs(ranks[a] - ranks[b])


def has_good_non_repeat_option(team, available, ranks, week_opponents, previous_scrims):
    for other in available:
        if other == team:
            continue

        if week_opponents.get(team) == other:
            continue

        if pair_key(team, other) in previous_scrims:
            continue

        if true_rank_gap(team, other, ranks) <= MAX_TRUE_RANK_GAP_BEFORE_REPEAT:
            return True

    return False


def repeat_allowed(a, b, available, ranks, week_opponents, previous_scrims):
    """
    A repeat is only allowed if at least one of the two teams
    does not have a non-repeat option within 8 true-rank places.
    """
    a_has_good_option = has_good_non_repeat_option(
        a, available, ranks, week_opponents, previous_scrims
    )

    b_has_good_option = has_good_non_repeat_option(
        b, available, ranks, week_opponents, previous_scrims
    )

    return not (a_has_good_option and b_has_good_option)


def schedule_slot(slot, teams, ranks, scrim_requests, week_opponents, previous_scrims):
    available = [
        team for team in teams
        if slot in scrim_requests.get(team, [])
    ]

    eff_rank = effective_ranks(available, ranks)

    G = nx.Graph()

    for team in available:
        G.add_node(team)

    if len(available) % 2 == 1:
        bye_team = f"__BYE__{slot}"
        G.add_node(bye_team)

    nodes = list(G.nodes)

    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:

            if str(a).startswith("__BYE__") or str(b).startswith("__BYE__"):
                G.add_edge(a, b, weight=UNPAIRED_PENALTY)
                continue

            # Never scrim this week's official match opponent.
            if week_opponents.get(a) == b:
                continue

            is_repeat = pair_key(a, b) in previous_scrims

            if is_repeat:
                if not repeat_allowed(
                    a, b, available, ranks, week_opponents, previous_scrims
                ):
                    continue

            effective_rank_distance = abs(eff_rank[a] - eff_rank[b])
            true_distance = true_rank_gap(a, b, ranks)

            repeat_cost = REPEAT_PENALTY if is_repeat else 0

            total_cost = (
                effective_rank_distance
                + true_distance * 0.01
                + repeat_cost
            )

            G.add_edge(a, b, weight=total_cost)

    matching = nx.algorithms.matching.min_weight_matching(
        G,
        weight="weight",
    )

    scrims = []
    byes = []

    for a, b in matching:
        if str(a).startswith("__BYE__"):
            byes.append(b)
        elif str(b).startswith("__BYE__"):
            byes.append(a)
        else:
            scrims.append((a, b))
            previous_scrims.add(pair_key(a, b))

    scrims.sort(key=lambda pair: min(ranks[pair[0]], ranks[pair[1]]))
    byes.sort(key=lambda t: ranks[t])

    return scrims, byes


def schedule_all_scrims():
    week_opponents = build_week_opponents(WEEK_MATCHES)
    previous_scrims = set()

    full_schedule = {}

    for slot in SCHEDULING_ORDER:
        scrims, byes = schedule_slot(
            slot=slot,
            teams=TEAMS,
            ranks=RANKS,
            scrim_requests=SCRIM_REQUESTS,
            week_opponents=week_opponents,
            previous_scrims=previous_scrims,
        )

        full_schedule[slot] = {
            "scrims": scrims,
            "byes": byes,
        }

    return full_schedule


def print_schedule(schedule):
    print("\nSCRIM SCHEDULE\n")

    # Determine the maximum number of matches in any slot
    max_matches = max(len(schedule[slot]["scrims"]) for slot in SLOTS)

    # Print column headers
    col_width = 24
    print("".join(slot.center(col_width) for slot in SLOTS))
    print("-" * (col_width * len(SLOTS)))

    # Print one row of matches at a time
    for i in range(max_matches):
        row = ""

        for slot in SLOTS:
            scrims = schedule[slot]["scrims"]

            if i < len(scrims):
                a, b = scrims[i]
                text = f"{a} vs {b}"
            else:
                text = ""

            row += text.ljust(col_width)

        print(row)

    # Print byes (if any)
    any_byes = any(schedule[slot]["byes"] for slot in SLOTS)

    if any_byes:
        print("\nByes:")
        for slot in SLOTS:
            if schedule[slot]["byes"]:
                print(f"{slot}: {', '.join(schedule[slot]['byes'])}")

# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    schedule = schedule_all_scrims()
    print_schedule(schedule)