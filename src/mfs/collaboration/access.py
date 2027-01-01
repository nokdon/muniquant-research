"""Team assignments for the three-team and two-team rounds.

S014 reused the S13 roster and quota. The separate director never posted
to the research board. A controller represented it when necessary.
"""

S09_RESEARCHERS = ("free1", "free2", "free3", "free4", "hidden", "structural")
S12_PROFILE = "hybrid-s12"
S12_TEAMS = ("A", "B", "C")
S12_CODEX_RESEARCHERS = tuple(f"{team.lower()}-astra-{role}"
                             for team in S12_TEAMS for role in S09_RESEARCHERS)
S12_OPUS_RESEARCHERS = tuple(f"{team.lower()}-opus-free{index}"
                             for team in S12_TEAMS for index in (1, 2))
S12_REDS = tuple("red-" + team for team in S12_TEAMS)
S12_RESEARCHERS = tuple(role for team in S12_TEAMS
                        for role in (*S12_CODEX_RESEARCHERS, *S12_OPUS_RESEARCHERS)
                        if role.startswith(team.lower() + "-"))
S12_GROUPS = {role: team for team in S12_TEAMS
              for role in (*S12_RESEARCHERS, *S12_REDS)
              if role.startswith(team.lower() + "-") or role == "red-" + team}
S13_PROFILE = "hybrid-s13"
ACCESS_PROFILE = "hybrid-s014"
S13_TEAMS = ("A", "B")
S13_CODEX_RESEARCHERS = tuple(f"{team.lower()}-astra-{role}"
                               for team in S13_TEAMS for role in S09_RESEARCHERS)
S13_OPUS_RESEARCHERS = tuple(f"{team.lower()}-opus-free{index}"
                              for team in S13_TEAMS for index in (1, 2, 3))
S13_REDS = tuple("red-" + team for team in S13_TEAMS)
S13_RESEARCHERS = tuple(role for team in S13_TEAMS
                        for role in (*S13_CODEX_RESEARCHERS, *S13_OPUS_RESEARCHERS)
                        if role.startswith(team.lower() + "-"))
_TEAM_BY_ROLE = {**S12_GROUPS, **{r: r[0].upper() for r in S13_RESEARCHERS}}
SHARED_ROLES = ("coordinator", "data", "field", "director")
MERGE_SECONDS = 1200


def access_profile(profile):
    return profile == ACCESS_PROFILE


def team_for(role):
    return _TEAM_BY_ROLE.get(role)


def teams(profile):
    return {S12_PROFILE: S12_TEAMS, S13_PROFILE: S13_TEAMS, ACCESS_PROFILE: S13_TEAMS}.get(profile, ())


def team_seats(profile):
    """Split the six automatic finalist seats equally between active teams."""
    return 6 // len(teams(profile))


def review_team(profile, team):
    groups = teams(profile)
    return groups[(groups.index(team) + 1) % len(groups)]


def researchers(profile=ACCESS_PROFILE):
    if profile == S12_PROFILE:
        return S12_RESEARCHERS
    if profile in (S13_PROFILE, ACCESS_PROFILE):
        return S13_RESEARCHERS
    raise ValueError(f"unknown research profile {profile}")


def roles(profile=ACCESS_PROFILE):
    reds = S12_REDS if profile == S12_PROFILE else S13_REDS
    return ("coordinator", "data", *researchers(profile), "field", *reds)
