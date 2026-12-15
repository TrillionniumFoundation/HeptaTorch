"""Explicit current-source admission and three original unknown-opcode controls."""
import ast,hashlib
ORIGINAL_SHA="3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def functions(raw):
 tree=ast.parse(raw)
 return {n.name:ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive_run(original):
 need(sha(original)==ORIGINAL_SHA,"whole frozen original2541 runner")
 text=original.decode();edits=[]
 def one(before,after):
  nonlocal text
  need(text.count(before)==1 and after not in text and before!=after,"one exact declared source edit")
  text=text.replace(before,after,1);edits.append(dict(before=before,after=after,count=1))
 one("def source_inverse(built,inputs):","def historical_source_inverse(built,inputs):")
 marker="def legacy_alias_packet(n,left,right,invalid_suffix=False):"
 wrapper=("def source_inverse(built,inputs):\n"
  "    binding=module(ROOT/'tests/common2019_public_f64_arithmetic2541_jsonproof_v2/source_binding.py',\n"
  "        'public2541_complete_current_source',inputs.bind)\n"
  "    return binding.bind_source(built,inputs,historical_source_inverse)\n\n\n"+marker)
 one(marker,wrapper)
 one("if invalid_suffix:commands+=struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
     "if invalid_suffix:commands+=struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)")
 one("if invalid_suffix:packet+=struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
     "if invalid_suffix:packet+=struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)")
 one("n.issue(n.wire.packet([command,(125,left)]))",
     "n.issue(n.wire.packet([command,(65535,left)]))")
 derived=text.encode();inverse=text
 for edit in reversed(edits):
  need(inverse.count(edit["after"])==1,"complete source inverse multiplicity")
  inverse=inverse.replace(edit["after"],edit["before"],1)
 need(inverse.encode()==original,"whole original run.py restored exactly")
 before,after=functions(original),functions(derived)
 need(set(after)==set(before)|{"historical_source_inverse"},"one explicit historical-source entry added")
 changed={n for n in before if before[n]!=after[n]}
 need(changed=={"source_inverse","legacy_alias_packet","factory_packet","compare"},
      "only source admission and exactly three control suffixes changed")
 previous=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)and n.name=="source_inverse")
 previous.name="historical_source_inverse"
 need(ast.dump(previous,include_attributes=False)==after["historical_source_inverse"],
      "every original800/775/773/771 source assertion retained")
 for name in ("main","qualify","read_reference","Observer","allocation_control"):
  need(before[name]==after[name],"complete original function AST unchanged: "+name)
 return derived,dict(schema="heptatorch.public-f642541.current2019.run-source-inverse.v1",
  original_sha256=sha(original),derived_sha256=sha(derived),original_bytes=len(original),derived_bytes=len(derived),
  edits=edits,changed_functions=sorted(changed),entire_original_run_inverse_exact=True,
  complete_historical_source_function_unchanged=True,
  original_main_qualify_reference_Observer_and_OOM_function_ASTs_unchanged=True,
  original_cases=2541,original_protocol_controls=82,original_genuine_allocation_recoveries=4,
  exact_unknown_control_substitution=dict(old_opcode=125,current_registered_opcode=125,
    new_unknown_opcode=65535,sites=3,expected_status_unchanged=4),
  original_all_numerical_and_Owner_predicates_unchanged=True,native_executed=False)
