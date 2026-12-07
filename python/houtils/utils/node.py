import random
from collections import deque
from math import inf
from typing import Iterator, Tuple

import hou


def random_color() -> hou.Color:
    color = hou.Color()
    color.setHSV(
        (
            random.random() * 360.0,
            0.6 + random.random() * 0.4,
            0.8 + random.random() * 0.2,
        )
    )
    return color


def default_node_color(node: hou.OpNode) -> hou.Color:
    if stored_color := node.userData("houtils:default_color"):
        color = hou.Color(tuple(map(float, stored_color.split())))
    else:
        color = node.type().defaultColor()
    return color


class TraversalState:
    def __init__(self):
        self.skip = False


def traverse_up(node: hou.OpNode) -> Iterator[Tuple[hou.OpNode, TraversalState]]:
    queue = deque(node.inputs())
    store = set()
    container = node.parent()
    while queue:
        if (
            ((input := queue.popleft()) is None)
            or (input in store)
            or (input.parent() != container)
        ):
            continue

        state = TraversalState()

        yield input, state

        store.add(input)
        if state.skip:
            continue

        parents = (
            inp
            for inp in reversed(input.inputs())
            if inp is not None and inp.parent() == container
        )

        queue.extendleft(parents)


def traverse_down(node: hou.OpNode) -> Iterator[Tuple[hou.OpNode, TraversalState]]:
    queue = deque(node.outputsWithIndices(True))
    store = set()
    while queue:
        current = queue.pop()
        if (
            ((child := current[0]) is None)
            or (child in store)
            or (current[2] != child.inputsWithIndices(True)[0][2])
        ):
            continue

        state = TraversalState()

        yield child, state

        store.add(child)
        if state.skip:
            continue

        queue.extend(child.outputsWithIndices(True))


def find_closet(
    node: hou.OpNode, target_type: str, max_dist: float = inf
) -> None | hou.OpNode:
    origin = node.position()

    closest = None
    targets = set(
        [
            child
            for child in node.parent().children()
            if child.type().name() == target_type
        ]
    )
    for target in targets:
        pos = target.position()
        distance = (origin - pos).length()
        if distance <= max_dist:
            closest = target
            radius = distance

    return closest
