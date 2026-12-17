"""Whole final dispatch inverse and the unchanged complete2763 direct-owner source contract."""
import hashlib,importlib.util,json,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PACKAGE=ROOT/"tools/current_runtime/common2712_clone_union_v2"
SOURCE="d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
INTERMEDIATE="3adb0043d0a77b380db8ba6db16cf1b0040e19b97a50ec9d0abfae3eb44e90ce"
PARENT="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
ORIGINAL=ROOT/"tests/common2763_f64_seed_boundaries_v1/union_source.py"
ORIGINAL_SHA="503f37dc0f36e6dc40e338e9d1d5fabafe02ad99f0c5782b947b955a368f612e"
ALIAS="f64clone_dispatch_previous_command_argument"
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(path.read_bytes()==raw,"whole final source dependency unchanged")
    return value
def inventory():
    lock=json.loads((HERE/"inputs-lock.json").read_bytes())
    for name in ("compose.py","build.py","source-lock.json"):
        path=PACKAGE/name
        need(path.is_file() and not path.is_symlink()
             and identity(path.read_bytes())==lock["fixed_sources"][str(path.relative_to(ROOT))],
             "whole final composer and declared input lock")
    composer=load(PACKAGE/"compose.py","final_declared_complete_source_inventory")
    paths=composer.source_paths()
    need(len(set(paths))==len(paths),"unique complete actual final source declarations")
    rows={}
    for path in paths:
        path=Path(path)
        need(path.is_relative_to(ROOT) and path.is_file() and not path.is_symlink(),
             "ordinary complete producer inside the frozen checkout")
        relative=str(path.relative_to(ROOT));pin=identity(path.read_bytes())
        need(pin==lock["fixed_sources"][relative],"whole declared final producer: "+relative)
        rows[relative]=pin
    need(rows==lock["final_union_sources"],"every complete final producer and no implicit source")
    production=json.loads((PACKAGE/"source-lock.json").read_bytes())
    need(production["source"]["sha256"]==SOURCE and production["parent"]["sha256"]==PARENT,
         "fixed final source with unchanged true composer parent")
    return lock,rows
def original():
    need(identity(ORIGINAL.read_bytes())["sha256"]==ORIGINAL_SHA,"entire frozen2763 source-only model adapter")
    return load(ORIGINAL,"final_complete_original2763_source_adapter")
def source_paths():
    lock,rows=inventory();paths=original().source_paths()
    paths.extend(ROOT/relative for relative in rows)
    paths.extend([ORIGINAL,HERE/"union_source.py"])
    return sorted(set(paths))
def derive_intermediate_reader():
    raw=ORIGINAL.read_bytes();need(identity(raw)["sha256"]==ORIGINAL_SHA,"complete old source-only reader")
    edits=[
      ('def prove(current_path,parent_path,layout_path):','def prove(complete_source_bytes,parent_path,layout_path):',1),
      ('raw=Path(current_path).read_bytes();parent=Path(parent_path).read_bytes();layout=Path(layout_path).read_bytes()',
       'raw=complete_source_bytes;parent=Path(parent_path).read_bytes();layout=Path(layout_path).read_bytes()',1),
      ('need(Path(current_path).read_bytes()==raw and Path(parent_path).read_bytes()==parent',
       'need(isinstance(complete_source_bytes,bytes) and complete_source_bytes==raw and Path(parent_path).read_bytes()==parent',1),
    ]
    value=raw.decode()
    for before,after,count in edits:
        need(value.count(before)==count and after not in value,"whole intermediate source input adaptation")
        value=value.replace(before,after)
    inverse=value
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"whole intermediate reader inverse count")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw and ORIGINAL.read_bytes()==raw,"every frozen2763 predicate restored byte for byte")
    result=types.ModuleType("final_complete_source_only_intermediate_reader");result.__file__=str(ORIGINAL)
    exec(compile(value,str(ORIGINAL)+":explicit-complete-in-memory-source","exec",dont_inherit=True,optimize=0),result.__dict__)
    return result,dict(original=identity(raw),effective=identity(value.encode()),whole_original_file_inverse=True,
        edits=[dict(before=a,after=b,occurrences=c) for a,b,c in edits],
        only_intermediate_source_input_is_in_memory=True,intermediate_native_build_or_qualification_claimed=False)
def prove(current_path,parent_path,layout_path):
    lock,expected_inputs=inventory();before={str(p):identity(p.read_bytes()) for p in source_paths()}
    raw=Path(current_path).read_bytes();parent=Path(parent_path).read_bytes();layout=Path(layout_path).read_bytes()
    need(identity(raw)["sha256"]==SOURCE and identity(parent)["sha256"]==PARENT,"whole actual final compiler source and real parent")
    composer=load(PACKAGE/"compose.py","final_fresh_complete_composer")
    fresh,report=composer.compose(parent_path,PARENT)
    need(fresh==raw,"all final compiler-source bytes equal the complete fresh composition")
    actual={}
    for path,pin in report["inputs"].items():
        p=Path(path).resolve()
        if p==Path(parent_path).resolve():need(pin==identity(parent),"actual entire parent source input")
        else:
            need(p.is_relative_to(ROOT),"every actual final producer is in the frozen checkout")
            actual[str(p.relative_to(ROOT))]=pin
    need(actual==expected_inputs,"no implicit final-composer producer")
    old=original();base_composer=old.load(old.PACKAGE/"compose.py","final_fixed2763_function_parser")
    now=base_composer.functions(raw);need(len(now)==2764 and ALIAS in now,"all actual final functions")
    alias=now[ALIAS];need(raw.endswith(alias),"whole original command_argument alias is the exact final suffix")
    restored_body=alias.replace(("fn "+ALIAS+"(").encode(),b"fn command_argument(",1)
    intermediate=raw[:-len(alias)]
    need(intermediate.count(now["command_argument"])==1,"one entire selected argument replacement")
    intermediate=intermediate.replace(now["command_argument"],restored_body,1)
    need(identity(intermediate)["sha256"]==INTERMEDIATE,"entire exact2763 source recovered, without a fabricated native baseline")
    previous=base_composer.functions(intermediate)
    need(len(previous)==2763 and set(now)==set(previous)|{ALIAS}
         and [n for n in previous if now[n]!=previous[n]]==["command_argument"],"exact one changed function and one declaration-only alias")
    need(previous["command_argument"]==restored_body,"every original argument predicate and branch retained")
    reader,reader_inverse=derive_intermediate_reader()
    original_proof=reader.prove(intermediate,parent_path,layout_path)
    model_lock=json.loads((ROOT/"tests/common2699_f64_factory_successor_v1/source-lock.json").read_bytes())
    unchanged={}
    for name in model_lock["complete_HIA_model_function_pins"]:
        need(now[name]==previous[name],"whole direct Owner model boundary unchanged by dispatch: "+name)
        unchanged[name]=identity(now[name])
    need(len(unchanged)==20,"all original direct Owner model boundaries")
    need(Path(current_path).read_bytes()==raw and Path(parent_path).read_bytes()==parent
         and Path(layout_path).read_bytes()==layout and {str(p):identity(p.read_bytes()) for p in source_paths()}==before,
         "every final source and producer unchanged before and after")
    return dict(status="PASS_COMPLETE_FINAL_DISPATCH_INVERSE_AND_ALL_ORIGINAL_DIRECT_MODEL_BOUNDARIES",
        actual_source=identity(raw),actual_parent=identity(parent),source_only2763_intermediate=identity(intermediate),
        fresh_final_source_admission=report,complete2763_source_and_model_proof=original_proof,
        full_intermediate_reader_input_inverse=reader_inverse,all20_model_functions_unchanged=unchanged,
        entire_command_argument_inverse=identity(restored_body),retained_original_alias=identity(alias),
        six_actual_original_builds_and_final_actual2764_required=True,
        intermediate2763_native_qualification_claimed=False,old_numeric_or_lifetime_predicates_modified=False,
        nonleaf_or_clone_qualification_transferred=False)
