#!/usr/bin/env python3
from smugmug_obj.smugmug import Smug


def print_node(node, level: int = 0):
    print(level * "    ", end="")
    print(node.name, node)
    if node.has_children:
        for child in node.iter_children():
            print_node(child, level=level + 1)


smug = Smug()
root = smug.root
print_node(root)
