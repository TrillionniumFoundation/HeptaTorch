#!/usr/bin/env python3
"""Premeasurement mixed1052 graph, storage, gradient-alias and refusal fixtures."""
import itertools
import json
import math
import struct

def f64_bits(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

OPS = {
    "logsigmoid": {"wire": 65550, "graph": 71, "arguments": []},
    "softsign": {"wire": 65551, "graph": 72, "arguments": []},
    "tanhshrink": {"wire": 65552, "graph": 73, "arguments": []},
    "silu": {"wire": 65548, "graph": 69, "arguments": []},
    "leaky_relu": {"wire": 65541, "graph": 62, "arguments": [f64_bits(0.125)]},
    "softplus": {"wire": 65549, "graph": 70, "arguments": [f64_bits(0.5), f64_bits(1.0)]},
}
NAMES = tuple(OPS)
NEW = ("logsigmoid", "softsign", "tanhshrink")
WORDS = (0, 0x80000000, 1, 0x80000001, 0x3d000000, 0xbd000000,
         0x3e000000, 0xbe000000, 0x3f000000, 0xbf000000, 0x3f800000,
         0xbf800000, 0x40800000, 0xc0800000, 0x7f800000, 0xff800000,
         0x7fc01234)
SEEDS = (2.0, -0.5, 1.0, -2.0, 0.25, 4.0, -0.25)

def extent(shape, strides, offset=0):
    return max(4, offset + 1) if math.prod(shape) == 0 else offset + 1 + sum((n-1)*s for n,s in zip(shape,strides))

def geometry(name, shape, strides, seed_strides, offset=0, seed_offset=0, direct=False):
    size = math.prod(shape) if direct else extent(shape, strides, offset)
    seed_size = extent(shape, seed_strides, seed_offset)
    return dict(name=name, shape=list(shape), input_strides=list(strides), input_offset=offset,
        seed_strides=list(seed_strides), seed_offset=seed_offset, direct_leaf=direct,
        root_shape=list(shape) if direct else [size],
        root_hex=b"".join(struct.pack("<I", WORDS[i%len(WORDS)]) for i in range(size)).hex(),
        seed_root_hex=b"".join(struct.pack("<f", SEEDS[i%len(SEEDS)]) for i in range(seed_size)).hex())

GEOMETRIES = (
    geometry("dense-singleton", (2,1,3), (1,100,2), (1,100,2)),
    geometry("empty", (2,0), (1,2), (1,2), offset=1, seed_offset=1),
    geometry("direct-special17", (17,), (1,), (1,), direct=True),
    geometry("gapped-offset", (3,4), (9,2), (1,3), offset=1),
    geometry("overlap-and-zero-stride-seed", (4,3), (0,1), (0,1), offset=2),
    geometry("channels-last", (2,3,2,2), (12,1,6,3), (12,4,2,1)),
)

def chain(operations):
    steps=[]
    previous="input"
    for i, op in enumerate(operations):
        name="n%d"%i
        steps.append(dict(name=name, operation=op, inputs=[previous]))
        previous=name
    return dict(name="chain-"+"-".join(operations), steps=steps, output=previous,
                first_activation=operations[0], middle="n0")

def diamond(prefix, left, right, combine):
    return dict(name="diamond-"+"-".join((prefix,left,right,combine)),
        steps=[dict(name="n0",operation=prefix,inputs=["input"]),
               dict(name="n1",operation=left,inputs=["n0"]),
               dict(name="n2",operation=right,inputs=["n0"]),
               dict(name="n3",operation=combine,inputs=["n1","n2"])],
        output="n3", first_activation=prefix, middle="n0")

def graphs():
    rows=[chain((a,b)) for a in NAMES for b in NAMES if a!=b]
    rows += [chain(order) for order in itertools.permutations(NEW)]
    rows += [chain(("silu","logsigmoid","leaky_relu","softsign","softplus","tanhshrink")),
             chain(("tanhshrink","softplus","softsign","leaky_relu","logsigmoid","silu"))]
    branch_pairs=(("logsigmoid","softsign"),("logsigmoid","tanhshrink"),
                  ("softsign","tanhshrink"),("logsigmoid","silu"),
                  ("softsign","leaky_relu"),("tanhshrink","softplus"))
    rows += [diamond(prefix,left,right,combine) for prefix in NAMES
             for left,right in branch_pairs for combine in ("add","mul")]
    for i, op in enumerate(NAMES):
        other=NAMES[(i+1)%len(NAMES)]
        row=chain((op,other))
        row["steps"].append(dict(name="n2",operation="add",inputs=["n0","n1"]))
        row.update(name="reuse-prefix-"+op+"-"+other,output="n2")
        rows.append(row)
        rows.append(dict(name="duplicate-edge-"+op,
            steps=[dict(name="n0",operation=op,inputs=["input"]),
                   dict(name="n1",operation="add",inputs=["n0","n0"])],
            output="n1",first_activation=op,middle="n0"))
    assert len(rows)==122 and len({row["name"] for row in rows})==122
    focus=("chain-softsign-tanhshrink","chain-tanhshrink-softsign",
           "diamond-silu-softsign-tanhshrink-add","diamond-silu-softsign-tanhshrink-mul")
    return sorted(rows,key=lambda row:(focus.index(row["name"]) if row["name"] in focus else len(focus),rows.index(row)))

def cases():
    rows=[]
    def append(family, graph, geom, **extra):
        row=dict(index=len(rows),family=family,graph=graph,geometry=geom,**extra)
        rows.append(json.loads(json.dumps(row,sort_keys=True)))
    for graph in graphs():
        for geom in GEOMETRIES:
            append("matrix",graph,geom,backward_rounds=2,hold_first_gradient_aliases=True)
    for a in NAMES:
        for b in NAMES:
            for geom in GEOMETRIES[:2]:
                for target in ("root","middle","output"):
                    allowed=(a=="tanhshrink" if target=="root" else b=="tanhshrink" if target=="middle" else True)
                    append("mutation",chain((a,b)),geom,mutation_target=target,
                           expected_backward_refusal=not allowed)
    for b in NAMES:
        for geom in GEOMETRIES[:2]:
            append("mutation",chain(("tanhshrink",b)),geom,mutation_target="hidden-tanh",
                   expected_backward_refusal=True)
    for prefix in NAMES:
        for geom in GEOMETRIES[:2]:
            for target in ("root","middle","output"):
                allowed=(prefix=="tanhshrink" if target=="root" else target=="output")
                append("mutation",diamond(prefix,"softsign","tanhshrink","add"),geom,
                       mutation_target=target,expected_backward_refusal=not allowed)
    release_graphs=[chain((op,NAMES[(i+1)%len(NAMES)])) for i,op in enumerate(NAMES)]
    release_graphs += [diamond(prefix,"softsign","tanhshrink","mul") for prefix in NAMES]
    for graph in release_graphs:
        for geom in GEOMETRIES[:2]:
            for mode in ("intermediates","root","root-and-intermediates"):
                append("release",graph,geom,release_mode=mode,backward_rounds=1)
    for i,op in enumerate(NAMES):
        for geom in GEOMETRIES[:2]:
            for mode in ("allocations-then-error","mutation-then-error"):
                append("rollback",chain((op,NAMES[(i+1)%len(NAMES)])),geom,
                       rollback_mode=mode,backward_rounds=2,hold_first_gradient_aliases=True)
    counts={family:sum(row["family"]==family for row in rows)
            for family in ("matrix","mutation","release","rollback")}
    assert counts==dict(matrix=732,mutation=264,release=72,rollback=24)
    assert sum(row.get("expected_backward_refusal",False) for row in rows)==154
    assert len(rows)==1092
    return rows

def contract():
    rows=cases()
    raw=(json.dumps(rows,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    import hashlib
    return dict(schema="heptatorch.integrated-activation1052-mixed.oracle-contract.v1",
        candidate_source_sha256="6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf",
        expected_functions=1052,operators=OPS,frozen_cases=1092,
        families=dict(matrix=732,mutation=264,release=72,rollback=24),
        main_graphs=122,main_geometries=6,matrix_backward_successes=1464,
        expected_saved_version_refusals=154,expected_total_backward_attempts=2002,
        expected_total_backward_successes=1848,generated_cases_sha256=hashlib.sha256(raw).hexdigest(),
        comparison=dict(finite_relative_tolerance=2e-6,finite_absolute_tolerance=2e-7,
                        nan_class_exact=True,infinity_sign_exact=True,
                        zero_classification_both_directions_exact=True,zero_sign_exact=True,
                        metadata_exact=True,full_Owner_rollback_on_native_wire_error=True),
        unsupported_claims=dict(higher_order_AD=False,full_pytorch_rewrite_complete=False,
                                NaN_payload_identity=False,all_dtypes=False))

if __name__=="__main__":
    print(json.dumps(contract(),sort_keys=True,indent=2))
