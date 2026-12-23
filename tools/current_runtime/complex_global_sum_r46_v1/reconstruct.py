import argparse
from pathlib import Path
exec(compile((Path(__file__).absolute().parent/"common.py").read_bytes(),str(Path(__file__).absolute().parent/"common.py"),"exec"))

p=argparse.ArgumentParser(description="Reconstruct the exact Complex global sum source from SGD-v2 source60 and codec client14")
p.add_argument("--parent-source",required=True);p.add_argument("--parent-client14",required=True);p.add_argument("--output",required=True);p.add_argument("--source-inputs-sha256",required=True)
a=p.parse_args();C=inputs(a.source_inputs_sha256);O=Path(a.output).absolute();need(not O.exists(),"fresh output");O.mkdir(parents=True)
base=Path(a.parent_source).absolute();client=Path(a.parent_client14).absolute();tree(base,C["parent_source60"]);tree(client,C["client14"])
par=put(O/"bindings"/"parent-source.json",enc({"after":C["parent_source60"],"limits":C["limits"],"external_calls_after":C["parent_external_calls"]}))
cp=put(O/"bindings"/"parent-client.json",enc({"candidate_client":str(client),"client_after":C["client14"]}))
q={"output":str(O/"actual"),"base":str(base),"parent":par,"client_proof":cp,"changes":{n:{side:bind(ROOT/name).decode()for side,name in v.items()}for n,v in C["transforms"].items()},"helper":bind(ROOT/"patch/complex_sum_all_r46_v1.hepta").decode(),"controller":bind(ROOT/"source_controller.py").decode(),"retained_prior_failure":C["retained_prior_failure"]}
put(O/"REQUEST.json",enc(q));proc=run("source",ROOT/"source_controller.py",q,O)
need(proc["exit_code"]==0,"actual source derivation")
P,ref=proof(O/"actual"/"SOURCE_PROOF.json")
need(P["after"]==C["source61"]and P["before"]==C["parent_source60"]and P["client_after"]==C["client14"],"complete expected identities")
need(P["whole61_to60_inverse"]and P["all_other_function_bodies_ABIs_owners_unchanged"]and P["client14_unchanged"],"whole inverse predicates")
tree(Path(P["candidate"]),C["source61"]);tree(O/"actual"/"reverse-source",C["parent_source60"]);tree(Path(P["client14"]),C["client14"])
finish(O,{"status":"PASS_PUBLIC_SOURCE61_AND_REVERSE60","source_proof":ref,"process":proc,"functions":4069,"units":43,"external_calls":20642,"full_pytorch_rewrite_complete":False})
