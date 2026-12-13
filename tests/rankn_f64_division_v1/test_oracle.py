#!/usr/bin/env python3
"""Independent binary64 division review: literal boundaries and rational cells.

The third check validates the returned word's nearest-neighbour rounding cell
using exact Fractions, not either oracle's significand-rounding algorithm.
No HIA executable, compiler, Torch or host floating arithmetic runs here.
"""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
SIGN=1<<63
INF=0x7ff0000000000000
MAX=0x7fefffffffffffff
MASK=SIGN-1

# All expected outputs below are literal IEEE encodings of hand-derived results.
HAND=(
    ('one-third',0x3ff0000000000000,0x4008000000000000,0x3fd5555555555555),
    ('two-thirds',0x4000000000000000,0x4008000000000000,0x3fe5555555555555),
    ('one-tenth',0x3ff0000000000000,0x4024000000000000,0x3fb999999999999a),
    ('negative-tenth',0xbff0000000000000,0x4024000000000000,0xbfb999999999999a),
    ('one-quarter',0x3ff0000000000000,0x4010000000000000,0x3fd0000000000000),
    ('one-over-next-one',0x3ff0000000000000,0x3ff0000000000001,0x3feffffffffffffe),
    ('one-over-previous-one',0x3ff0000000000000,0x3fefffffffffffff,0x3ff0000000000001),
    ('half-minsub-tie-even-zero',0x1,0x4000000000000000,0x0),
    ('negative-half-minsub-zero-sign',0x8000000000000001,0x4000000000000000,0x8000000000000000),
    ('half-minsub-negative-denominator',0x1,0xc000000000000000,0x8000000000000000),
    ('three-halves-minsub-tie-up-even',0x3,0x4000000000000000,0x2),
    ('five-halves-minsub-tie-down-even',0x5,0x4000000000000000,0x2),
    ('seven-halves-minsub-tie-up-even',0x7,0x4000000000000000,0x4),
    ('negative-three-halves-minsub',0x8000000000000003,0x4000000000000000,0x8000000000000002),
    ('minnormal-over-two',0x0010000000000000,0x4000000000000000,0x0008000000000000),
    ('minnormal-next-over-two-tie-even',0x0010000000000001,0x4000000000000000,0x0008000000000000),
    ('minnormal-plus-three-over-two',0x0010000000000003,0x4000000000000000,0x0008000000000002),
    ('maxsub-over-two-tie-up-even',0x000fffffffffffff,0x4000000000000000,0x0008000000000000),
    ('next-maxsub-over-two-exact',0x000ffffffffffffe,0x4000000000000000,0x0007ffffffffffff),
    ('minnormal-over-next-one',0x0010000000000000,0x3ff0000000000001,0x000fffffffffffff),
    ('next-minnormal-over-next-one-exact',0x0010000000000001,0x3ff0000000000001,0x0010000000000000),
    ('minnormal-over-minsub',0x0010000000000000,0x1,0x4330000000000000),
    ('maxsub-over-minsub',0x000fffffffffffff,0x1,0x432ffffffffffffe),
    ('minsub-over-self',0x1,0x1,0x3ff0000000000000),
    ('maxfinite-over-self',MAX,MAX,0x3ff0000000000000),
    ('maxfinite-over-two',MAX,0x4000000000000000,0x7fdfffffffffffff),
    ('maxfinite-over-next-one',MAX,0x3ff0000000000001,0x7feffffffffffffd),
    ('maxfinite-over-half-overflow',MAX,0x3fe0000000000000,INF),
    ('negative-maxfinite-over-half',0xffefffffffffffff,0x3fe0000000000000,0xfff0000000000000),
    ('maxfinite-over-previous-one-exact-overflow',MAX,0x3fefffffffffffff,INF),
    ('maxfinite-over-minsub',MAX,0x1,INF),
    ('minsub-over-maxfinite',0x1,MAX,0),
    ('positive-zero-negative-one',0,0xbff0000000000000,0x8000000000000000),
    ('negative-zero-negative-one',0x8000000000000000,0xbff0000000000000,0),
    ('one-positive-zero',0x3ff0000000000000,0,INF),
    ('one-negative-zero',0x3ff0000000000000,0x8000000000000000,0xfff0000000000000),
    ('negative-one-negative-zero',0xbff0000000000000,0x8000000000000000,INF),
    ('zero-over-zero-negative-indefinite',0,0,0xfff8000000000000),
    ('negative-zero-over-zero-indefinite',0x8000000000000000,0,0xfff8000000000000),
    ('zero-over-negative-zero-indefinite',0,0x8000000000000000,0xfff8000000000000),
    ('negative-zero-over-negative-zero',0x8000000000000000,0x8000000000000000,0xfff8000000000000),
    ('infinity-over-zero',INF,0,INF),
    ('negative-infinity-over-negative-zero',0xfff0000000000000,0x8000000000000000,INF),
    ('one-over-negative-infinity',0x3ff0000000000000,0xfff0000000000000,0x8000000000000000),
    ('negative-zero-over-negative-infinity',0x8000000000000000,0xfff0000000000000,0),
    ('infinity-over-infinity',INF,INF,0xfff8000000000000),
    ('infinity-over-negative-infinity',INF,0xfff0000000000000,0xfff8000000000000),
    ('negative-infinity-over-infinity',0xfff0000000000000,INF,0xfff8000000000000),
    ('negative-infinity-over-negative-infinity',0xfff0000000000000,0xfff0000000000000,0xfff8000000000000),
    ('left-signaling-payload-quieted',0x7ff0000000000123,0x3ff0000000000000,0x7ff8000000000123),
    ('right-negative-signaling-payload',0x3ff0000000000000,0xfff0000000000123,0xfff8000000000123),
    ('left-signaling-wins-over-right-quiet',0x7ff0000000000011,0xfff8000000000022,0x7ff8000000000011),
    ('left-negative-quiet-wins-over-signaling',0xfff8000000000033,0x7ff0000000000044,0xfff8000000000033),
    ('left-signaling-max-payload',0x7ff7ffffffffffff,0xfff8000000000002,0x7fffffffffffffff),
    ('left-negative-signaling-max-payload',0xfff7ffffffffffff,0x7ff8000000000002,0xffffffffffffffff),
    ('right-nan-before-zero-rule',0,0xfff0000000000001,0xfff8000000000001),
    ('left-nan-before-zero-rule',0xfff0000000000001,0,0xfff8000000000001),
    ('right-nan-before-infinity-rule',INF,0x7ff0000000000001,0x7ff8000000000001),
    ('left-nan-before-infinity-rule',0x7ff0000000000001,INF,0x7ff8000000000001),
)


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module,raw


def magnitude_fraction(word):
    """Exact nonnegative dyadic value; no calls to either tested decoder."""
    need(0<=word<=MAX,'finite positive encoding')
    exponent=word>>52
    significand=(word&((1<<52)-1))+(1<<52 if exponent else 0)
    power=(exponent if exponent else 1)-1075
    return Fraction(significand<<power,1) if power>=0 else Fraction(significand,1<<-power)


def rounding_cell(left,right,result):
    a,b=left&MASK,right&MASK
    need(a<INF and b<INF and b!=0,'finite dyadic operands and nonzero denominator')
    need((result&SIGN)==((left^right)&SIGN),'IEEE sign survives underflow/overflow')
    exact=magnitude_fraction(a)/magnitude_fraction(b)
    word=result&MASK
    if word==INF:
        threshold=(magnitude_fraction(MAX)+Fraction(1<<1024,1))/2
        need(exact>=threshold,'overflow only at upper nearest-even boundary')
        return
    need(word<=MAX,'finite quotient is not a NaN')
    value=magnitude_fraction(word)
    if word==0:
        need(exact<=magnitude_fraction(1)/2,'zero only at/below even underflow midpoint')
        return
    previous=magnitude_fraction(word-1)
    following=magnitude_fraction(word+1) if word<MAX else Fraction(1<<1024,1)
    lower,upper=(previous+value)/2,(value+following)/2
    need(lower<=exact<=upper,'exact quotient lies in returned word nearest-neighbour cell')
    if exact==lower or exact==upper:
        need(word&1==0,'midpoint must select the even significand')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    need(__debug__,'assertions must remain enabled')
    candidate_path=HERE/'oracle.py'
    cross_path=HERE.parent/'rankn_f32_division_v1/ieee_division.py'
    value_path=REPO/'tools/current_runtime/rankn_f64_division_v1/added/rankn_f64_division_value.hepta'
    oracle,candidate_raw=load(candidate_path,'reviewed_binary64_oracle')
    other,cross_raw=load(cross_path,'independent_width8_ratio')
    hia_raw=value_path.read_bytes()
    for name,left,right,wanted in HAND:
        actual=oracle.divide(left,right)
        need(actual==wanted,(name,hex(actual),hex(wanted)))
        need(other.divide_word(left,right,8)==wanted,(name,'separate width8 oracle'))
        if (left&MASK)<INF and 0<(right&MASK)<INF:
            rounding_cell(left,right,actual)
    edge=sorted({x for row in HAND for x in row[1:3]})
    edge_pairs=0
    for left in edge:
        for right in edge:
            need(oracle.divide(left,right)==other.divide_word(left,right,8),('edge-crosscheck',hex(left),hex(right)))
            edge_pairs+=1
    rng=random.Random(0x1545166)
    random_pairs=50000
    rational_cells=0
    for i in range(random_pairs):
        left,right=rng.getrandbits(64),rng.getrandbits(64)
        actual=oracle.divide(left,right)
        need(actual==other.divide_word(left,right,8),('random-crosscheck',i,hex(left),hex(right)))
        if rational_cells<5000 and (left&MASK)<INF and 0<(right&MASK)<INF:
            rounding_cell(left,right,actual)
            rational_cells+=1
    rejected=0
    for invalid in (-1,1<<64,True,False,1.0,None):
        for left,right in ((invalid,0x3ff0000000000000),(0x3ff0000000000000,invalid)):
            try:oracle.divide(left,right)
            except ValueError:rejected+=1
            else:raise AssertionError(('invalid-word-admitted',invalid))
    need(rational_cells==5000 and rejected==12,'complete additional mathematical and input controls')
    need(candidate_path.read_bytes()==candidate_raw and cross_path.read_bytes()==cross_raw
         and value_path.read_bytes()==hia_raw,'reviewed sources remain unchanged')
    report=dict(status='PASS_F64_DIVISION_ORACLE_INDEPENDENT_REVIEW',literal_hand_cases=len(HAND),
                edge_crosscheck_pairs=edge_pairs,random_crosscheck_pairs=random_pairs,
                exact_fraction_rounding_cells=rational_cells,invalid_word_refusals=rejected,
                oracle_sha256=hashlib.sha256(candidate_raw).hexdigest(),
                width8_helper_sha256=hashlib.sha256(cross_raw).hexdigest(),
                reviewed_hia_value_sha256=hashlib.sha256(hia_raw).hexdigest(),
                reviewer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                native_executed=False,torch_executed=False,whole_native_image_qualified=False,
                full_pytorch_rewrite_complete=False)
    if args.output is not None:
        with args.output.open('x') as output:output.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
