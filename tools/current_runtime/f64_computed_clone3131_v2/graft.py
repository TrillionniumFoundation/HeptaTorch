#!/usr/bin/env python3
"""Correct the live public F64 backward path with explicit computed-gradient provenance."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10224532,sha256='5529ce5ab07985929b78107e43d0bd2d149fe345a357e62aea0de6286ed2733e')
TARGET='f64ad_backward'
ALIAS='f64computed3131_previous_public_backward'
HELPER='f64mixed3128_linear_step'
FUNCTION=re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
PINS={'basis-public-backward.hepta':dict(bytes=7821,sha256='e8dfe13270cbc5967e92fff90f499389ce41502e3959b3778e6ad965960c01d4'),'public-backward.hepta':dict(bytes=8758,sha256='c488ddc3280b4ea1dde7dba1fdc35f2cf203f05c436081292010346fb5897161')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(name):
 b=(HERE/name).read_bytes();need(pin(b)==PINS[name],'entire frozen public backward '+name);return b.decode()
def functions(source):
 ms=list(FUNCTION.finditer(source));fs={m[1]:m[0] for m in ms};need(len(fs)==len(ms)==len(re.findall(r'^fn ',source,re.M)),'every unique whole function');return fs
def compose(parent):
 need(pin(parent)==PARENT,'whole actual failed3130 parent')
 source=parent.decode();old=functions(source);need(len(old)==3130,'complete3130 parent')
 basis=read('basis-public-backward.hepta');body=read('public-backward.hepta')
 need(old[TARGET]==basis and ALIAS not in old,'complete live public body and fresh alias')
 need(pin(old[HELPER])==dict(bytes=1194,sha256='81084abca745e11cbd6aa18bc5a81068fb2d0237275ab1fce923bb15f657fb5d'),'entire existing computed-clone helper')
 proof=json.loads((HERE/'kernel-inverse.json').read_bytes());restored=body
 for e in reversed(proof['edits']):
  need(restored.count(e['after'])==e['count'],'exact inverse public block');restored=restored.replace(e['after'],e['before'])
 need(restored==basis and pin(body)==proof['result'] and pin(basis)==proof['basis'],'complete original public body inverse')
 alias=basis.replace('fn '+TARGET+'(','fn '+ALIAS+'(',1)
 need(source.count(basis)==1,'unique public body')
 result=source.replace(basis,body,1)+alias;new=functions(result)
 need(len(new)==3131 and set(new)-set(old)=={ALIAS} and {n for n in old if old[n]!=new[n]}=={TARGET},'exactly live public replacement and original alias')
 need(result[:-len(alias)].replace(body,basis,1).encode()==parent,'whole3130 source inverse')
 frozen=('f64ad_step','f64ad_seed','f64ad_accumulate','sgd','command_argument','f64mmad2806_backward','f64mmad2806_input_backward',HELPER)
 need(all(new[n]==old[n] for n in frozen),'SGD, seed, accumulation and matmul unchanged')
 report=dict(schema='heptatorch.computed3131.public-whole-source-inverse.v2',parent=PARENT,source=pin(result),functions=3131,changed=[TARGET],added=[ALIAS],whole_parent_inverse=True,unchanged_parent_functions=3129,all_original_admission_saved_release_and_matmul_paths_preserved=True,prior_failed_image_functions=3130,prior_actual_failed_cases=15,prior_actual_gaps=456,native_executed=False,numerical_PASS=False)
 return result,report
