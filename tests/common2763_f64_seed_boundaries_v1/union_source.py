"""Complete union source census, all-byte inverse and explicit unchanged direct-owner contract."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PACKAGE=ROOT/"tools/current_runtime/common2712_clone_union_v1"
SOURCE="3adb0043d0a77b380db8ba6db16cf1b0040e19b97a50ec9d0abfae3eb44e90ce"
PARENT="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
LAYOUT="450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8"
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(path.read_bytes()==raw,"whole union dependency unchanged on import")
    return value
def inventory():
    lock=json.loads((HERE/"inputs-lock.json").read_bytes());origin=lock["union_inventory_origin"]
    raw=(ROOT/origin["path"]).read_bytes();need(identity(raw)==origin["identity"],"whole actual source-only producer inventory")
    evidence=json.loads(raw);prefix=origin["repository_prefix"]
    rows={p[len(prefix):]:pin for p,pin in evidence["inputs"].items() if p.startswith(prefix)}
    outside={p:pin for p,pin in evidence["inputs"].items() if not p.startswith(prefix)}
    need(rows==lock["union_sources"] and len(rows)==27 and outside==origin["parent_inputs"],
         "all27 complete union producers and only the fixed original parent")
    need(evidence["source"]["sha256"]==SOURCE and evidence["parent"]["sha256"]==PARENT,
         "source inventory is not numerical qualification")
    return lock,rows
def source_paths():
    lock,rows=inventory();paths=[]
    for relative,pin in rows.items():
        path=ROOT/relative;need(path.is_file() and not path.is_symlink() and identity(path.read_bytes())==pin,
             "whole fixed union source: "+relative);paths.append(path)
    paths.extend([PACKAGE/"build.py",ROOT/lock["union_inventory_origin"]["path"],HERE/"union_source.py"])
    return sorted(set(paths))
def prove(current_path,parent_path,layout_path):
    lock,expected_inputs=inventory();before={str(p):identity(p.read_bytes()) for p in source_paths()}
    raw=Path(current_path).read_bytes();parent=Path(parent_path).read_bytes();layout=Path(layout_path).read_bytes()
    need(identity(raw)["sha256"]==SOURCE and identity(parent)["sha256"]==PARENT
         and identity(layout)["sha256"]==LAYOUT,"all three complete physical source identities")
    composer=load(PACKAGE/"compose.py","joint_fresh_complete_composer")
    fresh,report=composer.compose(parent_path,PARENT)
    need(fresh==raw,"every current compiler-source byte equals fresh complete three-component composition")
    actual_inputs={}
    for path,pin in report["inputs"].items():
        p=Path(path).resolve()
        if p==Path(parent_path).resolve():need(pin==identity(parent),"actual runtime parent identity")
        else:
            need(p.is_relative_to(ROOT),"every actual union producer is in the frozen checkout")
            actual_inputs[str(p.relative_to(ROOT))]=pin
    need(actual_inputs==expected_inputs,"no implicit unbound union source dependency")
    old,now=composer.functions(parent),composer.functions(raw)
    declared=report["disjoint_union"];additions=declared["added_functions"];changes=declared["changed_functions"]
    need(len(changes)==23 and len(additions)==51 and len(now)==2763,
         "entire explicit changed and added function population")
    suffix=b''.join(now[n] for n in additions);need(raw.endswith(suffix),"whole ordered union addition suffix")
    inverse=raw[:-len(suffix)]
    for name in reversed(changes):
        need(inverse.count(now[name])==1,"one complete original union replacement")
        inverse=inverse.replace(now[name],old[name],1)
    need(inverse==parent,"all union bytes, separators and functions restore actual2712")
    layout_composer=load(ROOT/"tools/current_runtime/f64_leaf_seed_layout_v1/compose.py","joint_independent_layout_component")
    fresh_layout,layout_report=layout_composer.compose(parent_path,PARENT)
    need(fresh_layout==layout and layout_composer.inverse(layout)==parent,
         "entire independently cold-built2713 equals the unchanged actual union layout component")
    lay=composer.functions(layout)
    model_lock=json.loads((ROOT/"tests/common2699_f64_factory_successor_v1/source-lock.json").read_bytes())
    contract={};changed=[]
    aliases={"f64ad_backward":"f64clone_previous_f64ad_backward",
             "tensor_row_release":"f64clone_previous_tensor_row_release",
             "graph_collect_since":"typedclone2696_previous_graph_collect_since"}
    for name in model_lock["complete_HIA_model_function_pins"]:
        if name=="f64ad_seed":
            need(now[name]==lay[name],"exact whole independently admitted2713 seed wrapper")
            contract[name]=dict(kind="exact2713_layout_component",body=identity(now[name]))
            changed.append(name)
        elif name in aliases:
            alias=aliases[name];restored=now[alias].replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)
            need(restored==old[name]==lay[name],"complete declaration-only original model body: "+name)
            contract[name]=dict(kind="declared_whole_original_alias_inverse",alias=alias,
                original=identity(old[name]),current=identity(now[name]),alias_body=identity(now[alias]))
            changed.append(name)
        else:
            need(now[name]==old[name]==lay[name],"whole unaffected original direct-model function: "+name)
            contract[name]=dict(kind="unchanged_complete_original_function",body=identity(now[name]))
    need(len(contract)==20 and set(changed)==set(aliases)|{"f64ad_seed"},"exact four explicit model boundaries")
    old_call=b'"function":"tensor_row_release"';new_call=b'"function":"typedclone2696_collector_dispatch"'
    need(now['graph_collect_since'].count(new_call)==2
         and now['graph_collect_since'].replace(new_call,old_call)==old['graph_collect_since'],
         "all original collector bytes except both explicit current-release dispatch sites")
    need(sorted(n for n,b in now.items() if b'"function":"f64ad_seed"' in b)==['f64clone_previous_f64ad_backward'],
         "only the entire original backward fallback calls the actual layout seed")
    for name,pin in lock["complete_capacity_source_bodies"].items():
        # The existing source lock includes complete inter-function separators;
        # compare the whole inherited source body using that same delimiter.
        import re
        bodies={m.group(1):m.group(0).encode() for m in re.finditer(
            r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)',raw.decode(),re.M|re.S)}
        need(identity(bodies[name])==pin,"whole original capacity semantics: "+name)
    need(Path(current_path).read_bytes()==raw and Path(parent_path).read_bytes()==parent
         and Path(layout_path).read_bytes()==layout
         and {str(p):identity(p.read_bytes()) for p in source_paths()}==before,
         "every source and complete producer unchanged before and after")
    return dict(status="PASS_COMPLETE_JOINT_SOURCE_INVERSE_AND_EXPLICIT_DIRECT_MODEL_BOUNDARIES",
        actual_source=identity(raw),whole_parent_inverse=identity(parent),exact_layout_component=identity(layout),
        all_seven_builds_required_separately=True,fresh_union_source_admission=report,
        fresh_layout_source_admission=layout_report,full_model_function_contract=contract,
        unchanged_model_functions=16,explicit_model_boundaries=sorted(changed),
        old_numeric_or_lifetime_predicates_modified=False,nonleaf_or_clone_qualification_transferred=False)
