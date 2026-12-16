"""Bind every cold native product and the complete inverse of the clone module."""
import importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
COLD_SHA="f617f8d99dd230cc7bb120cf19529cf57ad4f1994fa323359fe806efffc26cb4"

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

def bind(report,binary,source_sha256,parent_source,expected_parent_sha256):
    compose=module(ROOT/"tools/current_runtime/rankn_clone_autograd_v1/compose.py","clone_bound_composer")
    cold_path=ROOT/"tests/f64_trunc_profile_v1/cold_build.py"
    compose.need(compose.sha(compose.read(cold_path))==COLD_SHA,"unchanged complete cold native binder")
    cold=module(cold_path,"clone_complete_cold_build")
    standalone,admission=compose.compose(parent_source,expected_parent_sha256)
    compose.need(compose.inverse(standalone,expected_parent_sha256)==compose.read(parent_source),
                 "complete clone module inverse to actual supplied parent")
    expected=compose.functions(standalone)
    _,_,_,wrappers=compose.components()
    allowed_profiles={"rankn_f64_unary_value":"f64_trunc_profile_previous_rankn_value",
                      "opt_in_round_f64_word":"f64_trunc_profile_previous_legacy_word"}
    located={}
    def admit(runtime):
        funcs=compose.functions(runtime)
        # Every inherited whole body remains exact. Subsequent dispatchers or
        # the explicit F64 profile may retain a complete body under its alias.
        for name,body in expected.items():
            if funcs.get(name)==body:
                located[name]=name;continue
            if name=="command":
                candidates=[n for n,b in funcs.items() if compose.renamed(b,n,"command")==body]
                compose.need(len(candidates)==1,"one complete retained clone dispatcher")
                located[name]=candidates[0];continue
            alias=allowed_profiles.get(name)
            compose.need(alias is not None and alias in funcs
                         and compose.renamed(funcs[alias],alias,name)==body,
                         "whole original function unchanged or explicitly aliased: "+name)
            located[name]=alias
        compose.need(set(expected)<=set(funcs),"every expected cumulative symbol present")
        for name in wrappers:
            compose.need(name=="command" or funcs[name]==expected[name],"complete strict clone wrapper")
        if runtime==standalone:
            compose.need(compose.inverse(runtime,expected_parent_sha256)==compose.read(parent_source),
                         "executed standalone bytes invert completely")
    bound=cold.bind(report,binary,source_sha256,admit)
    bound.update(clone_source_admission=admission,complete_parent_inverse=True,
        later_composition_aliases={name:target for name,target in located.items() if name!=target},
        standalone_source_sha256=compose.sha(standalone),all_expected_function_bodies_bound=len(expected))
    return bound
