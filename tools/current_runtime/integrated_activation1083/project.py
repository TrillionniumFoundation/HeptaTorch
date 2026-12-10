#!/usr/bin/env python3
"""Compose exact GLU, SELU, view-refresh and metadata-inspection source layers on frozen1063."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path,PurePosixPath
import re
import stat
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
BASE_PROJECT="a7493178b36970c88b364b29959b45c8d52471a0d656e963a71e868e7b2a6cbb"
BASE_CONTRACT="7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_DIRECTORY="integrated_activation1063"
PARENT_BUILD="fcf574e225ebd68d3e15b9d640f44c0b12e50188aa7f5e2412216a2575fba914"
FUNCTIONS=1083
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LOCAL=("project.py","source_controls.py","seal.py","build_pair.py","build-driver-derivation.json",
       "qualify_mish.py","read_mish_record.py","qualification-derivation.json")
BUILD_REPLACEMENTS=[
 ["integrated_activation1063_cold_projection","integrated_activation1083_cold_projection"],
 ["integrated_activation1063_original_build_admission","integrated_activation1083_original_build_admission"],
 ["heptatorch.integrated-activation1063.two-cold.v1","heptatorch.integrated-activation1083.two-cold.v1"],
]
MISH_DRIVER_DERIVATIONS={
 "qualify_mish.py": {
  "sha": "a995e5fd53d4b56577f75d36692030e67dd487a85c910bcec0eaf4b753ddf34c",
  "replacements": [
   [
    "profile[\"functions\"] == 1063",
    "profile[\"functions\"] == 1083"
   ],
   [
    "\"actual1063 image, both complete cold builds and whole original800 inverse\"",
    "\"actual1083 image, both complete cold builds and whole original800 inverse\""
   ],
   [
    "cases=2632, functions=1063)",
    "cases=2632, functions=1083)"
   ],
   [
    "\"heptatorch.integrated1063-mish-cpu-f32.strict-main-matrix.v1\"",
    "\"heptatorch.integrated1083-mish-cpu-f32.strict-main-matrix.v1\""
   ],
   [
    "functions=1063,cases=2632",
    "functions=1083,cases=2632"
   ]
  ]
 },
 "read_mish_record.py": {
  "sha": "f88f9c5c6c57a4e3d32d66bc6245af676d6d6478e7400032b8b8d34476afafb0",
  "replacements": [
   [
    "report[\"functions\"] == 1063",
    "report[\"functions\"] == 1083"
   ],
   [
    "profile[\"functions\"] == 1063",
    "profile[\"functions\"] == 1083"
   ],
   [
    "\"heptatorch.integrated1063-mish-cpu-f32.readback.v1\"",
    "\"heptatorch.integrated1083-mish-cpu-f32.readback.v1\""
   ]
  ]
 }
}
COMPONENTS={
 "glu":dict(directory="glu_f32",project="016bd8a10c2392d95cc98236e1b24d658dd70e54fb84a8e9c4c04701609cc815",
            contract="08dd78f8e49c495ec0e3a6860dbf0f28e59f6c1ded91a637ea7cefbae2c3cb4b",
            source="558b438c2e0aded35b5ceb958ed9be39644b9c7294eaf6f5c5f1c4e2761c6671",functions=1077),
 "selu":dict(directory="selu_f32",project="28473d44475d74815dbe69427e33474dfeeb02bad4692c64d6a56dcc6f65832f",
             contract="ccc440db542394c5bb24adca414da9cc294217af86cfed7e02e846ddc4f6390c",
             source="a1322e070e228405cce6cacc4fa09e282c8d44a6aedb0514a32d5aae9581641b",functions=1069),
 "metadata":dict(directory="integrated_activation1063_inspect",project="3a9bbaf4f3a2ef00f9168a7a6fc428212541564a76bde324e125df760e3006b7",
                contract="834fd9fd987899a28877d6eb35ab70509bdcc68573a98386ec9afa92484fff7d",source="03af83cff6360aa4cca583ede14b020eb9e3c202f7e72023f32335d94854efa9",functions=1063),
 "refresh":dict(directory="integrated_activation1063_refresh",project="66f32b081b5664beca1566589b4aa35cc955dbae3ca466c2762799189896e45a",
                contract="924adead204cccf76a041dff96f111bb6f1074f43a444e65fc278de5c73d0772",source="7fbba880c187ab1f728eec7460583c7b41f0032da7d9b6c7ce144434ebb8df6a",functions=1063),
}
REFRESH_CHANGED={"native_f32_silu","native_f32_hard_sigmoid_swish","native_f32_softplus",
 "native_parameterized_leaky_relu","native_parameterized_elu","native_parameterized_hardtanh",
 "native_parameterized_threshold","native_f32_shrink","softmax"}
_MODULES={}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical single-link complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row:(row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "input unchanged during complete read")
    need(expected is None or sha(raw) == expected, "entire source SHA256: " + str(path))
    return raw

def module(path, digest, name):
    raw = read(path, digest)
    key = (str(path), digest, name)
    if key in _MODULES:
        return _MODULES[key]
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    _MODULES[key] = value
    return value

def bodies(raw, aggregate=True):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]", raw))
    need(matches and raw[:matches[0].start()] == (ENVELOPE if aggregate else b""),
         "complete expected source envelope")
    result = {}
    for index, item in enumerate(matches):
        name = item[1].decode()
        value = raw[item.start():matches[index+1].start() if index+1 < len(matches) else len(raw)]
        need(name not in result and value.endswith(b"end\n"), "unique complete HIA function")
        result[name] = value
    return result

def calls(raw):
    return set(name.decode() for name in re.findall(rb'["]function["]:["]([^"]+)["]', raw))

def replace(raw, before, after):
    need(before and before != after and raw.count(before) == 1, "one complete declared source site")
    return raw.replace(before, after, 1)

def component(kind):
    spec=COMPONENTS[kind];directory=RUNTIME/spec["directory"]
    need(all(re.fullmatch("[0-9a-f]{64}",spec[k]) for k in ("project","contract","source")),
         "complete frozen component identities before any source use")
    read(directory/"source-contract.json",spec["contract"])
    value=module(directory/"project.py",spec["project"],"integrated1083_component_"+kind)
    project_pin=value.PARENT_PROJECT if kind in ("refresh","metadata") else value.BASE_PROJECT
    contract_pin=value.PARENT_CONTRACT if kind in ("refresh","metadata") else value.BASE_CONTRACT
    need(value.PARENT==PARENT and project_pin==BASE_PROJECT and contract_pin==BASE_CONTRACT,
         "all four independent components use the same exact frozen1063 parent")
    return value


def base():
    path=RUNTIME/PARENT_DIRECTORY/"project.py"
    read(path.with_name("source-contract.json"),BASE_CONTRACT)
    return module(path,BASE_PROJECT,"integrated1083_original1063")


def parent_module():return base()
def function_count():return FUNCTIONS
def functions(raw):return bodies(raw)
def source_sha256():return contract()["candidate_source_sha256"]
def glu_component():return component("glu")
def selu_component():return component("selu")
def refresh_component():return component("refresh")
def metadata_component():return component("metadata")
def mish_component():return base().mish_component()


def declared_sets():
    glu,selu=component("glu"),component("selu")
    need(not(glu.ADDED&selu.ADDED),"disjoint added native domains")
    added=glu.ADDED|selu.ADDED
    changed=glu.CHANGED|selu.CHANGED|REFRESH_CHANGED|{"inspect_command"}
    need(len(added)==20 and len(changed)==17 and not(REFRESH_CHANGED&(glu.CHANGED|selu.CHANGED)),
         "exact twenty additions and seventeen declared changed parent bodies")
    return changed,added


def contract():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),
         "fixed unoptimized CPython3.12 source driver")
    value=json.loads(read(HERE/"source-contract.json"));changed,added=declared_sets()
    need(value["schema"]=="heptatorch.integrated-activation1083.source-contract.v1"
         and value["parent_source_sha256"]==PARENT and value["parent_functions"]==1063
         and value["functions"]==value["candidate_functions"]==FUNCTIONS
         and value["source_sha256"]==value["candidate_source_sha256"]
         and value["parent_project_sha256"]==BASE_PROJECT
         and value["parent_contract_sha256"]==BASE_CONTRACT
         and value["components"]==COMPONENTS
         and value["changed_functions"]==sorted(changed)
         and value["added_functions"]==sorted(added)
         and value["operations"]==[dict(command=3,wire=65554,graph=75),dict(command=3,wire=65555,graph=76)]
         and set(value["local_inputs"])==set(LOCAL),
         "complete fixed four-component actual1083 source contract")
    return value


def verify_build_driver(watched):
    original_path=RUNTIME/PARENT_DIRECTORY/"build_pair.py"
    original=read(original_path,PARENT_BUILD);watched[original_path]=original
    actual=watched[HERE/"build_pair.py"];record=json.loads(watched[HERE/"build-driver-derivation.json"])
    expected=original
    for before,after in BUILD_REPLACEMENTS:expected=replace(expected,before.encode(),after.encode())
    need(actual==expected and record["original_sha256"]==sha(original)
         and record["derived_sha256"]==sha(actual)
         and record["replacements"]==[dict(before=x,after=y) for x,y in BUILD_REPLACEMENTS],
         "whole unchanged parent cold driver with three identity labels")
    inverse=actual
    for before,after in reversed(BUILD_REPLACEMENTS):inverse=replace(inverse,after.encode(),before.encode())
    need(inverse==original,"whole original cold driver byte inverse")



def verify_mish_drivers(watched):
    record=json.loads(watched[HERE/"qualification-derivation.json"])
    need(record["schema"]=="heptatorch.integrated1083.mish-qualification-complete-derivation.v1"
         and record["parent_directory"]==PARENT_DIRECTORY
         and record["whole_original_byte_inverse"] is True
         and record["original_cases_and_numeric_predicates_unchanged"] is True
         and record["numerical_qualification_transferred"] is False,
         "complete exact original Mish numerical and physical reader derivation")
    rows={row["name"]:row for row in record["files"]}
    need(len(rows)==len(record["files"])==2 and set(rows)==set(MISH_DRIVER_DERIVATIONS),
         "one complete producer and one complete pure reader")
    for name,spec in MISH_DRIVER_DERIVATIONS.items():
        path=RUNTIME/PARENT_DIRECTORY/name
        original=read(path,spec["sha"]);watched[path]=original
        actual=watched[HERE/name];expected=original
        for before,after in spec["replacements"]:
            expected=replace(expected,before.encode(),after.encode())
        row=rows[name]
        need(actual==expected and row["original_sha256"]==sha(original)
             and row["derived_sha256"]==sha(actual)
             and row["replacements"]==[dict(before=x,after=y,count=1) for x,y in spec["replacements"]],
             "all numeric, metadata, ownership, lifecycle, resource and reader predicates unchanged")
        inverse=actual
        for before,after in reversed(spec["replacements"]):
            inverse=replace(inverse,after.encode(),before.encode())
        need(inverse==original,"whole original qualified1063 Mish gate byte inverse")

def verify_inputs(repository=ROOT):
    need(repository==ROOT,"one actual repository")
    value=contract();watched={}
    for kind in ("refresh","metadata","glu","selu"):
        m=component(kind)
        for path,raw in m.verify_inputs().items():
            need(path not in watched or watched[path]==raw,"one complete byte identity across component source closures")
            watched[path]=raw
        spec=COMPONENTS[kind]
        for name,digest in (("project.py",spec["project"]),("source-contract.json",spec["contract"])):
            path=RUNTIME/spec["directory"]/name;raw=read(path,digest)
            need(path not in watched or watched[path]==raw,"component source and contract identities agree")
            watched[path]=raw
    for name,digest in value["local_inputs"].items():
        relative=PurePosixPath(name)
        need(str(relative)==name and not relative.is_absolute() and not {"",".",".."}&set(relative.parts)
             and "\\" not in name,"canonical local source role")
        path=HERE/name;watched[path]=read(path,digest)
    watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
    verify_build_driver(watched)
    verify_mish_drivers(watched)
    return watched


def selu_hooks():
    glu,selu=component("glu"),component("selu")
    need(len(glu.HOOKS)==len(selu.HOOKS)==3,"all three shared AD membership hooks")
    result=[]
    for grow,srow in zip(glu.HOOKS,selu.HOOKS):
        gn,gb,go,ge=grow;sn,sb,so,se=srow
        need((gn,gb,go)==(sn,sb,so),"same exact original hook and graph variable")
        prior=glu.addition(go,ge)
        need(prior.endswith(ge),"whole original GLU predicate prefix")
        own=selu.addition(so,se)
        changed=replace(own,b"bool.or(mish_or_previous,selu_selected)",
                            b"bool.or(glu_or_previous,selu_selected)")
        result.append((sn,ge,changed,prior[:-len(ge)],own,sb))
    return result


def selu_extra_hooks():
    glu,selu=component("glu"),component("selu");result=[]
    for name,before,after in selu.EXTRA_HOOKS:
        if name=="scalar_previous_incoming_mark_preserve_targets":
            need(len(glu.EXTRA_HOOKS)==1 and glu.EXTRA_HOOKS[0][:2]==(name,before),
                 "one exact shared gradient preservation hook")
            gafter=glu.EXTRA_HOOKS[0][2]
            original=b"  v63:bool = bool.or(mish_preserve_previous,mish_preserve_selected)\n"
            ending=b"  v63:bool = bool.or(glu_preserve_previous,glu_preserve_selected)\n"
            need(before==original and gafter.endswith(ending),"original GLU preservation result")
            changed=replace(after,b"bool.or(mish_preserve_previous,mish_preserve_selected)",
                                  b"bool.or(glu_preserve_previous,glu_preserve_selected)")
            result.append((name,ending,changed,gafter[:-len(ending)],after,before))
        else:
            need(name=="to_original_incoming_describe","one SELU-only same-shape ELU layout hook")
            result.append((name,before,after,b"",after,before))
    return result


def append_selu_layer(source):
    selu=component("selu");old=bodies(source);changes={}
    for name,renamed in selu.RENAMED.items():
        need(renamed not in old,"unused final SELU dispatch aliases")
        changes[name]=replace(old[name],("fn "+name+"(").encode(),("fn "+renamed+"(").encode())
    for name,before,after,_,_,_ in selu_hooks():
        changes[name]=replace(old[name],before,after)
    for name,before,after,_,_,_ in selu_extra_hooks():
        changes[name]=replace(changes.get(name,old[name]),before,after)
    for name,after in changes.items():source=replace(source,old[name],after)
    return source+selu.kernel_bytes()


def remove_selu_layer(candidate):
    selu=component("selu");kernels=selu.kernel_bytes()
    need(candidate.endswith(kernels),"entire byte-identical SELU native kernel suffix")
    source=candidate[:-len(kernels)]
    for name,renamed in selu.RENAMED.items():
        body=bodies(source)[renamed]
        source=replace(source,body,replace(body,("fn "+renamed+"(").encode(),("fn "+name+"(").encode()))
    for name,before,after,_,_,_ in reversed(selu_extra_hooks()):
        body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
    for name,before,after,_,_,_ in reversed(selu_hooks()):
        body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
    return source


def remove_glu_layer(source):
    glu=component("glu");kernels=glu.kernel_bytes()
    need(source.endswith(kernels),"entire GLU native suffix restored after removing SELU")
    source=source[:-len(kernels)]
    for name,renamed in glu.RENAMED.items():
        body=bodies(source)[renamed]
        source=replace(source,body,replace(body,("fn "+renamed+"(").encode(),("fn "+name+"(").encode()))
    for name,before,after in reversed(glu.EXTRA_HOOKS):
        body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
    for name,before,operation,ending in reversed(glu.HOOKS):
        body=bodies(source)[name];source=replace(source,body,replace(body,glu.addition(operation,ending),before))
    return source



def apply_metadata_layer(source):
    m=component("metadata");explicit=m.forward_bodies();rows=bodies(source)
    need(set(explicit)==set(m.CHANGED)=={"inspect_command"} and not m.ADDED,
         "one exact metadata lookup correction and no new function")
    patches=m.patches();need(len(patches)==1,"one complete metadata function splice")
    for row in patches:
        name=row["function"];before=rows[name];after=explicit[name]
        need(sha(before)==row["parent_sha256"] and sha(after)==row["derived_sha256"],
             "whole original and corrected inspection function identities")
        inverse=after
        for edit in reversed(row["edits"]):
            need(edit["count"]==1,"one explicit metadata source site")
            inverse=replace(inverse,edit["after"].encode(),edit["before"].encode())
        need(inverse==before,"all old metadata bytes restored from actual corrected body")
        source=replace(source,before,after)
    return source


def remove_metadata_layer(source):
    m=component("metadata");explicit=m.forward_bodies();rows=bodies(source)
    for row in m.patches():
        name=row["function"];after=rows[name]
        need(after==explicit[name] and sha(after)==row["derived_sha256"],
             "complete corrected actual metadata body")
        before=after
        for edit in reversed(row["edits"]):
            need(edit["count"]==1,"one explicit reversed metadata source site")
            before=replace(before,edit["after"].encode(),edit["before"].encode())
        need(sha(before)==row["parent_sha256"],"whole original metadata function inverse")
        source=replace(source,after,before)
    return source

def standalone_sources(parent):
    need(sha(parent)==PARENT,"whole fixed1063 parent source")
    result={}
    for kind in ("refresh","metadata","glu","selu"):
        m=component(kind);candidate=m.apply_extension(parent)
        need(sha(candidate)==COMPONENTS[kind]["source"]
             and len(bodies(candidate))==COMPONENTS[kind]["functions"]
             and m.recover_parent(candidate)==parent,"entire original component forward/inverse source")
        result[kind]=candidate
    return result


def construct(parent,kernels=None):
    need(sha(parent)==PARENT,"whole fixed1063 source")
    glu,selu=component("glu"),component("selu")
    if kernels is not None:need(kernels==glu.kernel_bytes()+selu.kernel_bytes(),"all complete fixed numerical kernels")
    sources=standalone_sources(parent);old=bodies(parent)
    refreshed=bodies(sources["refresh"])
    need(len(old)==len(refreshed)==1063 and old.keys()==refreshed.keys()
         and {n for n in old if old[n]!=refreshed[n]}==REFRESH_CHANGED,
         "exact nine refresh function bodies and no additions")
    source=sources["glu"]
    for name in sorted(REFRESH_CHANGED):
        source=replace(source,old[name],refreshed[name])
    need(remove_glu_layer(source)==sources["refresh"],
         "actual refreshed GLU source restores entire independently sealed refresh candidate")
    source=apply_metadata_layer(source)
    source=append_selu_layer(source);actual=bodies(source);changed,added=declared_sets()
    need(len(actual)==FUNCTIONS and actual.keys()==old.keys()|added
         and {n for n in old if actual[n]!=old[n]}==changed,"all1083 functions and exactly declared changes")
    for kind in ("glu","selu"):
        m=component(kind);component_rows=bodies(sources[kind])
        for name in m.ADDED-set(m.RENAMED.values()):
            need(actual[name]==component_rows[name],"all numerical and layout helper bodies unchanged: "+name)
    need(actual["selu_previous_apply_node"]==
         replace(bodies(sources["glu"])["partial_apply_node"],b"fn partial_apply_node(",
                 b"fn selu_previous_apply_node("),"complete GLU dispatch preserved in SELU previous alias")
    need(actual["glu_previous_apply_node"]==
         replace(old["partial_apply_node"],b"fn partial_apply_node(",b"fn glu_previous_apply_node("),
         "complete original Mish backward dispatch preserved")
    need(calls(source)-actual.keys()==calls(parent)-old.keys()
         and all(calls(actual[n])<=actual.keys() for n in added),"unchanged external calls and all new calls native")
    return source


def recover_refresh(candidate):
    source=remove_metadata_layer(remove_glu_layer(remove_selu_layer(candidate)))
    need(sha(source)==COMPONENTS["refresh"]["source"] and len(bodies(source))==1063,
         "all actual native bytes restore the complete sealed refresh source")
    return source


def recover_parent(candidate):
    refreshed=recover_refresh(candidate);parent=component("refresh").recover_parent(refreshed)
    need(sha(parent)==PARENT and construct(parent)==candidate,
         "complete four-layer inverse and independent full forward reconstruction")
    return parent


def apply_extension(parent):
    source=construct(parent)
    need(sha(source)==contract()["candidate_source_sha256"],"complete sealed actual1083 source")
    return source


def verify_parent(parent,candidate):
    need(candidate==apply_extension(parent) and recover_parent(candidate)==parent,
         "complete forward and inverse of all four actual source layers")
    old,actual=bodies(parent),bodies(candidate);changed,added=declared_sets()
    sources=standalone_sources(parent)
    return dict(schema="heptatorch.integrated-activation1083.source-proof.v1",status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT,source_sha256=sha(candidate),functions=FUNCTIONS,parent_functions=1063,
        changed_functions=sorted(changed),added_functions=sorted(added),
        original_functions_unchanged=sum(old[n]==actual[n] for n in old),
        changed_original_function_sha256={n:sha(old[n]) for n in sorted(changed)},
        independent_components={k:dict(source_sha256=sha(v),functions=len(bodies(v)),
            source_contract_sha256=COMPONENTS[k]["contract"],complete1063_inverse=True)
            for k,v in sources.items()},
        complete_parent_byte_inverse=True,complete_refresh_source_recovered=True,
        complete_metadata_inspection_byte_inverse=True,
        numeric_and_layout_helpers_byte_identical=True,explicit_glu_selu_previous_dispatch_chain=True,
        source_contract_sha256=sha(read(HERE/"source-contract.json")),
        native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858)==FIXED858,"complete fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
    need(inherited["complete_source_inverse_chain_verified"],"complete inherited fixed858-to1063 proof")
    proof=verify_parent(parent,candidate)
    proof.update(inherited1063_source_proof=inherited,complete_source_inverse_chain_verified=True)
    return proof


def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physically bound actual source")
    parent=recover_parent(candidate);proof=verify_parent(parent,candidate)
    original,inherited=base().verify_source(parent,bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"]==PARENT,"whole original1063 to original800 source chain")
    for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete sources unchanged")
    proof.update(inherited1063_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(original),historical_native_PASS_transferred=False)
    return original,proof


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,required=True,type=Path)
    args=parser.parse_args();watched=verify_inputs()
    parent=read(args.parent_source.resolve(strict=True),PARENT)
    fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
    candidate=apply_extension(parent);proof=verify_complete(fixed,candidate)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
        "--runtime",str(args.output/"aggregate.hepta"),"--name","integrated-activation1083",
        "--prefix","activation1083","--output",str(args.output/"source")],check=True)
    need(all(read(path)==raw for path,raw in watched.items()),"all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)

if __name__=="__main__":main()
