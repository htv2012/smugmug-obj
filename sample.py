#!/usr/bin/env python3
from smugmug_obj.smugmug import Smug

count = 0


def print_node(node, level: int = 0):
    global count
    if count > 10:
        return
    count += 1
    print(level * "    ", end="")
    print(f"{node.node_type}: {node.name}")
    if node.has_children:
        for child in node.iter_children():
            print_node(child, level=level + 1)


smug = Smug()
root = smug.root
print_node(root)
