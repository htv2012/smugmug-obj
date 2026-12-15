#!/usr/bin/env python3
from smugmug_obj.smugmug import Smug


def u(uri: str):
    return f"https://api.smugmug.com/api/v2{uri}"


smug = Smug()
root = smug.root
