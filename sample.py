#!/usr/bin/env python3
from smugmug_obj.smugmug import Smug

smug = Smug()
root = smug.root
print(f"{root=}")
print(f"{root.has_children=}")
for child in root:
    print(child.name, child)
# bug: only return partial children, not all of them.
