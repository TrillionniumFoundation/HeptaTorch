#!/usr/bin/env python3
"""Opt in to a fully generated compensated AVX2-table tanh HIA source profile."""
import hashlib,importlib.util,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10233316,sha256="4885d3225ad799a300c9ae4480e7877c884cfd159909be60f8081c08090b5004")
TARGET="f64ad_precise_tanh_word"
ALIAS="f64tanh3136_previous_avx512_word"
HELPER="native_elu_fma64"
QUARTERS=["f64tanh3136_avx2_q"+str(i) for i in range(4)]
ADDED=[ALIAS]+QUARTERS
FUNCTION=re.compile(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PINS={"basis-avx512-tanh.hepta":dict(bytes=45682,sha256="cd0652edd6062262ae593ff23287f96c2ad8c376f2b71754a4b8752d7facff80"),"tanh-avx2-ha.hepta":dict(bytes=143091,sha256="c829a078bb6a74f66acfda0d6574ccb914d6679d15ded9a25b4305052a15e89b")}
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):
    if isinstance(b,str): b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(name):
    raw=(HERE/name).read_bytes();need(pin(raw)==PINS[name],"whole fixed tanh body "+name);return raw.decode()
def functions(source):
    matches=list(FUNCTION.finditer(source));result={m[1]:m[0] for m in matches}
    need(len(result)==len(matches)==len(re.findall(r"^fn ",source,re.M)),"all unique whole function envelopes")
    return result
def compose(parent):
    need(pin(parent)==PARENT,"whole exact public computed-clone3131 basis")
    source=parent.decode();before=functions(source);need(len(before)==3131,"whole3131 parent function census")
    basis=read("basis-avx512-tanh.hepta");body=read("tanh-avx2-ha.hepta")
    need(before[TARGET]==basis and not set(ADDED)&set(before),"original AVX512 word body and fresh retained alias")
    spec=importlib.util.spec_from_file_location("complete_public_tanh_table_generation",HERE/"generate.py")
    generator=importlib.util.module_from_spec(spec);spec.loader.exec_module(generator)
    need(generator.generate()==body,"every generated constant, interval and arithmetic instruction reproduced")
    generated=functions(body);need(set(generated)=={TARGET,*QUARTERS},"whole public dispatch and four complete interval functions")
    alias=basis.replace("fn "+TARGET+"(","fn "+ALIAS+"(",1)
    extra=alias+"".join(generated[n] for n in QUARTERS);replacement=generated[TARGET]
    need(source.count(basis)==1,"unique complete original public word body")
    result=source.replace(basis,replacement,1)+extra;after=functions(result)
    need(len(after)==3136 and set(after)-set(before)==set(ADDED) and {n for n in before if before[n]!=after[n]}=={TARGET},"one backend replacement, four bounded helpers and original whole alias")
    need(result[:-len(extra)].replace(replacement,basis,1).encode()==parent,"complete parent source inverse")
    report=dict(schema="heptatorch.tanh-compensated-avx2-table3136.whole-source-inverse.v2",parent=PARENT,source=pin(result),functions=3136,changed=[TARGET],added=ADDED,whole_parent_inverse=True,unchanged_parent_functions=3130,arithmetic_profile="public-glibc-2.39-avx2-table-degree10-compensated-low-constant-v1",intervals=60,all_input_independent_coefficients_from_complete_public_table=True,original_AVX512_body_preserved=True,default_canonical3128_unchanged=True,all_autograd_SGD_seed_saved_release_paths_unchanged=True,MKL_full_domain_equivalence_claimed=False,native_executed=False,numerical_PASS=False)
    return result,report
