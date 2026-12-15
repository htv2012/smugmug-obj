#!/usr/bin/env python3

from smugmug_obj.auth import get_session


def u(uri: str):
    return f"https://api.smugmug.com/api/v2{uri}"


session = get_session(access="Full", permissions="Read")

# Get auth user
params = {"Accept": "application/json"}
resp = session.get(u("!authuser"), params=params)
print(resp.ok)
