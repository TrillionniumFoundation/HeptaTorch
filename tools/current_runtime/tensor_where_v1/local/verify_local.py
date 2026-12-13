#!/usr/bin/env python3
"""Local stdlib-only whole-source/static parser check, not formal SOURCE or numerical execution."""
from pathlib import Path
import ast,hashlib,json,re,types
ROOT=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def create(path,raw):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  assert path.read_bytes()==raw
 else:
  with path.open("xb")as f:f.write(raw)
def pin(raw):
 return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
reference=json.loads((ROOT/"parent-reconstruction.json").read_bytes())
basepath=Path("/workspace/scratch/96be4b2d4f31/scope_recovery_v63/masked_select160_draft_v1/hia-v2/aggregate.hepta")
base=basepath.read_bytes()
assert pin(base)["sha256"]==reference["base1467"]["sha256"] and len(base)==reference["base1467"]["bytes"]
before=reference["before"].encode();after=reference["after"].encode()
assert base.count(before)==1
tail=b"".join(reference["added_bodies"][n].encode()for n in reference["append_order"])
parent=base.replace(before,after,1)+tail
assert pin(parent)==reference["parent1475"]
assert parent[:-len(tail)].replace(after,before,1)==base
project_raw=(ROOT/"project.py").read_bytes();ast.parse(project_raw)
namespace={"__file__":str(ROOT/"project.py"),"__name__":"where162_static_only"}
exec(compile(project_raw,str(ROOT/"project.py"),"exec"),namespace)
cfg=namespace["CONFIG"];assert cfg["semantic_reference_frozen"]is False
atoms={name:(ROOT/name).read_bytes()for name in cfg["atoms"]}
candidate,proof=namespace["compose_static"](parent,atoms)
assert len(candidate)==4868484 and sha(candidate)=="d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"
builder_path=Path("/workspace/scratch/96be4b2d4f31/nativeops_post206_v4_recovery/generator-source-3-build_portable.py")
builder=builder_path.read_bytes()
assert len(builder)==18770 and sha(builder)=="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
tree=ast.parse(builder);constant_names={"NAME","HEADER","CALL","LIMITS"};function_names={"require","signature","parse_source"}
nodes=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in constant_names for t in n.targets)or isinstance(n,ast.FunctionDef)and n.name in function_names]
assert len(nodes)==7
parser={"re":re}
exec(compile(ast.Module(body=nodes,type_ignores=[]),"whole-fixed-parser-seven-unchanged-AST-nodes","exec"),parser)
parsed=parser["parse_source"](candidate)
assert parsed["functions"]==1486 and not parsed["imports"]
assert set(parsed["definitions"])==set(namespace["functions"](candidate))
for name,raw in namespace["functions"](candidate).items():assert parsed["definitions"][name]==raw
recipe_raw=(ROOT/"reference_cases.py").read_bytes();ast.parse(recipe_raw)
recipes={"__file__":str(ROOT/"reference_cases.py"),"__name__":"where162_inactive_recipe_generation"}
exec(compile(recipe_raw,str(ROOT/"reference_cases.py"),"exec"),recipes)
rows=recipes["rows"]();rawrows=recipes["canonical_rows"]();census=recipes["census"]()
assert len(rows)==48 and census["cases"]==48 and census["oracle_executed"]is False
for row in rows:
 for role in("condition","self","other"):
  item=row[role]
  if "identity_of"in item:
   assert set(item)=={"identity_of"}and item["identity_of"]in("condition","self")
   assert row[item["identity_of"]].get("identity_of")is None
  else:
   data=bytes.fromhex(item["backing_hex"])
   assert len(data)==item["backing_bytes"]and sha(data)==item["backing_sha256"]
create(ROOT/"reconstructed-parent1475.hepta",parent)
create(ROOT/"aggregate.hepta",candidate)
create(ROOT/"reference-small48.json",rawrows)
create(ROOT/"origins/fixed-builder.py",builder)
report=dict(schema="heptatorch.where162.local-static-original-parser.v1",status="PASS_LOCAL_STDLIB_STATIC_ONLY",parent=pin(parent),candidate=pin(candidate),project=pin(project_raw),fixed_builder=pin(builder),unchanged_parser_AST_nodes=7,parsed_functions=parsed["functions"],parsed_blocks=parsed["blocks"],parsed_instructions=parsed["instructions"],full_candidate_definitions_exact=True,complete_parent_inverse=proof["complete_parent_inverse"],unchanged_parent_functions=proof["unchanged_parent_functions"],recipe_census=census,reference_recipes=pin(rawrows),Python_AST_checked=["project.py","reference_cases.py"],official_SOURCE_executed=False,all_ancestor_SOURCE_controls_executed=False,partition_executed=False,compiler_executed=False,HIA_interpreted=False,Torch_imported=False,Oracle_executed=False,native_executed=False,remote_H_dispatched=False)
create(ROOT/"local-static-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(report,sort_keys=True))
