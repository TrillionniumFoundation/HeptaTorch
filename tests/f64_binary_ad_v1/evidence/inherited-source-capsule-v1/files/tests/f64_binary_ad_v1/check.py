#!/usr/bin/env python3
"""Complete frozen source/inverse and literal-reference checks, with no native execution."""
import argparse,ast,copy,gzip,json,re,sys,textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,cases,derive,engine,model,reader,paired_readback,run,gate_stage,observe_build

def corruption_controls(rows,observed):
 tests=[]
 def reject(label,mutate):
  altered=copy.deepcopy(observed);mutate(altered)
  try:reader.validate_rows(rows,altered)
  except (ValueError,KeyError,IndexError,TypeError):tests.append(label)
  else:raise ValueError("accepted actual reference corruption: "+label)
 reject("original ordered case identity",lambda x:x[0].update(id=99))
 reject("complete population census",lambda x:x.pop())
 reject("observer-induced Version",lambda x:x[0]["initial"]["left"].update(raw_version_after_snapshot=1))
 reject("lost second input gradient",lambda x:x[0]["results"][0]["after"].update(right_gradient=None))
 reject("actual seed mutation",lambda x:x[0]["held_seeds_after"][0]["snapshot"].update(version=1))
 reject("wrong retained target identity",lambda x:x[1]["initial"]["target"]["identity"].update(retains_grad=False))
 reject("lost first held gradient",lambda x:x[0]["held_gradient_creation"].pop())
 reject("lost final held gradient",lambda x:x[0]["held_gradients_after"].pop())
 reject("hidden parent variable not released",lambda x:x[60]["results"][0].update(public_variables_after=[True,True]))
 reject("Saved error became a success",lambda x:x[72]["results"][-1].update(status="success"))
 reject("missing actual Saved exception",lambda x:x[72]["results"][-1].update(message="another error"))
 reject("shared parent reference diverged",lambda x:x[36]["results"][0]["after"].update(right_gradient=None))
 binding.need(len(tests)==12,"all independent actual-reference corruptions rejected")
 return tests

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--output",type=Path,required=True)
 p.add_argument("--observations",type=Path)
 p.add_argument("--reference",type=Path)
 p.add_argument("--aggregate",type=Path)
 a=p.parse_args();binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"source-only isolated interpreter")
 paths=binding.source_paths();before={str(path):binding.identity(path) for path in paths}
 lock=binding.source_spec()
 for relative,expected in lock["own_pins"].items():binding.need(binding.identity(HERE/relative)==expected,"every complete authored file fixed before any source check")
 for path in paths:
  if path.suffix==".py":compile(binding.read(path),str(path),"exec",dont_inherit=True,optimize=0)
 original=binding.read(binding.ROOT/"tests/f64_inplace_ad_saved_v2/adapter.py")
 old=next(n for n in ast.walk(ast.parse(original)) if isinstance(n,ast.FunctionDef) and n.name=="initial_or_original_pages")
 current=binding.read(HERE/"model.py")
 new=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef) and n.name=="initial_or_original_pages")
 binding.need(textwrap.dedent(ast.get_source_segment(original.decode(),old))==ast.get_source_segment(current.decode(),new),"entire original eight-table initialOwner control helper")
 proof=dict(schema="heptatorch.f64-binary-ad3161.complete-source-check.v1",status="PASS_COMPLETE_SOURCE_ONLY",source_inputs=before,
  whole_binding_inverse=binding.BINDING_DERIVATION,whole_pair_inverse=paired_readback.DERIVATION,
  whole_model_inverse=model.DERIVATION,whole_reader_inverse=reader.DERIVATION,whole_run_inverse=run.DERIVATION,
  whole_resource_inverse=gate_stage.DERIVATION,whole_observation_inverse=observe_build.DERIVATION,
  actual_cases=96,new_domain_cases=84,old_single_grad_controls=8,deferred_broadcast_observations=4,
  all84_descriptor_words_and8_tables_retained=True,original_resource_thresholds_unchanged=True,
  native_executed=False,Torch_executed=False,numerical_qualification=False)
 rows=cases.cases()
 if a.observations:
  raw=binding.read(a.observations);lines=gzip.decompress(raw).splitlines(keepends=True)
  binding.need(len(lines)==96 and all(line.endswith(b"\n") for line in lines),"entire actual ordered gzip/CRC/EOF")
  observed=[json.loads(line) for line in lines]
  proof["actual_literal_readback"]=dict(observations=binding.identity(a.observations),counts=reader.validate_rows(rows,observed),controls=corruption_controls(rows,observed))
 if a.reference:
  actual_rows,observed,custody=reader.read_reference(a.reference)
  binding.need(actual_rows==rows,"whole current literal population equals actual physical reference")
  proof["actual_complete_reference_custody"]=custody
  proof["actual_reference_corruptions"]=corruption_controls(rows,observed)
 if a.aggregate:
  raw=binding.read(a.aggregate,binding.SOURCE);contract=json.loads(binding.read(HERE/"protocol-contract.json"));source=raw.decode();records={}
  for name,expected in contract["complete_original_functions"].items():
   matches=re.findall(r"(?m)^fn "+re.escape(name)+r"\([\s\S]*?^end\n",source)
   binding.need(len(matches)==1 and derive.pin(matches[0].encode())==expected,"exact current complete original public protocol body: "+name)
   records[name]=expected
  proof["actual_complete_candidate_protocols"]=dict(source=binding.identity(a.aggregate),whole_functions=records,
   fill_request=contract["fill_request"],native_executed=False)
 after={str(path):binding.identity(path) for path in paths};binding.need(before==after,"all original complete source bytes unchanged")
 proof["all_inputs_unchanged"]=True;binding.save(a.output,proof)
 print(json.dumps({k:proof[k] for k in ("status","actual_cases","all_inputs_unchanged","native_executed","Torch_executed")}),flush=True)
if __name__=="__main__":main()
