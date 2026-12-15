"""Whole original constructor and physical-reader inverses for current2019 F64_48.

Only two reference-read call sites are routed to actual producer contexts.
The native numerical/Owner methods remain inherited from the original classes.
"""
import ast,hashlib
PINS={
 "neg":(11208,"1f9482989ca4fe0d6a270b5eeb086ed0a8a0cd78"),
 "arithmetic":(32706,"90a6fb7e514a56e9dddd0693ec468dbdfb603898"),
 "readback":(43167,"3bd4065efb1e98ec4ebbcc409def549e4c42c47f")}
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitblob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def definitions(raw):
 tree=ast.parse(raw)
 return {node.name:ast.dump(node,include_attributes=False)for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def derive(raw,kind):
 need(kind in PINS and(len(raw),gitblob(raw))==PINS[kind],"whole original fixed3bc file bytes")
 text=raw.decode();changes=[]
 def replace(before,after,count=1):
  nonlocal text
  need(text.count(before)==count and before!=after,"exact explicitly routed whole-source edit")
  text=text.replace(before,after,count);changes.append(dict(before=before,after=after,occurrences=count))
 if kind=="neg":
  replace("        self.reference = run.read_reference(self.reference_directory, self.reference_execution, inputs)\n",
          "        self.reference = _actual_wide_reference(self.repository, self.reference_directory, self.reference_execution, inputs)\n")
  tail="\nfrom common2019_f64_fixture_v1.reference_context import wide_reference as _actual_wide_reference\n"
  text+=tail;changes.append(dict(before="",after=tail,occurrences=1,append=True))
 elif kind=="arithmetic":
  replace("        self.reference=run.read_reference(self.reference_directory,self.reference_execution,inputs)\n",
          "        self.reference=_actual_arithmetic_reference(self.repository,self.reference_directory,self.reference_execution,inputs)\n")
  tail="\nfrom common2019_f64_fixture_v1.reference_context import arithmetic_reference as _actual_arithmetic_reference\n"
  text+=tail;changes.append(dict(before="",after=tail,occurrences=1,append=True))
 else:
  replace("SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'",
          "SOURCE = '"+SOURCE+"'")
  replace("IMAGE = '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'",
          "IMAGE = '"+IMAGE+"'")
  replace("wrapper = repository / 'tests/current_runtime_f64_fixtures.py'",
          "wrapper = repository / 'tests/common2019_f64_fixture_v1/run.py'",2)
 changed=text.encode();reverse=text
 for edit in reversed(changes):
  if edit.get("append"):
   need(reverse.endswith(edit["after"]),"one exact appended source dependency")
   reverse=reverse[:-len(edit["after"])]
  else:
   need(reverse.count(edit["after"])==edit["occurrences"],"exact reverse source edit population")
   reverse=reverse.replace(edit["after"],edit["before"],edit["occurrences"])
 need(reverse.encode()==raw,"every original source byte reconstructed")
 ast.parse(changed)
 old,new=definitions(raw),definitions(changed)
 if kind in("neg","arithmetic"):
  need(set(old)==set(new),"same original helper definition census")
  for name in old:
   if name!="Successor":need(old[name]==new[name],"every original adapter function unchanged")
  oldclass=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name=="Successor")
  newclass=next(n for n in ast.parse(changed).body if isinstance(n,ast.ClassDef)and n.name=="Successor")
  a={n.name:ast.dump(n,include_attributes=False)for n in oldclass.body if isinstance(n,ast.FunctionDef)}
  b={n.name:ast.dump(n,include_attributes=False)for n in newclass.body if isinstance(n,ast.FunctionDef)}
  need(a.keys()==b.keys()and all(a[n]==b[n]for n in a if n!="__init__"),"all original numerical Owner and lifetime methods unchanged")
 else:
  need(old.keys()==new.keys(),"entire original physical-reader function/class population")
  for name in old:
   if name not in("admission","outer_execution"):
    need(old[name]==new[name],"whole original physical/numerical predicate AST: "+name)
 return changed,dict(schema="heptatorch.current2019.f6448.whole-source-inverse.v1",kind=kind,
  original=dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitblob(raw)),
  derived=dict(bytes=len(changed),sha256=sha(changed),git_blob_sha1=gitblob(changed)),
  whole_original_source_inverse=True,complete_source_edits=changes,
  numerical_undefined_or_expected_values_changed=False,
  original48_case_and87_control_recipe_denominators_unchanged=True,
  native_executed=False,Torch_executed=False)
