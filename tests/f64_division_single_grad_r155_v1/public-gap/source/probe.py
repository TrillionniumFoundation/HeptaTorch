#!/usr/bin/env python3
"""Observe the existing image's public one-gradient division route; no Torch execution."""
import argparse,hashlib,json,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise ValueError(message)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config-sha256",required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized observer")
 cr=(HERE/"config.json").read_bytes();need(pin(cr)["sha256"]==a.config_sha256,"whole frozen configuration");C=json.loads(cr)
 need(pin(Path(__file__).read_bytes())==C["probe"],"whole frozen public probe")
 inputs={str(HERE/"config.json"):pin(cr),str(Path(__file__)):C["probe"]}
 def frozen(name,wanted):
  path=HERE/name;raw=path.read_bytes();need(pin(raw)==wanted,"whole fixed probe source "+name);inputs[str(path)]=wanted;return raw
 basis=json.loads(frozen("basis-cases96.json",C["basis"]));cases_raw=frozen("cases.json",C["cases"]);cases=json.loads(cases_raw)
 projected=[]
 for i,original in enumerate(C["original_ids"]):
  row=json.loads(json.dumps(basis[original]));need(row["id"]==original and row["scope"]=="unchanged_single_grad_route_control","original explicit single-gradient controls")
  row.update(id=i,name="div/"+row["name"].split("/",1)[1],operation="div",operation_selector=4);projected.append(row)
 need(cases==projected and len(cases)==4 and len({r["name"] for r in cases})==4,"only four literal operation projections")
 for row in cases:
  need(row["requires_grad"] in ([True,False],[False,True]) and not row["shared_parent"] and row["tensors"][0]["shape"]==row["tensors"][1]["shape"],"same shape, exactly one original grad flag")
 probe=Path(C["original_probe"]);need(pin((probe/"runtime-config.json").read_bytes())==C["original_runtime_config"],"unchanged original complete div48 binding")
 sys.path.insert(0,str(probe))
 import binding,run,engine
 args=argparse.Namespace(**{k:Path(v) for k,v in binding.config()["arguments"].items()})
 out=HERE/"actual";out.mkdir(parents=True,exist_ok=False)
 sources=run.capture_sources(out);bound=binding.bind(args);binding.save(out/"complete-cold-before.json",bound)
 native,wire=binding.native_modules();Live,Replay=run.transport(native);old=engine.original_engine()
 phases={};failures=[]
 def execute(n,spec):
  generator,rng=n.begin();tokens=[];snapshots=[];controls=[]
  for side,(tensor,requires) in enumerate(zip(spec["tensors"],spec["requires_grad"],strict=True)):
   raw=bytes.fromhex(tensor["physical_hex"]);shape=tensor["shape"];strides=tensor["strides"]
   words=[4,len(shape),tensor["offset"],len(raw)//8,*shape,*strides];cfg=struct.pack("<"+"Q"*len(words),*words)
   commands=[(147,1,1,wire.Payload(cfg),len(cfg),wire.Payload(raw),len(raw),0)]
   if requires:commands.append((202,1,1,wire.reference(1)))
   controls.append(old.refusal(n,wire.packet([*commands,engine.UNKNOWN]),4,"original literal factory and grad-enable prefix",True))
   status,response,_,_=n.issue(wire.packet(commands));n.check("original whole factory status",status,0)
   n.check("original whole factory response opcodes",[r["opcode"] for r in response],[147]+([202] if requires else []))
   token=response[0]["value"];tokens.append(token);observed,_=n.tensor(token)
   n.check("actual original single grad flag",observed["requires_grad"],requires)
   n.check("actual original shape",observed["shape"],shape);n.check("actual original strides",observed["strides"],strides)
   n.check("actual original storage",observed["storage"],raw);n.check("actual original offset",observed["storage_offset"],tensor["offset"])
   snapshots.append(observed)
  command=(2,4,*tokens)
  controls.append(old.refusal(n,wire.packet([command]),5,"current public same-shape one-gradient division refusal",True))
  controls.append(old.refusal(n,wire.packet([command,engine.UNKNOWN]),5,"same public division refusal precedes unknown suffix",True))
  for token,wanted in zip(tokens,snapshots,strict=True):n.check("entire created tensor unchanged after refusal",n.tensor(token)[0],wanted)
  for token in tokens:
   controls.append(old.refusal(n,wire.packet([(41,token),engine.UNKNOWN]),4,"original release prefix rollback",True))
   n.one(41,token);controls.append(old.refusal(n,wire.packet([(96,token,0)]),1,"original stale capability refusal"))
  n.end(generator,rng)
  return dict(id=spec["id"],original_id=C["original_ids"][spec["id"]],name=spec["name"],requires_grad=spec["requires_grad"],
   observed_public_forward_status=5,whole_Owner_and_mapping_rollback=True,all_original_inputs_unchanged=True,
   numerical_PyTorch_equivalence_claimed=False,backward_executed=False,controls=controls,checks=n.checks)
 for phase,Session in (("native",Live),("replay",Replay)):
  if phase=="replay" and failures:break
  records=[]
  for i,spec in enumerate(cases):
   directory=out/"native"/("case-%03d"%i)
   session=Session(args.binary,wire,directory,binding.read);n=native.Observer(session,wire,{})
   try:result=execute(n,spec)
   except BaseException as exc:
    result=dict(id=i,status="FAIL_PUBLIC_GAP_OBSERVATION",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc());failures.append(result)
   finally:stream=session.finish()
   record=dict(result=result,transport=stream);records.append(record)
   if phase=="replay":need(record==phases["native"][i],"complete original raw replay equality")
   binding.save(out/phase/("result-%03d.json"%i),record)
  phases[phase]=records
 run.check_sources(out,sources);after=binding.bind(args);binding.save(out/"complete-cold-after.json",after);need(after==bound,"whole original source and both cold trees unchanged")
 for name,wanted in inputs.items():need(pin(Path(name).read_bytes())==wanted,"all exact new probe inputs unchanged")
 report=dict(schema="heptatorch.f64-single-grad-div.public-route-gap.r155.v1",
  status="FAIL_PUBLIC_GAP_OBSERVATION_RETAINED" if failures else "OBSERVED_FOUR_PUBLIC_SINGLE_GRAD_DIVISION_REFUSALS_AND_COMPLETE_RAW_REPLAY",
  source_sha256=binding.SOURCE,native_sha256=bound["native_sha256"],cases=4,original_ids=C["original_ids"],cases_pin=C["cases"],
  phases=phases,failures=failures,source_files=sources,probe_inputs=inputs,
  frames=sum(r["transport"]["frames"] for r in phases.get("native",[])),owner_reads=sum(r["transport"]["owner_reads"] for r in phases.get("native",[])),
  native_executed=True,Torch_executed=False,numerical_qualification_claimed=False,full_pytorch_rewrite_complete=False,
  all_source_and_cold_inputs_reread=True,previous_div48_artifacts_modified=False)
 binding.save(out/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","cases","frames","owner_reads","source_sha256","native_sha256")}),flush=True)
 return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
