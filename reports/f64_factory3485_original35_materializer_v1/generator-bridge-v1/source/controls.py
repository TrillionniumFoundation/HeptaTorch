"""Execute complete-source inverses and rejection controls for one Generator hook.

The source fixture below is a projection of three whole original metadata
assignments, using the actual 3485/30 source partition values.  No cold profile
or runtime receipt is fabricated, and no original Generator process is run.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"


def need(ok, message):
    if not ok:
        raise ValueError("Generator bridge source controls: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def snapshot(path):
    a = path.lstat(); raw = path.read_bytes(); b = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(path.resolve(strict=True) == path and stat.S_ISREG(a.st_mode) and a.st_nlink == 1
         and all(getattr(a, name) == getattr(b, name) for name in fields)
         and len(raw) == b.st_size, "whole stable single-link source: " + str(path))
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw),
                physical={name:getattr(b,name) for name in fields})


def module(path, name, expected=None, raw=None):
    raw = path.read_bytes() if raw is None else raw
    need(expected is None or sha(raw) == expected, "entire source pin: " + str(path))
    value = types.ModuleType(name); value.__file__ = str(path); sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "Python -I -S -B and enabled assertions")
    paths = sorted([*list((ROOT / "repository").rglob("*.py")),
                    *list((ROOT / "basis").rglob("*")),
                    ROOT / "integrate.py", Path(__file__).resolve()])
    paths = [p for p in paths if p.is_file()]
    need(len(paths) == len(set(paths)), "distinct complete source inputs")
    before = {str(p):snapshot(p) for p in paths}
    bridge = module(PACKAGE / "generator_bridge.py", "generator_bridge_controls_subject",
                    "f7162f7ae98d7a5556b048233d717280c065489f9f689c3a951491e91e2fe769")
    original_rewrite_path = PACKAGE / "basis/rewrite.py"
    original_rewrite_raw = original_rewrite_path.read_bytes()
    original_rewrite = module(original_rewrite_path, "original_generator_rewrite",
                              "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df")
    row = dict(label="the existing materializer's whole injected runtime path",
        before="tools/current_runtime/canonical933_admission/runtime.py",
        after="tools/current_runtime/successor_admission/runtime.py",count=1)
    rewrite_raw, rewrite_inverse = original_rewrite.derive(original_rewrite_raw,[row],["injection"])
    rewrite = module(original_rewrite_path,"exact_generated_original_rewrite",raw=rewrite_raw)
    original = (ROOT / "basis/current_runtime_generator_binding.py").read_bytes()
    need(len(original) == 18365 and sha(original) == "ca188c5c0a81ab086b658a4e2b86d15be38e8a89d41e81d940453f9ee994cece",
         "whole fixed0eed original Generator binding")
    partition_raw = (ROOT / "basis/actual-source-partition.json").read_bytes()
    need(sha(partition_raw) == "f947953689770beb8fd72510581710436105265c8de7ed735c31888eb1c8582e",
         "actual complete final source partition result")
    partition = json.loads(partition_raw)
    need(partition["functions"] == 3485 and partition["units"] == 30,
         "actual source-only function and partition counts")
    metadata_path = ROOT / "basis/recipes_structural.py"
    metadata_raw = metadata_path.read_bytes()
    metadata = module(metadata_path, "whole_original_structural_recipes")
    tree = ast.parse(metadata_raw)
    recipes = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="recipes")
    choices = []
    collecting = False
    for node in recipes.body:
        if (isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                and node.targets[0].id=="path" and isinstance(node.value,ast.Constant)
                and node.value.value==bridge.RELATIVE):
            collecting=True
            continue
        if collecting and isinstance(node,ast.Assign):
            need(len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                 and node.targets[0].id in ("current","parent","binding"), "the exact three complete original assignments")
            choices.append(node)
            if node.targets[0].id=="binding":
                break
    need([n.targets[0].id for n in choices]==["current","parent","binding"],
         "complete original metadata declaration order")
    projected = ast.Module(body=choices,type_ignores=[])
    scope = dict(metadata.__dict__, originals={bridge.RELATIVE:original}, path=bridge.RELATIVE,
                 n=partition["functions"],u=partition["units"])
    exec(compile(projected,"<three-whole-original-generator-metadata-assignments>","exec",
                 dont_inherit=True,optimize=0),scope)
    metadata_rows=[scope[name] for name in ("current","parent","binding")]
    current, metadata_inverse = rewrite.derive(original,metadata_rows,
                                                ["current_source","parent_source_files","bind_current"])
    injected, injection_inverse = rewrite.derive(current,[rewrite.injection(current,bridge.RELATIVE)],[])
    controls_path = ROOT / "basis/control_sources.py"
    controls = module(controls_path,"unchanged_original_stage_append")
    records = dict(files={bridge.RELATIVE:dict(original_sha256=sha(original),derived_sha256=sha(injected),
                                             stages=[metadata_inverse,injection_inverse])})
    derived={bridge.RELATIVE:injected}
    result,inverse=bridge.derive(injected,rewrite)
    controls.append_stage(derived,records,bridge.RELATIVE,result,inverse)
    preparer = module(ROOT / "basis/metadata-prepare.py","whole_original_metadata_verifier",
                      "f3acc0f97249f49a77ece1eb442db0d69be508ee3376b13bfe84ef96ec991a11")
    try:
        preparer.verify_derivations({bridge.RELATIVE:original},derived,records)
    except ValueError as exc:
        need("complete historical205" in str(exc), "the complete original population gate remains effective")
        partial_population_refusal=dict(label="one projected Generator cannot qualify the full205 source population",
            exception=type(exc).__name__,message=str(exc))
    else:
        raise ValueError("the original complete population gate accepted one source")
    restored=result
    for stage in reversed(records["files"][bridge.RELATIVE]["stages"]):
        need(sha(restored)==stage["derived_sha256"], "the entire current single-file inverse stage")
        for item in reversed(stage["replacements"]):
            need(item["count"]==1 and restored.count(item["after"].encode())==1,
                 "unique full single-file inverse anchor")
            restored=restored.replace(item["after"].encode(),item["before"].encode(),1)
        need(sha(restored)==stage["original_sha256"], "complete predecessor bytes at every inverse stage")
    need(restored==original,"every original Generator source byte recovered")
    need(len(records["files"][bridge.RELATIVE]["stages"])==3,
         "full original-file reverse chain includes the added stage")
    old_defs,new_defs = rewrite.definitions(injected),rewrite.definitions(result)
    need(old_defs.keys()==new_defs.keys()
         and {name for name in old_defs if old_defs[name]!=new_defs[name]}=={"current_source"},
         "only the one Generator source function changes")
    current_ast=next(n for n in ast.parse(result).body if isinstance(n,ast.FunctionDef) and n.name=="current_source")
    calls=[n for n in ast.walk(current_ast) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Attribute) and n.func.attr=="check_sources"]
    expected=ast.parse("actual_partition.check_sources(manifest, source, bind, profile=current_admission.profile(bind))").body[0].value
    need(len(calls)==1 and ast.dump(calls[0],include_attributes=False)==ast.dump(expected,include_attributes=False),
         "actual emitted call passes all original arguments and the real profile")
    before_fn=ast.get_source_segment(injected.decode(),next(n for n in ast.parse(injected).body
                                   if isinstance(n,ast.FunctionDef) and n.name=="current_source"))
    after_fn=ast.get_source_segment(result.decode(),current_ast)
    need(after_fn.replace(bridge.AFTER.rstrip("\n"),bridge.BEFORE.rstrip("\n"),1)==before_fn,
         "whole original current_source inverse, including every original check")
    read_log=[]
    def bind(path,expected=None):
        raw=Path(path).read_bytes()
        need(expected is None or sha(raw)==expected,"full fixed reader bytes through original bind")
        read_log.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),expected=expected))
        return raw
    api=bridge.reader_contract(bind)
    need(len(read_log)==3,"self plus both complete fixed reader sources")
    runtime = (ROOT / "basis/admission-runtime.py").read_bytes()
    rt=module(ROOT / "basis/admission-runtime.py","whole_original_runtime_source",
              "faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233")
    _,profile_body=bridge.function(runtime,"profile")
    need(profile_body=="def profile(bind=None):\n    config, _ = configuration(bind)\n    return json.loads(read(HERE / \"actual-profile.json\", config[\"actual_profile_sha256\"], bind))",
         "the existing actual-profile global performs the original full configuration and byte binding")
    prepare=(PACKAGE/"prepare_execution.py").read_bytes()
    parent=(ROOT/"basis/parent-prepare_execution.py").read_bytes()
    pi=json.loads((ROOT/"source-check-v1/materializer-parent-inverse.json").read_bytes())
    restored=prepare
    for e in reversed(pi["replacements"]):
        need(restored.count(e["after"].encode())==1,"complete parent inverse anchor")
        restored=restored.replace(e["after"].encode(),e["before"].encode(),1)
    need(restored==parent,"all previous materializer bytes recovered")
    need(prepare.count(b'coordinator.apply(')==prepare.count(b'controls.append_stage(')==1
         and prepare.index(b'coordinator.apply(')<prepare.index(b'generator_bridge.derive(')
         <prepare.index(b'preparer.verify_derivations(originals, derived, records)'),
         "real stage order after original controls/coordinator and before the complete inverse verifier")
    stable = ("source_transition","changed_definitions","edits","module","encoded","write","main")
    old,new=rewrite.definitions(parent),rewrite.definitions(prepare)
    need(all(old[n]==new[n] for n in stable),"all parent helpers and CLI complete bytes")
    need(b'(35, 16365, 1124, 1175)' in prepare and b'== 205' in prepare
         and b'whole_file_inverse_files=206' in prepare
         and b'execute all33 original source-admission gates' in prepare,
         "all whole original population and remaining execution requirements")
    negatives=[partial_population_refusal]
    def refuse(label,call):
        try:call()
        except (AssertionError,ValueError,KeyError) as e:
            negatives.append(dict(label=label,exception=type(e).__name__,message=str(e)))
        else:raise ValueError("invalid source accepted: "+label)
    def change(label,before_text,after_text):
        need(injected.count(before_text.encode())==1,"one targeted actual source mutation: "+label)
        altered=injected.replace(before_text.encode(),after_text.encode(),1)
        refuse(label,lambda:bridge.derive(altered,rewrite))
    change("missing original actual loader",bridge.LOADER,"")
    change("wrong legacy loader","tools/current_runtime/successor_admission/runtime.py",
           "tools/current_runtime/canonical933_admission/runtime.py")
    refuse("rebound actual admission alias",lambda:bridge.derive(injected+b'\ncurrent_admission = None\n',rewrite))
    refuse("shadowed actual admission argument",lambda:bridge.derive(injected+b'\ndef other(current_admission):\n    return current_admission\n',rewrite))
    change("changed current_source API","def current_source(repository, inputs):","def current_source(repository, inputs=None):")
    change("missing required current profile","    actual = current_admission.profile(bind)\n","    actual = {}\n")
    change("guessed old partition path","    source = Path(actual['source_manifest']).parent\n","    source = repository / 'tools/current_runtime/source'\n")
    change("unbound original builder","    builder = loaded(path, read(path, inputs, BUILDER), 'generator131_actual736_builder')\n",
           "    builder = loaded(path, read(path, inputs), 'generator131_actual736_builder')\n")
    change("swapped original source arguments",bridge.BEFORE,"    runtime, units, summary = builder.check_sources(source, manifest, bind)\n")
    change("omitted complete input callback",bridge.BEFORE,"    runtime, units, summary = builder.check_sources(manifest, source, None)\n")
    change("reduced object population","len(names) == len(set(names)) == 30","len(names) == len(set(names)) == 29")
    change("reduced source census","manifest['runtime']['functions'] == 3485","manifest['runtime']['functions'] == 3484")
    change("reduced complete core summary","summary['complete_core_bodies_matched'] == 3485","summary['complete_core_bodies_matched'] == 3484")
    change("duplicate original call",bridge.BEFORE,bridge.BEFORE+bridge.BEFORE)
    refuse("already adapted source is not reapplied",lambda:bridge.derive(result,rewrite))
    def broken_reader(relative):
        def broken(path,expected=None):
            raw=Path(path).read_bytes()
            return raw+b'\n' if Path(path)==PACKAGE.parents[2]/relative else raw
        return broken
    refuse("changed entire runtime reader",lambda:bridge.reader_contract(broken_reader(bridge.RUNTIME_RELATIVE)))
    refuse("changed entire profile implementation",lambda:bridge.reader_contract(broken_reader(bridge.PROFILE_RELATIVE)))
    refuse("missing input binding callback",lambda:bridge.reader_contract(None))
    for field,value in (("whole_file_inverse_exact",False),("original_sha256","0"*64),("derived_sha256","0"*64)):
        broken=dict(inverse);broken[field]=value
        refuse("original append guard "+field,lambda broken=broken:controls.append_stage(
            {bridge.RELATIVE:injected},dict(files={}),bridge.RELATIVE,result,broken))
    need(len(negatives)==22,"complete predeclared refusal population")
    after={str(p):snapshot(p) for p in paths}
    need(before==after,"every complete physical source input unchanged")
    output=ROOT/"controls-actual-v1";output.mkdir()
    for name,raw in (("generated-current-generator.py",result),("input-current-generator.py",injected),
                     ("original-generator.py",original),("original-derived-rewrite.py",rewrite_raw)):
        (output/name).write_bytes(raw)
    projections=[dict(name=n.targets[0].id,source=ast.get_source_segment(metadata_raw.decode(),n))
                 for n in choices]
    for name,value in (("full-generator-inverse.json",records),("loader-source-inverse.json",rewrite_inverse),
                       ("original-metadata-projection.json",dict(whole_source_sha256=sha(metadata_raw),assignments=projections,
                            actual_source_partition_sha256=sha(partition_raw),functions=3485,units=30,
                            whole_recipe_function_executed=False,profile_constructed=False)),
                       ("reader-source-contract.json",api)):
        (output/name).write_bytes(encoded(value))
    report=dict(schema="heptatorch.final3485.generator-materializer-source-controls.v1",
        status="PASS_GENERATOR_SOURCE_ADAPTER_AND_COMPLETE_INVERSES_ONLY",
        source_gate_positives=4,rejected_controls=len(negatives),refusals=negatives,
        whole_generator_inverse_stages=3,whole_parent_materializer_inverse=True,
        exact_original_builder_binding_preserved=True,actual_current_admission_profile_loader_preserved=True,
        actual_source_partition_values=dict(functions=3485,units=30,sha256=sha(partition_raw)),
        actual_check_sources_call=ast.dump(calls[0],include_attributes=False),
        unchanged_parent_materializer_helpers=list(stable),
        complete_reader_source_bindings=read_log,source_inputs_before=before,source_inputs_after=after,
        source_input_count=len(paths),original206_materialized=False,original221_inputs_materialized=False,
        original33_source_gates_executed=False,original6_generator_processes_executed=False,
        actual_cold_profile_admitted=False,synthetic_profile_used_as_admission=False,
        complete_runtime_reader_executed=False,original_runtime_profile_function_executed=False,
        native_executed=False,Torch_executed=False,full_original35_qualified=False,
        remaining=["actual complete two-cold profile","all206 and221 physical source materialization",
                   "original33 source gates","all6 original Generator processes and all35/F64 numerical gates"])
    (output/"report.json").write_bytes(encoded(report))
    need((output/"report.json").read_bytes()==encoded(report),"whole complete result readback")
    print(json.dumps({k:report[k] for k in ("status","source_gate_positives","rejected_controls",
                       "source_input_count","actual_cold_profile_admitted")},sort_keys=True))


if __name__=="__main__":
    main()
