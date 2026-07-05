This scheduler automatically creates balanced scrim pairings based on team availability while avoiding weekly opponents and unnecessary repeat matchups.

Each week, update the following things:

==========
# RANKS "Team Name": Overall rank in whole league

RANKS = {
    "Team 1": 1,
    "Team 2": 2,
...
    "Team 23": 23,
    "Team 24": 24,
}

==========
# WEEK_MATCHES "Team Name", "Team Name"

WEEK_MATCHES = [
    ("Team 1", "Team 24"),
    ("Team 2", "Team 23"),
...
    ("Team 11", "Team 14"),
    ("Team 12", "Team 13"),
]

==========
# SCRIM_REQUESTS

# If every team wants every scrim, leave it this way
team: SLOTS[:] for team in TEAMS

# For any team that wants less slots, input the request manually as in the example
SCRIM_REQUESTS["Team 1"] = [
    "Saturday 8:30",
    "Sunday 9:30",
    "Monday 8:30",
]