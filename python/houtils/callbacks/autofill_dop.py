import hdefereval
import hou
from houtils.utils.node import find_closet


def fill(node: hou.OpNode):
    closest = find_closet(node, "dopnet", 15)
    if not closest:
        return

    node.parm("doppath").set(node.relativePathTo(closest))
    if parm := node.parm("defobj") or node.parm("objpattern"):
        candidates = [
            obj
            for obj in closest.simulation().objects()
            if obj.creator() and obj.creator().parent().type().name() != "staticobject"
        ]
        if candidates:
            parm.set(min(candidates, key=lambda o: o.objid()).name())


def main(kwargs: dict):
    hdefereval.executeDeferred(lambda node=kwargs["node"]: fill(node))
