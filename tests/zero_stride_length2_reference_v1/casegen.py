#!/usr/bin/env python3
"""Produce a fixed raw-word boundary corpus; this module never imports Torch."""
import argparse
import json
from pathlib import Path


def corpus():
    layouts = [
        dict(id="inner1", groups=1, zero_axis=4, seed="contiguous", offset=0),
        dict(id="inner8", groups=8, zero_axis=4, seed="contiguous", offset=0),
        dict(id="inner16", groups=16, zero_axis=4, seed="contiguous", offset=0),
        dict(id="inner17", groups=17, zero_axis=4, seed="contiguous", offset=0),
        dict(id="outer8", groups=8, zero_axis=3, seed="contiguous", offset=0),
        dict(id="outer17", groups=17, zero_axis=3, seed="contiguous", offset=0),
        dict(id="inner17_step2", groups=17, zero_axis=4, seed="step2", offset=0),
        dict(id="outer17_step2", groups=17, zero_axis=3, seed="step2", offset=0),
        dict(id="inner17_broadcast", groups=17, zero_axis=4, seed="broadcast", offset=0),
        dict(id="outer17_broadcast", groups=17, zero_axis=3, seed="broadcast", offset=0),
        dict(id="inner17_offset1", groups=17, zero_axis=4, seed="contiguous", offset=1),
    ]
    parameters = {
        "Half": dict(one=0x3c00, previous_one=0x3bff, next_one=0x3c01,
            maxsub=0x03ff, minnormal=0x0400, nextnormal=0x0401, maxfinite=0x7bff,
            half_ulp_one=0x1000, overflow_below=0x4800, overflow_tie=0x4c00,
            overflow_above=0x5000, infinity=0x7c00,
            nans=[0x7e00,0x7e01,0x7e55,0x7fff,0xfe00,0xfe01,0xfe55,0xffff,
                  0x7c01,0x7d55,0xfc01,0xfd55]),
        "BFloat16": dict(one=0x3f80, previous_one=0x3f7f, next_one=0x3f81,
            maxsub=0x007f, minnormal=0x0080, nextnormal=0x0081, maxfinite=0x7f7f,
            half_ulp_one=0x3b80, overflow_below=0x7a80, overflow_tie=0x7b00,
            overflow_above=0x7b80, infinity=0x7f80,
            nans=[0x7fc0,0x7fc1,0x7fe5,0x7fff,0xffc0,0xffc1,0xffe5,0xffff,
                  0x7f81,0x7fa5,0xff81,0xffa5]),
    }
    dtypes = []
    for dtype, p in parameters.items():
        positive = [("zero",0),("infinity",p["infinity"]),("one",p["one"]),
                    ("previous_one",p["previous_one"]),("next_one",p["next_one"]),
                    ("minsub",1),("maxsub",p["maxsub"]),("minnormal",p["minnormal"]),
                    ("nextnormal",p["nextnormal"]),("maxfinite",p["maxfinite"]),
                    ("half_ulp_one_below",p["half_ulp_one"]-1),
                    ("half_ulp_one",p["half_ulp_one"]),
                    ("half_ulp_one_above",p["half_ulp_one"]+1),
                    ("overflow_below",p["overflow_below"]),
                    ("overflow_tie",p["overflow_tie"]),("overflow_above",p["overflow_above"])]
        finite = [(sign+label, value | bit) for label,value in positive
                  for sign,bit in (("+",0),("-",0x8000))]
        exceptional = [("nan_"+format(w,"04x"),w) for w in p["nans"]]
        anchors = [(name,word) for name,word in finite
                   if name[1:] in ("zero","infinity","one","minsub")]
        pairs = []
        seen = set()

        def add(group, a, b):
            key = (a[1],b[1])
            if key in seen:
                raise AssertionError("duplicate boundary pair")
            seen.add(key)
            pairs.append(dict(id=f"{dtype.lower()}-{len(pairs):04d}", group=group,
                a=format(a[1],"04x"), b=format(b[1],"04x"), a_label=a[0], b_label=b[0]))

        for a in finite:
            for b in finite:
                add("finite_special_cross",a,b)
        for a in exceptional:
            for b in exceptional:
                add("two_nan_cross",a,b)
        for a in exceptional:
            for b in anchors:
                add("nan_first",a,b)
                add("nan_second",b,a)
        assert len(finite)==32 and len(exceptional)==12 and len(anchors)==8
        assert len(pairs)==1360
        dtypes.append(dict(dtype=dtype, finite_special_pool=[dict(label=n,word=f"{w:04x}") for n,w in finite],
            nan_pool=[dict(label=n,word=f"{w:04x}") for n,w in exceptional], pairs=pairs))
    return dict(schema="heptatorch.zero-stride-length2.boundary-cases.v1", rank=5,
        dtypes=dtypes, layouts=layouts, pair_count=2720, observation_count=29920,
        domain=dict(varying_zero_stride_axes=1,zero_stride_extent=2,
                    base_elements="2*groups+offset", view_elements="2*groups",
                    base_contiguous=True, seed_no_ad=True, seed_independent_of_base=True),
        original24_modified=False, exhaustive_16bit_pair_space=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(corpus(),stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")


if __name__=="__main__":
    main()
