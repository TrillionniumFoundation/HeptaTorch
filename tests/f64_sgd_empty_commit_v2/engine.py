"""Observe empty-gradient SGD against actual Torch, with complete Owner equality."""
import struct
import owner_commit
import binding
UNKNOWN=((1<<64)-1,0,0,0,0,0,0,0)
def factory(wire,snapshot):
 raw=bytes.fromhex(snapshot["physical_hex"])
 words=[4,len(snapshot["shape"]),snapshot["offset"],len(raw)//8,*snapshot["shape"],*snapshot["strides"]]
 config=struct.pack("<"+"Q"*len(words),*words)
 return (147,1,1,wire.Payload(config),len(config),wire.Payload(raw),len(raw),0)
def execute(n,native,sample,actual):
 original=binding.original_engine();model=binding.original_model()
 generator,rng=n.begin();controls=[];events=[];indices=[]
 parameter_expected,alias_expected=actual["initial"]["parameter"],actual["initial"]["alias"]
 def prefix(commands,label):
  controls.append(original.refusal(n,n.wire.packet([*commands,UNKNOWN]),4,label,True))
 def observe(token,expected,label):
  node=original.public(n,token,expected,label)
  n.check("all absent gradient words: "+label,[node[45],node[48],node[49]],[0,0,0])
  n.check("leaf history remains absent: "+label,node[5],0)
  n.check("complete native audit: "+label,n.one(53)["value"],1)
  return node
 commands=[factory(n.wire,parameter_expected["snapshot"])]
 if sample["requires_grad"]:commands.append((202,1,1,n.wire.reference(1)))
 prefix(commands,"whole parameter factory and optional gradient flag prefix")
 status,records,_,_=n.issue(n.wire.packet(commands))
 n.check("whole literal direct leaf accepted",status,0)
 n.check("complete factory response sequence",[r["opcode"] for r in records],[147,202] if sample["requires_grad"] else [147])
 parameter=records[0]["value"];parameter_node=observe(parameter,parameter_expected,"initial parameter");indices.append(parameter_node[8])
 prefix([(19,parameter)],"detached shared-storage alias prefix")
 alias=n.one(19,parameter)["value"];alias_node=observe(alias,alias_expected,"initial alias");indices.append(alias_node[8])
 n.check("different public objects",alias!=parameter,True)
 n.check("actual shared Storage and Version",list(alias_node[27:29]),list(parameter_node[27:29]))
 authority=(parameter,parameter_node[27],parameter_node[28],parameter_node[40])
 alias_authority=(alias,alias_node[27],alias_node[28],alias_node[40])
 for index,event in enumerate(actual["results"]):
  n.check("complete literal action order",event["action"],sample["actions"][index])
  n.check("actual Torch before state",event["before"],actual["initial"])
  n.check("actual Torch after state",event["after"],actual["initial"])
  request=(9,parameter,sample["lr_word"]);prefix([request],"SGD step%d successful prefix"%index)
  maps=n.s.maps();status,records,before,after=n.issue(n.wire.packet([request]))
  n.check("actual successful SGD status",status,event["native_status"])
  n.check("exact one SGD response",[(r["opcode"],r["value"],r["payload"]) for r in records],[(9,1,b"")])
  commit=owner_commit.check(n,before,after,maps,n.s.maps())
  pn=observe(parameter,event["after"]["parameter"],"step%d parameter"%index)
  an=observe(alias,event["after"]["alias"],"step%d alias"%index)
  n.check("same parameter capability Storage Version incarnation",(parameter,pn[27],pn[28],pn[40]),authority)
  n.check("same alias capability Storage Version incarnation",(alias,an[27],an[28],an[40]),alias_authority)
  events.append(dict(action=event["action"],actual_Torch_status=event["status"],complete_Owner_bytes_and_extent_unchanged=True,
   complete_successful_Owner_commit=commit,all_non_Owner_mappings_unchanged=True,all_parameter_and_alias_bytes_and_Versions_unchanged=True,
   owner_before=binding.pin(before["bytes"]),owner_after=binding.pin(after["bytes"])))
 prefix([(41,parameter)],"parameter release prefix");n.one(41,parameter)
 controls.append(original.refusal(n,n.wire.packet([(96,parameter,0)]),1,"released parameter capability",True))
 observe(alias,actual["alias_after_parameter_release"],"alias survives whole parameter release")
 prefix([(41,alias)],"alias release prefix");n.one(41,alias)
 controls.append(original.refusal(n,n.wire.packet([(96,alias,0)]),1,"released alias capability",True))
 n.end(generator,rng)
 memory=native.Memory(n.s.owner()["bytes"]);expected={kind:{} for kind in range(1,9)}
 model.page_rows(memory,expected)
 for kind in range(1,9):n.check("only exact descriptor support remains in table%d"%kind,model.live_rows(memory,kind),expected[kind])
 for index in indices:n.check("every complete public descriptor reclaimed",model.indexed(memory,index)[38],0)
 n.check("exact complete SGD event census",len(events),3)
 n.check("complete successful-prefix rollback census",sum(c["status"]==4 for c in controls),7)
 n.check("complete stale-capability census",sum(c["status"]==1 for c in controls),2)
 return dict(id=sample["id"],status="PASS_EMPTY_GRADIENT_SGD_CASE",actual_sgd_calls=3,events=events,controls=controls,checks=n.checks,
  every_successful_SGD_all_Owner_bytes_and_non_Owner_mappings_unchanged=True,terminal_all8_live_tables_and_complete_descriptors_checked=True,
  expected_numerical_values_or_layouts_calculated_by_host=False)
