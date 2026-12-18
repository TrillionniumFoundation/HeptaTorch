"""Integrate proven helpers by whole byte inverses; preserve the original33 entry."""
from prepare_base import *

def source_function(raw,name):
 tree=ast.parse(raw)
 nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
 assert len(nodes)==1
 return ast.get_source_segment(raw.decode(),nodes[0])

def integrate_routes(ctx):
 before=(INPUT/"command_routes.py").read_bytes()
 relevant={p[len(DOMAIN)+1:]:pin(raw) for p,raw in ctx["overlay"].items()
           if p.startswith(DOMAIN+"/") and "/basis-" not in p and not p.endswith(".inverse.json")}
 index=encoded(dict(schema="heptatorch.original35.a38-complete-route-inputs.r151.v1",
                    source_sha256=NEW_SOURCE,files=relevant))
 helper(ctx,DOMAIN+"/runtime-inputs.json",index)
 loader="""

def _a38_route_domain(bind):
    import json
    root = HERE.parent / "original35_a38_dispatch_r151_v1"
    raw_index = bind(root / "runtime-inputs.json", INDEX_SHA)
    inventory = json.loads(raw_index)
    need(inventory["schema"] == "heptatorch.original35.a38-complete-route-inputs.r151.v1"
         and inventory["source_sha256"] == SOURCE_SHA,
         "complete current source-domain inventory")
    for name, row in inventory["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts,
             "declared source helper path")
        raw = bind(root / relative, row["sha256"])
        need(len(raw) == row["bytes"], "entire actual domain helper: " + name)
    path = root / "command_route_domain.py"
    raw = bind(path, inventory["files"][path.name]["sha256"])
    module = types.ModuleType("complete_a38_original_command_route_domain")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.dependencies(bind)
    return module
""".replace("INDEX_SHA",repr(sha(index))).replace("SOURCE_SHA",repr(NEW_SOURCE))
 route="""def original_command_route(bind, group):
    rt=runtime(bind)
    domain=_a38_route_domain(bind)
    source=rt.actual_source(bind)
    canonical,inverse=rt.restore_canonical(source,bind)
    result=domain.prove_routes(source,canonical,group)
    result['actual_current_source_inverse']=inverse
    return result"""
 resource="""def resource_original_domain(bind):
    rt=runtime(bind)
    return _a38_route_domain(bind).resource_original_domain(rt,bind)"""
 pairs=[(source_function(before,"original_command_route"),route),
        (source_function(before,"resource_original_domain"),resource)]
 after,proof=edits_exact(before,pairs,"connect the actual full13 and complete37 resource domain; every historical predicate remains an independent input")
 appended=after+loader.encode()
 append_proof=inverse(after,appended,[dict(before=after.decode(),after=appended.decode(),count=1)],
                      "append strictly bound source-domain loader")
 combined=inverse(before,appended,proof["replacements"]+append_proof["replacements"],
                  "complete original command reader inverse and explicit actual domain delegation")
 helper(ctx,SUCCESSOR+"/command_routes.py",appended)
 helper(ctx,SUCCESSOR+"/command-routes-basis3335.py",before)
 helper(ctx,SUCCESSOR+"/command-routes-a38-inverse.json",encoded(combined))

def integrate_generator(ctx):
 names=("source.py","basis-source.py","derive.py","derivation.json","common.py","process_births.py","process_population.py")
 prefix="tools/current_runtime/generator131_full35_tools_r151_v1/"
 for name in names:helper(ctx,prefix+name,(TOOL_ROOT/name).read_bytes())
 source=ctx["overlay"][prefix+"source.py"]
 assert pin(source)==dict(bytes=25536,sha256="a79a61877c2b1554fe2ce6ab90bf3df6a334924a8e9d9c27f8496d10d84b1e3e")
 module=load(TOOL_ROOT/"source.py","a38_generator131_exact_separate_tools")
 paths=("tests/current_runtime_generator_fixtures.py","tests/current_runtime_generator131.py","tests/qualify_current_runtime.py")
 current={p:ctx["derived"][p] for p in paths}
 derived,proof=module.repository_sources(current,sha(source))
 assert set(derived)==set(current) and proof["every_original_case_control_and_comparison_preserved"] is True
 for path,row in proof["files"].items():
  stage=inverse(current[path],derived[path],row["edits"],"whole original131 separate tool binding with actual portable producer identity")
  stage["tool_derivation"]=row
  add_stage(ctx,path,derived[path],stage)
 helper(ctx,SUCCESSOR+"/generator-tools-a38-inverse.json",encoded(proof))

def integrate_fe(ctx):
 index_raw=(WORK_ROOT/"fe-input-index.json").read_bytes()
 index=json.loads(index_raw)
 assert index["source_sha256"]==NEW_SOURCE and index["functions"]==3397
 assert index["native_executed"] is False
 for relative,row in index["files"].items():
  raw=Path(row["local_path"]).read_bytes()
  assert pin(raw)==row["pin"]
  helper(ctx,relative,raw)
 helper(ctx,SUCCESSOR+"/fe-a38-overlay-index.json",index_raw)

def integrate_preflight(ctx):
 before=(INPUT/"preflight_original.py").read_bytes()
 old="assert proof['actual_build_sha256'] == digest and proof['actual_functions'] == 3335"
 new=old.replace("3335","3397")
 after,proof=edits_exact(before,[(old,new)],"bind unchanged original33 stages to actual constructor function denominator")
 oldtree=ast.parse(before);newtree=ast.parse(after)
 oldnames=[x.name for x in ast.walk(oldtree) if isinstance(x,ast.FunctionDef)]
 newnames=[x.name for x in ast.walk(newtree) if isinstance(x,ast.FunctionDef)]
 assert oldnames==newnames
 helper(ctx,SUCCESSOR+"/preflight_original.py",after)
 helper(ctx,SUCCESSOR+"/preflight-original3335.py",before)
 helper(ctx,SUCCESSOR+"/preflight-a38-inverse.json",encoded(proof))
