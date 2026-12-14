"""Fixed public-API cases for the empty SavedTensor lifetime successor."""
import itertools
import struct

ROOT_WORDS = (0xc0000000, 0xbf800000, 0x3f800000, 0x40000000)
ROOT_RAW = struct.pack("<4I", *ROOT_WORDS)
ROOT_AFTER_ADD_ONE = struct.pack("<4f", -1.0, 0.0, 2.0, 3.0)
ALPHA = 0x3fd0000000000000
EMPTY_LAYOUTS = (
    ("rank1", (0,), (17,)),
    ("rank2", (0, 3), (20, 2)),
    ("rank3", (2, 0, 3), (99, 17, 2)),
    ("rank4", (2, 3, 0, 4), (31, 17, 7, 2)),
)
OPERATIONS = ("view", "fixed_leaky", "parameterized_leaky")
EXPECTED = dict(cases=188, positive_cases=148, version_cases=32, bounds_cases=8,
                backward_successes=460, saved_version_refusals=64,
                nonempty_bounds_refusals=7, stale_handle_refusals=752)

def activation_command(operation, handle):
    if operation == "fixed_leaky":
        return (3, 65537, handle)
    if operation == "parameterized_leaky":
        return (3, 65541, handle, ALPHA)
    raise ValueError("view is an existing public tensor, not an activation request")

def cases():
    result = []
    for layout, offset, retain, root_first, operation in itertools.product(
            EMPTY_LAYOUTS, (0,1,1 << 30), (False,True), (False,True), OPERATIONS):
        label, shape, strides = layout
        result.append(dict(family="positive", name=f"{label}-o{offset}-r{int(retain)}-x{int(root_first)}-{operation}",
            shape=shape,strides=strides,offset=offset,retain=retain,root_first=root_first,
            operation=operation,backward_rounds=3))
    for offset in (4,(1 << 28)-1,1 << 28,(1 << 28)+1):
        result.append(dict(family="positive",name=f"offset-boundary-{offset}",
            shape=(0,3),strides=(20,2),offset=offset,retain=True,root_first=False,
            operation="parameterized_leaky",backward_rounds=3))
    for offset, retain, root_first, timing, operation in itertools.product(
            (1,1 << 30),(False,True),(False,True),("before_first","after_first"),
            ("fixed_leaky","parameterized_leaky")):
        result.append(dict(family="saved_version",
            name=f"version-o{offset}-r{int(retain)}-x{int(root_first)}-{timing}-{operation}",
            shape=(0,3),strides=(20,2),offset=offset,retain=retain,root_first=root_first,
            timing=timing,operation=operation,backward_refusals=2))
    for name,shape,strides,offset,accepted in (
            ("last-in-storage",(1,),(1,),3,True),
            ("one-past-storage",(1,),(1,),4,False),
            ("scalar-past-storage",(),(),4,False),
            ("tail-span-overrun",(2,),(1,),3,False),
            ("gapped-span-overrun",(2,2),(3,2),0,False),
            ("nonempty-offset-limit",(1,),(1,),1 << 28,False),
            ("nonempty-offset-over-limit",(1,),(1,),(1 << 28)+1,False),
            ("nonempty-original-high",(1,),(1,),1 << 30,False)):
        result.append(dict(family="nonempty_bounds",name=name,shape=shape,strides=strides,
            offset=offset,accepted=accepted,expected_status=0 if accepted else (2 if offset <= (1 << 28) else 3)))
    assert len(result)==188 and len({r["name"] for r in result})==188
    assert sum(r["family"]=="positive" for r in result)==148
    assert sum(r["family"]=="saved_version" for r in result)==32
    assert sum(r["family"]=="nonempty_bounds" for r in result)==8
    return result
