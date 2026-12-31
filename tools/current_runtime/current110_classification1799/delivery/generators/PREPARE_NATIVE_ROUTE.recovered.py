#!/usr/bin/env python3
"""Exact whole-source derivation from frozen CI975 and the complete classifier92 bank."""
import ast,hashlib,importlib.util,json,re
from pathlib import Path
R=Path(__file__).resolve().parent
I=R/'inputs/ci975';O=R/'prepared-native';REF=R/'prepared-reference'
ORIG=R/'original92/repository/tests/r54_smallint_classify_v1'
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(v):return {'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}
def fn(raw,name):
 lines=raw.decode().splitlines(keepends=True);n=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return ''.join(lines[n.lineno-1:n.end_lineno]).encode()
class Edit:
 def __init__(self,raw):self.before=self.raw=raw;self.edits=[]
 def one(self,a,b,why):
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  assert self.raw.count(a)==1,(why,self.raw.count(a),a[:100]);at=self.raw.index(a);v=self.raw[:at]+b+self.raw[at+len(a):]
  self.edits.append(dict(offset=at,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(self.raw),whole_after=pin(v),purpose=why));self.raw=v
 def all(self,a,b,why):
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  assert a in self.raw and a not in b,(why,a)
  for at in reversed([m.start()for m in re.finditer(re.escape(a),self.raw)]):
   v=self.raw[:at]+b+self.raw[at+len(a):];self.edits.append(dict(offset=at,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(self.raw),whole_after=pin(v),purpose=why));self.raw=v
 def function(self,name,transform,why):self.one(fn(self.raw,name),transform(fn(self.raw,name).decode()),why)
 def relation(self):
  v=self.before
  for e in self.edits:
   assert pin(v)==e['whole_before'];p=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();assert v[p:p+len(a)]==a;v=v[:p]+b+v[p+len(a):];assert pin(v)==e['whole_after']
  assert v==self.raw
  for e in reversed(self.edits):
   p=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();assert v[p:p+len(b)]==b;v=v[:p]+a+v[p+len(b):]
  assert v==self.before
  return dict(before=dict(**pin(v),whole_utf8=v.decode()),after=dict(**pin(self.raw),whole_utf8=self.raw.decode()),edits=self.edits,complete_forward_and_reverse=True)
def transform(s,pairs):
 for a,b in pairs:
  assert a in s,('missing function site',a);s=s.replace(a,b)
 return s
def names(e):
 for a,b in [('CI_NATIVE975_AUTHORITY.py','CI_CLASSIFICATION1799_AUTHORITY.py'),('CI_REFERENCE975_PROVENANCE.py','CI_CLASSIFICATION1799_PROVENANCE.py'),('BIND_CI_NATIVE975.py','BIND_CI_CLASSIFICATION1799.py'),('RUN_CI_NATIVE975.py','RUN_CI_CLASSIFICATION1799.py'),('heptatorch.logical-not','heptatorch.classification1799'),('native975','classification1799')]:
  if a.encode()in e.raw:e.all(a,b,'explicit distinct classification route identity')
def constant(e,key,value):
 text=e.raw.decode();n=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==key for t in n.targets));old=ast.get_source_segment(text,n);e.one(old,key+' = '+repr(value),'entire exact '+key+' binding')
def finish(e):ast.parse(e.raw);compile(e.raw,'derived','exec',dont_inherit=True);return e.raw,enc(e.relation())
def checkpoint():
 originals={n:(ORIG/n).read_bytes()for n in ['adapters.py','fixtures.py','runtime_support.py','native_compare.py','current_build.py','additional_protocol_body.py','additional_resources_body.py','COMPLETE_ROUTE_RELATIONS.json','ORIGINAL_INPUTS.json','FIXED_PLAN.json']};out=dict(originals);rels={}
 e=Edit(out['current_build.py']);site='def prepare(repository, controls, request, strict):\n';e.one(site,site+'    if type(request) is dict and request.get("schema") == "heptatorch.classification1799.current-ci-classification1799-cold-endpoint.v1":\n        bridge = strict.module(Path(controls) / "CI_CLASSIFICATION1799_AUTHORITY.py", "_classifier_explicit_ci_authority")\n        return bridge.prepare(repository, controls, request, strict)\n','explicit CI endpoint branch before the unchanged original build function');out['current_build.py']=e.raw;rels['current_build.py']=e.relation()
 e=Edit(out['runtime_support.py']);e.one('repository = HERE.parents[1] if repository is None else Path(repository).resolve(strict=True)','repository = Path(json.loads((HERE / "PRODUCER_BINDING.json").read_bytes())["repository"]).resolve(strict=True) if repository is None else Path(repository).resolve(strict=True)','use the complete actual reference producer repository');e.one(e.raw,e.raw+b'\n\ndef producer_inputs(strict):\n    fixed = json.loads(strict.read(HERE / "PRODUCER_BINDING.json"))\n    authority = module(HERE / "CI_CLASSIFICATION1799_PROVENANCE.py", "_classifier_actual_reference_provenance")\n    return authority.producer_inputs(strict, fixed, HERE)\n','append complete genuine reference provenance verification');out['runtime_support.py']=e.raw;rels['runtime_support.py']=e.relation()
 e=Edit(out['native_compare.py']);e.one('return manifest["files"], strict.source_inputs(ROOT, manifest["files"])','return manifest["files"], strict.source_inputs(HERE, manifest["files"])','complete comparison controls are physically separate from actual reference producers');e.one('    q = json.loads(qraw)\n','    q = json.loads(qraw)\n    strict.need(q.get("ready") is True, "genuine complete references and current native remain unbound")\n    producer_inputs_before = runtime.producer_inputs(strict)\n','complete actual current reference provenance before numerical output');e.one('added_reader = module(HERE / "reference_readback.py", "smallint_complete_additive_readback")','added_reader = module(repository / "tests/r54_smallint_classify_v1/reference_readback.py", "smallint_complete_additive_readback")','the unchanged original reader retains its actual collected source location');e.one('strict.source_inputs(repository, manifest) == initial_sources','strict.source_inputs(HERE, manifest) == initial_sources','complete final comparison-source readback at the actual separate controls');e.one('        runtime.final_read(repository, strict, original_manifest, original_inputs)\n','        runtime.final_read(repository, strict, original_manifest, original_inputs)\n        strict.need(runtime.producer_inputs(strict) == producer_inputs_before, "complete genuine reference producers unchanged")\n','whole actual producer final readback');out['native_compare.py']=e.raw;rels['native_compare.py']=e.relation()
 for n in ['derived_controls','run_original','execute_added','module','enc','functions']:assert fn(out['native_compare.py'],n)==fn(originals['native_compare.py'],n)
 assert {n for n in out if out[n]!=originals[n]}=={'current_build.py','runtime_support.py','native_compare.py'}
 for name,raw in out.items():
  if name.endswith('.py'):ast.parse(raw)
 return originals,out,enc({'schema':'heptatorch.classification1799.whole-checkpoint-source-relations.v1','original':{n:pin(v)for n,v in originals.items()},'derived':{n:pin(v)for n,v in out.items()},'relations':rels,'all_original_numerical_control_functions_unchanged':True})

def authority(bodies):
 e=Edit((I/'CI_NATIVE975_AUTHORITY.py').read_bytes());names(e)
 e.one('import json\n','import json\nimport re\n','complete current HIA body extraction')
 e.one('the unchanged 975-case gate','the complete original731/additional1068 classification gate','explicit numerical population')
 helper='''def complete_classification_bodies(controls, index, take):
    raw = take(dict(path=str(Path(controls) / "CLASSIFICATION_COMPLETE22_BODIES.json"),
                    **CLASSIFICATION_BODIES_PIN))
    expected = parse(raw)
    need(type(expected) is dict and len(expected) == 22,
         "all22 complete classification functions and their exact dependencies")
    runtime = take(index["source82"]["tools/current_runtime/source/runtime.hepta"])
    found = {}
    for item in re.finditer(rb"^fn ([^\\s(]+)\\([^\\n]*\\n.*?^end\\n", runtime, re.M | re.S):
        name = item.group(1).decode("utf-8", "strict")
        need(name not in found, "unique complete HIA function")
        found[name] = item.group(0)
    need(len(found) == 4470, "entire current HIA definition population")
    observed = {}
    for name, wanted in expected.items():
        need(type(wanted) is dict and set(wanted) == {"bytes", "sha256", "whole_utf8"}
             and name in found, "complete fixed classification body row")
        body = wanted["whole_utf8"].encode("utf-8", "strict")
        need(pin(body) == {k: wanted[k] for k in ("bytes", "sha256")}
             and found[name] == body, "entire current classification function: " + name)
        observed[name] = dict(**pin(body), whole_utf8=body.decode())
    return {"runtime": index["source82"]["tools/current_runtime/source/runtime.hepta"],
            "complete22_bodies": observed, "all4470_definition_names_unique": True,
            "native_execution": False, "numerical_qualification": None}


'''
 e.one('def prepare(repository, controls, request, strict):\n','CLASSIFICATION_BODIES_PIN = '+repr(pin(bodies))+'\n\n\n'+helper+'def prepare(repository, controls, request, strict):\n','complete22 source binding before native preparation')
 e.one('    index = parse(take(actual["source_index"]))\n','    index = parse(take(actual["source_index"]))\n    classification = complete_classification_bodies(controls, index, take)\n','bind all22 actual HIA functions')
 e.one('        "actual_source65_machine": admission,\n','        "actual_source65_machine": admission,\n        "complete_classification22_body_relation": classification,\n','retain full body evidence')
 return finish(e)

def provenance():
 e=Edit((I/'CI_REFERENCE975_PROVENANCE.py').read_bytes());names(e)
 e.one('unchanged 731+244 numerical gate','original731/additional1068 three-operation classification gate','explicit reference populations')
 constant(e,'DRIVER_PIN',pin((REF/'RUN_CLASSIFICATION_REFERENCE_CI.py').read_bytes()))
 constant(e,'FACTORY_PIN',pin((REF/'BIND_CLASSIFICATION1799_REFERENCES.py').read_bytes()))
 e.one('stage["cases"] == stage["calls"] == count','stage["cases"] == count and stage["calls"] == 3 * count','three original operations per reference case')
 e.one('entire current 100-product preparation','entire current 102-product preparation','complete classifier preparation inventory')
 e.one('heptatorch.classification1799.complete975-reference-pipeline.v1','heptatorch.classification1799.complete-reference-pipeline.v1','exact current reference pipeline schema')
 e.one('PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES','PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES','actual full reference status')
 e.one('pipeline["cases"] == pipeline["calls"] == 975','pipeline["cases"] == 1799 and pipeline["calls"] == 5397','all1799 cases and5397 calls')
 e.all('"additional244"','"additional1068"','explicit additive role')
 e.all('{"original": 731, "additional": 244, "total": 975}','{"original": 731, "additional": 1068, "total": 1799}','complete original classification population')
 e.one('and pipeline["both_genuine_reference_populations_executed"] is True','and pipeline["source_calls"] == {"original": 2193, "additional": 3204, "total": 5397}\n         and pipeline["both_genuine_reference_populations_executed"] is True','complete operation counts')
 e.one('complete explicit producer plan and all six original environment relations','complete explicit producer plan and all92 unchanged original source files','accurate preserved-source contract')
 a='''    declaration = parse(take(plan["files"]["repository/tests/rankn_logical_not_v2/REFERENCE_ENVIRONMENT.json"]))
    need(declaration["actual_independent_CI_pipeline"] == pipeline["actual_environment_pipeline"]
         and declaration["CI_head"] == authority["head"]
         and declaration["CI_run_id"] == authority["run_id"]
         and declaration["CI_attempt"] == authority["attempt"],
         "same complete actual independent environment pipeline")'''
 b='''    environment_row = product_rows["COMPLETE_ENVIRONMENT_BINDING.json"]
    declaration_raw = take(environment_row)
    declaration = parse(declaration_raw)
    need(declaration_raw == products["COMPLETE_ENVIRONMENT_BINDING.json"]
         and declaration["schema"] == "r54.classification1799.independent-environment-to-original1799.v1"
         and declaration["status"] == "PASS_COMPLETE_ENVIRONMENT_AND_SOURCE_RELATIONS_ONLY"
         and declaration["actual_pipeline"] == pipeline["actual_environment_pipeline"]
         and declaration["original731"] == 731 and declaration["additional1068"] == 1068
         and declaration["total_cases"] == 1799 and declaration["total_calls"] == 5397
         and declaration["source_files"] == declaration["complete_original_files_unchanged"] == 92
         and declaration["all_original_classification_files_unchanged"] is True
         and declaration["H_environment_qualification_inherited"] is False,
         "whole same-job genuine environment relation and all92 unchanged producers")
    environment = parse(take(declaration["actual_pipeline"]))
    need(environment["head"] == authority["head"]
         and environment["run_id"] == authority["run_id"]
         and environment["attempt"] == authority["attempt"],
         "same complete actual independent environment checkout/run/attempt")'''
 e.one(a,b,'full genuine environment relationship without rewriting original producer sources')
 e.one('(("original731", 731), ("additional1068", 244))','(("original731", 731), ("additional1068", 1068))','complete additive population')
 e.one('actual["cases"] == actual["calls"] == count','actual["cases"] == count and actual["calls"] == 3 * count','all three actual calls')
 e.one('"readback": saved_row, "cases": count, "calls": count,','"readback": saved_row, "cases": count, "calls": 3 * count,','record actual complete call count')
 e.one('"all86_non_environment_sources_unchanged": True, "all_six_environment_inverses_replayed": True,','"all92_complete_original_sources_unchanged": True,\n        "complete_actual_environment_relation_replayed": True,','accurate unchanged original92 source semantics')
 e.one('"all975_case_objects_and_result_words_preserved"','"all1799_case_objects_and5397_result_calls_preserved"','complete numerical population')
 return finish(e)

def factory(originals, checkpoint_relation, bridges):
 e=Edit((I/'BIND_CI_NATIVE975.py').read_bytes());names(e)
 e.one('original975 input binding','original731/additional1068 input binding','explicit complete population')
 constant(e,'CHECKPOINT_PINS',{n:pin(v)for n,v in originals.items()})
 constant(e,'BRIDGE_PINS',{n:pin(v)for n,v in bridges.items()})
 constant(e,'REFERENCE_DRIVER',pin((REF/'RUN_CLASSIFICATION_REFERENCE_CI.py').read_bytes()))
 constant(e,'REFERENCE_FACTORY',pin((REF/'BIND_CLASSIFICATION1799_REFERENCES.py').read_bytes()))
 new='''def rewritten_sources(original, bridges):
    raw = bridges["CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json"]
    relation = parse(raw)
    need(relation["schema"] == "heptatorch.classification1799.whole-checkpoint-source-relations.v1"
         and relation["original"] == {n: pin(v) for n, v in original.items()}
         and relation["all_original_numerical_control_functions_unchanged"] is True,
         "complete fixed original classification checkpoint")
    output = dict(original)
    for name, item in relation["relations"].items():
        before = item["before"]["whole_utf8"].encode()
        need(before == original[name] and pin(before) == {k: item["before"][k] for k in ("bytes", "sha256")},
             "whole unchanged original source before every explicit interface edit")
        value = before
        for step in item["edits"]:
            at, old, new = step["offset"], step["before_utf8"].encode(), step["after_utf8"].encode()
            need(pin(value) == step["whole_before"] and value[at:at + len(old)] == old,
                 "exact complete original interface derivation input")
            value = value[:at] + new + value[at + len(old):]
            need(pin(value) == step["whole_after"], "complete interface derivation output")
        need(value == item["after"]["whole_utf8"].encode()
             and pin(value) == {k: item["after"][k] for k in ("bytes", "sha256")},
             "whole explicit interface derivative")
        output[name] = value
        for step in reversed(item["edits"]):
            at, old, new = step["offset"], step["before_utf8"].encode(), step["after_utf8"].encode()
            need(pin(value) == step["whole_after"] and value[at:at + len(new)] == new,
                 "complete interface inverse input")
            value = value[:at] + old + value[at + len(new):]
            need(pin(value) == step["whole_before"], "complete interface inverse output")
        need(value == before, "entire original source restored")
    need(set(relation["relations"]) == {"current_build.py", "runtime_support.py", "native_compare.py"}
         and relation["derived"] == {n: pin(v) for n, v in output.items()},
         "exact three interface derivatives and seven unchanged complete files")
    def body(raw, name):
        text = raw.decode(); lines = text.splitlines(keepends=True)
        node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
        return "".join(lines[node.lineno - 1:node.end_lineno]).encode()
    for name in ("derived_controls", "run_original", "execute_added", "module", "enc", "functions"):
        need(body(output["native_compare.py"], name) == body(original["native_compare.py"], name),
             "entire original numerical/control algorithm: " + name)
    return output, relation["relations"]'''
 e.function('rewritten_sources',lambda _:new,'replay all whole original classification interface edits and exact inverses')
 e.one('PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES','PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES','same-run whole actual references')
 e.all('"additional244"','"additional1068"','explicit additive reference role')
 start=e.raw.index(b'    environment = parse(take(reference["actual_environment_pipeline"]))\n')
 stop=e.raw.index(b'    reference_fact, reference_inputs = P.verify(strict, producer, controls)\n',start)
 block='''    original = {}
    for name, expected in CHECKPOINT_PINS.items():
        row = row3(source_plan["files"]["repository/tests/r54_smallint_classify_v1/" + name])
        need({k: row[k] for k in ("bytes", "sha256")} == expected,
             "entire original classification checkpoint source: " + name)
        original[name] = take(row)
    strict = module(original["adapters.py"],
                    source_plan["files"]["repository/tests/r54_smallint_classify_v1/adapters.py"]["path"],
                    "_classification1799_original_strict_adapter")
'''
 e.one(e.raw[start:stop],block,'use genuine unchanged classification producer checkpoint instead of logical-not bank')
 start=e.raw.index(b'    output, relations = rewritten_sources(original)\n')
 stop=e.raw.index(b'    index = parse(take(actual_lock["source_index"]))\n',start)
 block='''    output, relations = rewritten_sources(original, bridges)
    output["PRODUCER_BINDING.json"] = enc(producer)
    need(output["ORIGINAL_INPUTS.json"] == original["ORIGINAL_INPUTS.json"]
         and len(parse(output["ORIGINAL_INPUTS.json"])) == 66,
         "all66 complete original repository inputs remain byte-for-byte unchanged")
    plan_raw = original["FIXED_PLAN.json"]
    fixtures = module(original["fixtures.py"],
                      source_plan["files"]["repository/tests/r54_smallint_classify_v1/fixtures.py"]["path"],
                      "_classification1799_unchanged_full_fixed_fixtures")
    cases = fixtures.prepare(Path(producer["repository"]))
    need(enc(cases.plan) == plan_raw and len(cases.legacy) == 731 and len(cases.added) == 1068
         and sum(len(r["actions"]) for r in cases.legacy) == 2193
         and sum(len(r["actions"]) for r in cases.added) == 3204
         and cases.ACTIONS == {1: "isnan", 2: "isinf", 3: "isfinite"}
         and enc(cases.legacy) == take(source_plan["case_files"]["ORIGINAL731_FIXED_INPUT.json"])
         and enc(cases.added) == take(source_plan["case_files"]["ADDITIONAL1068_FIXED_INPUT.json"]),
         "entire original731 and additive1068 ordered cases and all5397 calls")
'''
 e.one(e.raw[start:stop],block,'retain original66 inputs and entire three-operation populations')
 e.one('    flat, copied = {}, {}\n','    classification = B.complete_classification_bodies(controls, index, take)\n    flat, copied = {}, {}\n','verify complete22 current HIA bodies before output creation')
 e.one('"all_four_complete_original_source_data_inverses": relations,','"all_three_complete_original_source_interface_inverses": relations,','precise explicit interface relation inventory')
 e.one('"complete_original_native_comparison_source_unchanged": pin(original["native_compare.py"]),','"original_native_comparison_source": pin(original["native_compare.py"]),\n        "derived_native_comparison_source": pin(output["native_compare.py"]),\n        "complete_original_numerical_functions_unchanged": True,\n        "complete22_current_classification_bodies": classification,','state source derivation accurately without implying whole file unchanged')
 e.all('{"original": 731, "additional": 244, "total": 975}','{"original": 731, "additional": 1068, "total": 1799}','complete classification populations')
 a='''    need({n for n in original if output[n] != original[n]} == {
        "current_build.py", "runtime_support.py", "PRODUCER_BINDING.json", "ORIGINAL_INPUTS.json"},
        "exact four source/data changes, other eight complete checkpoint sources retained")'''
 b='''    need({n for n in original if output[n] != original[n]} == {
        "current_build.py", "runtime_support.py", "native_compare.py"},
        "exact three interface changes and seven complete unchanged checkpoint files")'''
 e.one(a,b,'closed original10 interface inventory')
 e.all('heptatorch.r54.logical-not','heptatorch.r54.smallint-classify','original numerical request and manifest schemas')
 e.one('all_original731_plus244_cases_preserved','all_original731_plus1068_cases_and5397_calls_preserved','complete classification population')
 e.one('"original_cases": 731, "additional_cases": 244, "total_cases": 975,','"original_cases": 731, "additional_cases": 1068, "total_cases": 1799,\n        "original_calls": 2193, "additional_calls": 3204, "total_calls": 5397,','whole classification calls in factory evidence')
 e.one('"copied_source_members": 110, "checkpoint_source_changes": 4,\n        "other_complete_checkpoint_sources_unchanged": 8,','"copied_source_members": 110, "checkpoint_source_changes": 3,\n        "other_complete_checkpoint_sources_unchanged": 7,','precise source interface counts')
 return finish(e)

def runner(core):
 e=Edit((I/'RUN_CI_NATIVE975.py').read_bytes());names(e)
 for name in ('replay_reference_binding','validate_reference_arguments','reference_readback'):
  current=fn(e.raw,name);before=fn(e.before,name)
  if current!=before:e.one(current,before,'retain unused complete original reference helper without semantic relabeling')
 constant(e,'NATIVE_FACTORY_PIN',tuple(pin(core['BIND_CI_CLASSIFICATION1799.py']).values()))
 active={n:pin(v)for n,v in core.items()if n in ('CI_CLASSIFICATION1799_AUTHORITY.py',
     'CI_CLASSIFICATION1799_PROVENANCE.py','CI_ADMISSION.py','CURRENT_NATIVE_AUTHORITY.py',
     'CLASSIFICATION_COMPLETE22_BODIES.json','CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json')}
 constant(e,'NATIVE_CONTROLS',{n:(p['bytes'],p['sha256'])for n,p in active.items()})
 e.one('complete unchanged 975-case native gate','complete original731/additional1068 classifier native gate','explicit complete three-operation gate')
 def output_function(s):
  return transform(s,[
   ('heptatorch.r54.logical-not.complete-native.v1','heptatorch.r54.smallint-classify.complete-native.v1'),
   ('PASS_ORIGINAL731_AND_ADDITIONAL244_LOGICAL_NOT_NATIVE_ACTUAL_TORCH','PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH'),
   ('report["cases"] == report["calls"] == 975','report["cases"] == 1799 and report["calls"] == 5397'),
   ('all975 genuine native cases','all1799 genuine native cases and5397 calls'),
   ('("additional", "additional244", 244)','("additional", "additional1068", 1068)'),
   ('result["cases"] == result["calls"] == count','result["cases"] == count and result["calls"] == 3 * count'),
   ('PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT','PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY'),
   ('legacy["success_calls"] == 731','legacy["success_calls"] == 2193'),
   ('legacy["output_first_unary_calls"] == 3','legacy["output_first_unary_calls"] == 9'),
   ('legacy["protocol_refusals"] == 30','legacy["protocol_refusals"] == 36'),
   ('legacy["allocation_refusals"] == 7','legacy["allocation_refusals"] == 21'),
   ('added["success_calls"] == 244 and added["protocol_refusals"] == 120','added["success_calls"] == 3204 and added["protocol_refusals"] == 144'),
   ('row["protocol_refusals"] == 30','row["protocol_refusals"] == 36'),
   ('len(added["allocation"]["failures"]) == len(added["allocation"]["recoveries"]) == 4','len(added["allocation"]["failures"]) == 12\n         and len(added["allocation"]["recoveries"]) == 4'),
   ('added["allocation"]["smaller_recovery_calls"] == 4','added["allocation"]["smaller_recovery_calls"] == 12'),
   ('all244 actual integer comparisons,120 refusals and four allocation refusals/recoveries','all1068 integer cases/3204 calls,144 refusals and12 allocation refusals/four recoveries'),
   ('"all975_cases_and_calls": True','"all1799_cases_and5397_calls": True')])
 e.function('complete_numerical_outputs',output_function,'all complete original classification result predicates without reduced population')
 def main_function(s):
  s=transform(s,[
   ('len(cases.added) == 244','len(cases.added) == 1068\n             and sum(len(r["actions"]) for r in cases.legacy) == 2193\n             and sum(len(r["actions"]) for r in cases.added) == 3204\n             and cases.ACTIONS == {1: "isnan", 2: "isinf", 3: "isfinite"}'),
   ('original975','original1799'),
   ('"original_cases": 731, "additional_cases": 244, "total_cases": 975,','"original_cases": 731, "additional_cases": 1068, "total_cases": 1799,\n            "original_calls": 2193, "additional_calls": 3204, "total_calls": 5397,'),
   ('PASS_ORIGINAL731_ADDITIONAL244_GENUINE_CI_NATIVE_TORCH_COMPARISON','PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON'),
   ('cases=975, calls=975','cases=1799, calls=5397'),
   ('complete_original_native_source_unchanged=True','complete_original_numerical_functions_unchanged=True,\n            complete_original_source_interface_relations_replayed=True')])
  a='''        declaration = parse(bind(repository / "tests/rankn_logical_not_v2/REFERENCE_ENVIRONMENT.json"))
        python = declaration["python"]'''
  b='''        producer = parse(bind(compare / "PRODUCER_BINDING.json"))
        producer_report = producer["report"]
        prepared = parse(bind(Path(producer_report["path"]),
                              (producer_report["bytes"], producer_report["sha256"])))
        ready_row = prepared["files"]["READY.json"]
        ready = parse(bind(Path(ready_row["path"]), (ready_row["bytes"], ready_row["sha256"])))
        need(ready["schema"] == "heptatorch.r54.smallint-classify.reference-requests.v1"
             and len(ready["roles"]) == 2
             and [(r["role"], r["cases"], r["calls"], r["ready"]) for r in ready["roles"]]
                 == [("original731", 731, 2193, True), ("additional1068", 1068, 3204, True)]
             and ready["roles"][0]["python"] == ready["roles"][1]["python"],
             "same genuine live reference interpreter and all original role populations")
        python = ready["roles"][0]["python"]'''
  return transform(s,[(a,b)])
 e.function('main',main_function,'same live original references and complete native1799 execution')
 for name in ('need','identity','plain_path','version','read','parse','save','duration_seconds','child',
              'load_pinned_module','replay_reference_binding','validate_reference_arguments',
              'pure_readback_guard','complete_tree','reference_readback'):
  assert fn(e.before,name)==fn(e.raw,name),('original unchanged runner helper',name)
 return finish(e)

def native_pipeline(core):
 e=Edit((I/'RUN_CI_NATIVE975_PIPELINE.py').read_bytes());names(e)
 constant(e,'NATIVE_CONTROLS',{n:pin(v)for n,v in core.items()if n.endswith('.py')})
 e.one('entire unchanged classification1799 population','entire original1799-case/5397-call classification population','explicit classifier population')
 e.one('heptatorch.classification1799.complete975-reference-pipeline.v1','heptatorch.classification1799.complete-reference-pipeline.v1','same current reference schema')
 e.one('PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES','PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES','complete genuine classification reference status')
 e.one('reference["cases"] == reference["calls"] == 975','reference["cases"] == 1799 and reference["calls"] == 5397','complete reference case/call population')
 e.all('{"original": 731, "additional": 244, "total": 975}','{"original": 731, "additional": 1068, "total": 1799}','distinct complete classification population')
 e.one('PASS_ORIGINAL731_ADDITIONAL244_GENUINE_CI_NATIVE_TORCH_COMPARISON','PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON','actual full native stage status')
 e.one('result["cases"] == result["calls"] == 975','result["cases"] == 1799 and result["calls"] == 5397','complete actual native case/call population')
 e.one('result["complete_original_native_source_unchanged"] is True','result["complete_original_numerical_functions_unchanged"] is True\n             and result["complete_original_source_interface_relations_replayed"] is True','precise original whole numerical functions and full source-interface derivation')
 e.one('PASS_COMPLETE975_GENUINE_CI_NATIVE_TORCH_COMPARISON','PASS_COMPLETE1799_GENUINE_CI_NATIVE_TORCH_COMPARISON','whole successful native route identity')
 e.one('cases=975, calls=975','cases=1799, calls=5397','complete recorded case/call population')
 for name in ('need','identity','whole','save','read_result'):assert fn(e.raw,name)==fn(e.before,name)
 return finish(e)

def prepare_core():
 originals,checkpoint_sources,checkpoint_relation=checkpoint()
 report=json.loads(Path('/workspace/heptatorch-root-integer-classification-v2/actual-current-model-v1/CURRENT_COMPLETE_BINDINGS.json').read_bytes())
 bodies=enc(report['current_model_bodies']);assert len(report['current_model_bodies'])==22
 a,ar=authority(bodies);p,pr=provenance()
 bridges={'CI_CLASSIFICATION1799_AUTHORITY.py':a,'CI_CLASSIFICATION1799_PROVENANCE.py':p,
          'CI_ADMISSION.py':(I/'CI_ADMISSION.py').read_bytes(),
          'CURRENT_NATIVE_AUTHORITY.py':(I/'native_authority.py').read_bytes(),
          'CLASSIFICATION_COMPLETE22_BODIES.json':bodies,
          'CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json':checkpoint_relation}
 f,fr=factory(originals,checkpoint_relation,bridges)
 core={**bridges,'BIND_CI_CLASSIFICATION1799.py':f}
 r,rr=runner(core);core['RUN_CI_CLASSIFICATION1799.py']=r
 p,pr2=native_pipeline(core);core['RUN_CI_CLASSIFICATION1799_PIPELINE.py']=p
 files={**core,
        'CLASSIFICATION1799_AUTHORITY_COMPLETE_INVERSE.json':ar,
        'CLASSIFICATION1799_PROVENANCE_COMPLETE_INVERSE.json':pr,
        'CLASSIFICATION1799_FACTORY_COMPLETE_INVERSE.json':fr,
        'CLASSIFICATION1799_RUNNER_COMPLETE_INVERSE.json':rr,
        'CLASSIFICATION1799_NATIVE_PIPELINE_COMPLETE_INVERSE.json':pr2}
 O.mkdir(exist_ok=True)
 for name,raw in files.items():(O/name).write_bytes(raw)
 (O/'CORE_PREPARATION_REPORT.json').write_bytes(enc({'files':{n:pin(v)for n,v in files.items()},
     'original_checkpoint_files':{n:pin(v)for n,v in originals.items()},
     'source_changes':3,'unchanged_checkpoint_files':7,'original_cases':731,'additional_cases':1068,
     'original_calls':2193,'additional_calls':3204,'local_full_source_derivations_replayed':True,
     'environment_executed':False,'native_executed':False,'numerical_qualification':None}))
 return files

if __name__=='__main__':
 result=prepare_core();print(json.dumps({n:pin(v)for n,v in result.items()},sort_keys=True))
