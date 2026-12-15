#!/usr/bin/env python3
"""Compare captured owned-SGD exceptions with separately executed frozen Torch96."""
import argparse,gzip,hashlib,importlib.util,json,struct,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE_SHA="7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42"
BRANCH_SHA="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA="7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
    p=Path(path).absolute();raw=p.read_bytes()
    return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def packed(values):return struct.pack("<"+"Q"*len(values),*values)
def words(raw):
    need(len(raw)%8==0,"whole protocol words");return list(struct.unpack("<"+"Q"*(len(raw)//8),raw))
def config(sample):
    return [sample[k+"_f32_bits"] for k in ("lr","momentum","dampening","weight_decay")]+[int(sample["nesterov"]),int(sample["maximize"])]
def read_reference(directory,fixtures):
    report=json.loads((directory/"report.json").read_text())
    need(report["schema"]=="heptatorch.typed-owned-sgd-captured.actual-reference.v1"
        and report["status"]=="PASS_ACTUAL_TORCH_CAPTURED_SGD_REFERENCE96"
        and report["actual_torch_executed"] and not report["native_executed"]
        and not report["arithmetic_model_executed"] and report["cases"]==96,"whole separately executed actual Torch96")
    need(report["torch_version"]=="2.15.0+cpu" and report["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        and report["cpu_capability"]=="AVX2","fixed actual Torch build/CPU")
    need(report["exact_official_wheel_and_installed_members_verified"]
        and report["immutable_members_before_after_equal"] and report["immutable_installed_members"]==12567,
        "complete immutable official member custody")
    need((directory/"installed-before.json").read_bytes()==(directory/"installed-after.json").read_bytes(),
        "whole official before/after member inventories")
    need(report["wheel"]==dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
        and report["all_inputs_rechecked"]["wheel_bytes"]==209530490,"whole pinned wheel rechecked")
    for relative,pin in report["source_files"].items():
        need(sha((ROOT/relative).read_bytes())==pin,"unchanged actual producer "+relative)
    raw=(directory/"observations.jsonl.gz").read_bytes()
    need(dict(bytes=len(raw),sha256=sha(raw))==report["observations"],"whole original actual observations")
    rows=[json.loads(line) for line in gzip.decompress(raw).splitlines()]
    samples=fixtures.cases()
    need(len(rows)==len(samples)==96 and fixtures.digest(samples)==fixtures.FROZEN_SHA256==report["population_sha256"],
        "complete frozen captured96 population")
    for sample,row in zip(samples,rows):
        need(row["input"]==sample and row["input_sha256"]==fixtures.digest(sample)
            and row["actual_torch_executed"] and not row["native_executed"] and not row["arithmetic_model_executed"]
            and row["status"]=="OBSERVED_ACTUAL_TORCH_CAPTURED_TYPED_SGD","exact unmodified actual case")
        need([e["label"] for e in row["events"]]==fixtures.LABELS and len(row["steps"])==4,"complete actual schedule")
    return samples,rows,dict(report=identity(directory/"report.json"),observations=identity(directory/"observations.jsonl.gz"),
        population_sha256=fixtures.FROZEN_SHA256)

def make_case(base,client):
    class Case(base.Case):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.specs={p["name"]:p for p in self.sample["parameters"]}
            self.active={name:None for name in self.specs};self.serial={name:0 for name in self.specs}
            self.optimizer=None;self.buffer_roles={};self.stable={};self.state_order=[]
            self.states={name:dict(present=False,fields=None,buffer_role=None) for name in self.specs}
            self.state_inventory=[];self.steps=[];self.mismatches=[];self.locations={}
            for gi,group in enumerate(self.sample["groups"]):
                for oi,name in enumerate(group["parameters"]):self.locations.setdefault(name,(gi,oi))
        def tensor(self,role,spec,raw,strides=None,offset=0):
            geo=base.geometry(spec["dtype"],spec["shape"],strides or spec["strides"],offset,len(raw)//2)
            result,=self.call([(147,1,1,self.wire.Payload(geo),len(geo),self.wire.Payload(raw),len(raw),0)],"create-"+role)
            need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),"distinct real Tensor")
            self.tokens[role]=result["value"]
        def adview(self,role,name):
            spec=self.specs[name];geo=base.geometry(spec["dtype"],spec["shape"],spec["strides"],0,spec["count"])
            result,=self.call([(211,1,1,self.tokens["parameter:"+name],self.wire.Payload(geo),len(geo),0,0)],"create-"+role)
            need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),"distinct real parameter view")
            self.tokens[role]=result["value"]
        def setup(self):
            self.call([],"initialize")
            for name,spec in self.specs.items():
                role="parameter:"+name;self.tensor(role,spec,bytes.fromhex(spec["parameter_raw16"]))
                result,=self.call([(202,1,1,self.tokens[role],0,0,0,0)],"requires-grad-"+name)
                need(result["value"]==self.tokens[role] and not result["payload"],"same actual leaf")
                self.adview("alias:"+name,name)
            groups=[len(self.sample["groups"])];total=0
            for group in self.sample["groups"]:
                groups += [len(group["parameters"]),63,*config(group["config"]),*[self.tokens["parameter:"+n] for n in group["parameters"]]]
                total+=len(group["parameters"])
            result,=self.call([(71,3,self.wire.Payload(packed(config(self.sample["defaults"]))),
                self.wire.Payload(packed(groups)),0,0,0,0)],"create-owned-optimizer")
            need((result["value"]>>24)&255==8 and words(result["payload"])==[len(self.sample["groups"]),total,len(self.specs),total-len(self.specs)],
                "exact real kind3 group/occurrence/key/duplicate inventory")
            self.optimizer=result["value"]
        def command(self):return client.captured_request(self.optimizer)
        def bad(self):return (229,1,99,next(self.tokens[k] for k in self.tokens if k.startswith("parameter:")),0,0,0,0)
        def controls(self):
            cmd=self.command()
            self.call([(72,self.optimizer,2,0,0,0,0,0)],"invalid-captured-mode",error=7)
            for index in range(3,8):
                request=list(cmd);request[index]=1
                self.call([tuple(request)],"invalid-captured-reserved-"+str(index),error=7)
        def bind(self,names,label):
            for name in names:
                need(self.active[name] is None,"fresh real binding")
                spec=self.specs[name];raw=bytes.fromhex(spec["gradient_raw16"])
                data=bytearray(b"\x55\x35"*(2*spec["count"]+1))
                for at in range(spec["count"]):data[2*(1+2*at):2*(2+2*at)]=raw[2*at:2*at+2]
                self.tensor("seed:"+name,spec,bytes(data),[2]+[1]*(spec["rank"]-1),1)
                self.adview("backward:"+name,name)
                self.ack([(220,1,1,self.tokens["backward:"+name],self.tokens["seed:"+name],1,0,0)],label+"-backward-"+name)
                result,=self.call([(220,1,2,self.tokens["parameter:"+name],0,0,0,0)],label+"-publish-gradient-"+name)
                need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),"distinct retained actual gradient")
                role="gradient:"+name+":"+str(self.serial[name]);self.serial[name]+=1
                self.tokens[role]=result["value"];self.gradients.append(role);self.active[name]=role
                self.ack([(211,1,4,self.tokens.pop("backward:"+name),0,0,0,0),
                    (147,1,5,self.tokens.pop("seed:"+name),0,0,0,0)],label+"-release-seed-view-"+name)

        def publish_states(self,label):
            if self.optimizer is None:return
            observed={}
            for name in self.specs:
                gi,oi=self.locations[name]
                result,=self.call([(76,self.optimizer,gi,oi)],label+"-state-"+name,readonly=True)
                inv=words(result["payload"])
                need(len(inv)==4 and result["value"]==inv[1] and inv[1] in (0,1),"explicit absent/empty/momentum state inventory")
                role=None
                if inv[2]:
                    need(inv[1]==1,"buffer requires real state key")
                    pub,=self.call([(77,self.optimizer,gi,oi,0)],label+"-publish-buffer-"+name,readonly=bool(inv[3]))
                    need(pub["value"] and not pub["payload"] and (not inv[3] or inv[3]==pub["value"]),"stable actual buffer publication")
                    role=self.buffer_roles.get(inv[2])
                    if role is None:
                        need(pub["value"] not in self.tokens.values(),"new actual state object")
                        role="momentum:"+str(len(self.buffer_roles));self.buffer_roles[inv[2]]=role;self.tokens[role]=pub["value"]
                        rank=self.specs[name]["rank"]
                        view,=self.call([(159,1,2,pub["value"],self.wire.Payload(packed(list(range(rank)))),rank,0,0)],label+"-identity-state-view-"+name)
                        need(view["value"] and not view["payload"] and view["value"] not in self.tokens.values(),"distinct real retained state view")
                        self.tokens["view:"+role]=view["value"]
                    else:need(self.tokens[role]==pub["value"],"exact retained state Tensor identity")
                else:
                    need(inv[3]==0,"no public buffer for absent/empty state")
                    pub,=self.call([(77,self.optimizer,gi,oi,0)],label+"-empty-buffer-"+name,readonly=True)
                    need(pub["value"]==0 and not pub["payload"],"absent/empty buffer publication stays None")
                observed[name]=dict(present=bool(inv[1]),fields=(["momentum_buffer"] if role else []) if inv[1] else None,buffer_role=role)
                self.state_inventory.append(dict(event=label,parameter=name,words=inv))
            for group in self.sample["groups"]:
                for name in group["parameters"]:
                    if observed[name]["present"] and name not in self.state_order:self.state_order.append(name)
            self.states=observed
        def physical(self,label):
            memory=self.observer.Memory(self.owner(label)["bytes"])
            values={name:self.borrowed.decode(memory,token,True,self.observer) for name,token in self.tokens.items()}
            return memory,values
        def images(self,physical):
            node_names={v["node"]:name for name,v in physical.items()};result={}
            for name,value in physical.items():
                n=value["descriptor"];identity_key=(value["node"],n[40],n[27],n[28])
                self.stable.setdefault(name,identity_key)
                need(self.stable[name]==identity_key,"retained Tensor/Storage/Version identity "+name)
                result[name]=dict(self.image(value),identity_stable=True,base_role=node_names[n[80]] if n[83] else None,
                    storage_alias_class=min(k for k,v in physical.items() if v["descriptor"][27]==n[27]))
            return result
        def compare(self,label,actual,expected):
            if actual==expected:return
            def visit(path,a,b):
                if type(a)!=type(b):self.mismatches.append(dict(event=label,field=path,actual=a,expected=b));return
                if isinstance(a,dict):
                    if set(a)!=set(b):self.mismatches.append(dict(event=label,field=path+".keys",actual=sorted(a),expected=sorted(b)));return
                    for k in a:visit(path+"."+k,a[k],b[k])
                elif isinstance(a,list):
                    if len(a)!=len(b):self.mismatches.append(dict(event=label,field=path,actual=a,expected=b))
                    else:
                        for i,(x,y) in enumerate(zip(a,b)):visit(path+"["+str(i)+"]",x,y)
                elif a!=b:self.mismatches.append(dict(event=label,field=path,actual=a,expected=b))
            visit("event",actual,expected);self.save()
            raise AssertionError((self.sample["id"],label,"frozen actual difference",self.mismatches[-8:]))

        def audit(self,label):
            expected,=[e for e in self.reference["events"] if e["label"]==label]
            self.publish_states(label)
            names=list(self.tokens);commands=[]
            for name in names:
                op,query,read=(220,4,5) if name.startswith("gradient:") else (147,2,3) if name.startswith(("momentum:","view:")) else (211,2,3)
                commands.extend([(op,1,query,self.tokens[name],0,0,0,0),(op,1,read,self.tokens[name],0,0,0,0)])
            replies=self.call(commands,label+"-public-images",readonly=True)
            memory,physical=self.physical(label)
            actual=dict(label=label,images=self.images(physical),active_gradients=dict(self.active),
                state=None if self.optimizer is None else self.states,optimizer_alive=self.optimizer is not None,
                state_key_order=None if self.optimizer is None else self.state_order)
            self.compare(label,actual,expected)
            group_occurrences={name:sum(group["parameters"].count(name) for group in self.sample["groups"]) for name in self.specs}
            for name,spec in self.specs.items():
                parameter=physical["parameter:"+name];alias=physical["alias:"+name]
                pn,an=parameter["descriptor"],alias["descriptor"]
                own=group_occurrences[name]+int(self.states[name]["present"]) if self.optimizer is not None else 0
                need(pn[39]==own and pn[26]==2+own and pn[11]==pn[75]==1,"all exact leaf/graph/optimizer key references "+name)
                need(an[5]==44 and an[6]==parameter["node"] and an[80:83]==(parameter["node"],pn[40],0)
                    and an[9]==an[51]==an[83]==1 and an[34]==0 and an[27:29]==pn[27:29],
                    "complete actual parameter view and original saved Version "+name)
                active=self.active[name];gn=physical[active]["descriptor"] if active else None
                need(pn[45]==int(active is not None) and pn[48]==(physical[active]["node"] if active else 0)
                    and pn[49]==(gn[40] if active else 0),"exact real gradient binding "+name)
            for name,value in physical.items():
                n=value["descriptor"]
                strong=sum(v["descriptor"][27]==n[27] for v in physical.values())
                versions=sum(v["descriptor"][28]==n[28] for v in physical.values())
                need(value["storage"][5:8]==(strong,1,0) and value["version"][3]==versions,"all exact Storage/Version references "+name)
                if name.startswith("gradient:"):
                    need(n[4]==n[5]==n[51]==n[83]==0 and n[26]==n[50]==int(name in self.active.values()) and n[39]==0,
                        "retained/bound real gradient lifetime "+name)
                    need(all(n[27]!=v["descriptor"][27] and n[28]!=v["descriptor"][28]
                        for k,v in physical.items() if k.startswith(("parameter:","momentum:"))),"independent gradient storage/version")
                if name.startswith("momentum:"):
                    own=sum(state["buffer_role"]==name for state in self.states.values()) if self.optimizer is not None else 0
                    need(n[39]==own and n[75]==1 and n[26]==own+1 and n[50]==0 and n[4]==n[5]==0,
                        "real retained momentum plus real view ownership "+name)
                    need(all(n[27]!=v["descriptor"][27] and n[28]!=v["descriptor"][28]
                        for k,v in physical.items() if k.startswith(("parameter:","gradient:"))),"independent state storage/version")
                if name.startswith("view:"):
                    root=physical[name.removeprefix("view:")]
                    need(n[51]==n[83]==1 and n[4]==n[5]==0
                        and n[80:83]==(root["node"],root["descriptor"][40],0) and n[27:29]==root["descriptor"][27:29],
                        "true retained noAD identity view and saved Version")
            for index,name in enumerate(names):
                value,n=physical[name]["image"],physical[name]["descriptor"]
                query,read=replies[2*index:2*index+2]
                root=self.tokens.get(name.removeprefix("view:"),0) if name.startswith("view:") else 0
                want=[1,value["dtype"],len(value["shape"]),value["numel"],value["storage_offset_elements"],
                    value["storage_elements"],n[27],n[28],value["version"],n[4],n[51],
                    root if query["opcode"]==147 else n[83],n[13],n[14],*value["shape"],*value["strides"]]
                need(words(query["payload"])==want and read["payload"].hex()==value["logical_hex"],
                    "whole public metadata/raw bits agree with whole physical Owner")
                need(query["value"]==read["value"]==(1 if query["opcode"]==220 else self.tokens[name]),"exact public result identity")

            optimizer_holds=set()
            if self.optimizer is not None:
                groups=self.sample["groups"];total=sum(len(g["parameters"]) for g in groups)
                opt=memory.row(8,self.optimizer);optimizer_holds.add(opt[2])
                need(opt[3:]==(len(groups),total,len(self.specs),total-len(self.specs),3),"whole optimizer table row")
                _,raw=memory.storage(memory.row(6,opt[2])[2])
                expected_blob=[len(groups),total,*config(self.sample["defaults"])]
                offset=0
                for gi,group in enumerate(groups):
                    cfg=config(group["config"]);expected_blob += [*cfg,offset,len(group["parameters"])];offset+=len(group["parameters"])
                    reply,=self.call([(74,self.optimizer,gi)],label+"-group-"+str(gi),readonly=True)
                    pairs=[]
                    for name in group["parameters"]:pairs += [physical["parameter:"+name]["descriptor"][40],self.tokens["parameter:"+name]]
                    need(reply["value"]==len(group["parameters"]) and words(reply["payload"])==[gi,len(group["parameters"]),*cfg,*pairs],"whole ordered public group inventory")
                first={};offset=0
                for gi,group in enumerate(groups):
                    for oi,name in enumerate(group["parameters"]):
                        first.setdefault(name,offset);key=first[name]
                        value=physical["parameter:"+name];n=value["descriptor"];state=self.states[name]
                        buffer=physical[state["buffer_role"]] if state["buffer_role"] else None
                        present=int(state["present"]) if key==offset else 0
                        expected_blob += [value["node"],n[40],key,present,
                            buffer["node"] if present and buffer else 0,buffer["descriptor"][40] if present and buffer else 0]
                        inv,pub=self.call([(76,self.optimizer,gi,oi),(77,self.optimizer,gi,oi,0)],label+"-occurrence-"+str(offset),readonly=True)
                        need(inv["value"]==int(state["present"]) and words(inv["payload"])==[n[40],int(state["present"]),
                            buffer["descriptor"][40] if buffer else 0,self.tokens[state["buffer_role"]] if buffer else 0],"exact key/empty/buffer public inventory")
                        need(pub["value"]==(self.tokens[state["buffer_role"]] if buffer else 0) and not pub["payload"],
                            "idempotent publication, including duplicate parameter occurrences")
                        offset+=1
                need(words(raw)==expected_blob,"entire optimizer allocation, group defaults, duplicate keys, empty dictionaries and momentum")
            need(memory.live_tensor_count()==len(names),"every live Tensor accounted")
            need(memory.geometry_holds()=={p["descriptor"][13]:p["node"] for p in physical.values()},"all private geometry holds accounted")
            arena=self.observer.arena.inspect(memory)
            holds={p["descriptor"][13] for p in physical.values()}|{p["hold_token"] for p in arena["descriptor_pages"]}|optimizer_holds
            storages={p["descriptor"][27] for p in physical.values()}|{memory.row(6,h)[2] for h in holds}
            tables=self.observer.arena.live_tables(memory)
            wanted={"1":set(self.tokens.values()),"2":storages,"3":{p["descriptor"][28] for p in physical.values()},
                "4":set(),"5":set(),"6":holds,"7":set(),"8":set() if self.optimizer is None else {self.optimizer}}
            need(all(set(tables[k])==v for k,v in wanted.items()),"complete eight-table census, including no leaked temporary buffer")
            self.events.append(dict(label=label,actual_torch_images_equal=True,actual_state_mapping_equal=True,
                actual_visible_key_order_equal=True,all_public_metadata_equal=True,complete_owner_census=True,
                live_tensors=len(names),optimizer_alive=self.optimizer is not None))
        def step(self,label):
            expected,=[s for s in self.reference["steps"] if s["label"]==label]
            _,physical=self.physical(label+"-before")
            before=self.images(physical);before_states=json.loads(json.dumps(self.states))
            none=not any(self.active.values())
            if expected["status"]=="raised":self.call([(72,self.optimizer,0,0,0,0,0,0)],label+"-legacy-atomic-refusal",error=7)
            self.call([self.command(),self.bad()],label+"-caught-then-protocol-error",error=7)
            result,=self.call([self.command()],label,readonly=none)
            want=self.reference["declared_captured_wire_outcome"] if label=="attempt-result" else dict(value=1,words=[1,0,0,0,0,0,0,0])
            need(result["value"]==want["value"] and words(result["payload"])==want["words"],"exact captured outcome and exception location")
            outcome=client.decode_response(0,result);error=None
            try:outcome.raise_for_error()
            except RuntimeError as caught:error=dict(type=type(caught).__name__,message=str(caught))
            need(outcome.success==(expected["status"]=="succeeded"),"transport success is distinct from optimizer success")
            need(error==(None if expected["error"] is None else {k:expected["error"][k] for k in ("type","message")}),
                "actual RuntimeError class and exact message")
            self.publish_states(label+"-after")
            _,physical=self.physical(label+"-after-images");after=self.images(physical)
            observed=dict(label=label,status="succeeded" if outcome.success else "raised",error=error,
                parameter_version_deltas={name:after["parameter:"+name]["version"]-before["parameter:"+name]["version"] for name in self.specs},
                existing_buffer_version_deltas={k:after[k]["version"]-v["version"] for k,v in before.items() if k.startswith("momentum:")},
                newly_visible_buffers=[k for k in after if k.startswith("momentum:") and k not in before],
                states_before=before_states,states_after=self.states,
                original_gradients_unchanged=all(after[k]==v for k,v in before.items() if k.startswith("gradient:")))
            expected_without_trace=dict(expected,error=None if expected["error"] is None else {k:expected["error"][k] for k in ("type","message")})
            self.compare(label+"-step-effects",observed,expected_without_trace)
            self.steps.append(observed)
            self.updates+=sum(observed["parameter_version_deltas"].values());self.none_steps+=int(none)
            self.audit(label)
        def clear(self,label):
            self.call([(73,self.optimizer,1),self.bad()],label+"-late-rollback",error=7)
            self.ack([(73,self.optimizer,1)],label)
            self.active={name:None for name in self.specs}
            rows=self.call([(220,1,2,self.tokens["parameter:"+name],0,0,0,0) for name in self.specs],label+"-all-none",readonly=True)
            need(all(r["value"]==0 and not r["payload"] for r in rows),"all actual gradients unbound")
            self.audit(label)

        def reclaim(self):
            need(self.optimizer is None and not any(self.active.values()),"drop optimizer and clear bindings before final releases")
            for prefix,op,action in (("view:",147,5),("momentum:",147,5),("alias:",211,4),("parameter:",211,4),("gradient:",220,6)):
                roles=[name for name in self.tokens if name.startswith(prefix)]
                if roles:self.ack([(op,1,action,self.tokens.pop(role),0,0,0,0) for role in roles],"release-"+prefix)
            need(not self.tokens,"all retained public handles released")
            memory=self.observer.Memory(self.owner("all-reclaimed")["bytes"])
            arena=self.observer.arena.inspect(memory,reclaimed=True)
            holds={p["hold_token"] for p in arena["descriptor_pages"]}
            tables=self.observer.arena.live_tables(memory)
            wanted={"1":set(),"2":{memory.row(6,h)[2] for h in holds},"3":set(),"4":set(),"5":set(),"6":holds,"7":set(),"8":set()}
            need(all(set(tables[k])==v for k,v in wanted.items()),"only fully accounted descriptor arena pages remain")
        def execute(self):
            self.setup();self.audit("initial");self.controls()
            self.step("initial-none-step")
            self.bind(self.sample["bootstrap_active"],"bootstrap");self.audit("bootstrap-bound")
            self.step("bootstrap-step");self.clear("bootstrap-cleared")
            self.bind(self.sample["attempt_active"],"attempt");self.audit("attempt-bound")
            self.step("attempt-result");self.clear("cleared");self.step("none-after-error")
            old=self.optimizer
            self.call([(78,old),self.bad()],"drop-then-protocol-error",error=7)
            self.ack([(78,old)],"drop-optimizer");self.optimizer=None
            self.call([(72,old,0,0,0,0,0,0)],"stale-original-mode0-optimizer",error=1)
            self.call([(72,old,1,0,0,0,0,0)],"stale-captured-mode1-routing",error=7)
            try:client.decode_response(7,None)
            except client.OptimizerTransportError as caught:need(caught.status==7,"exact stale transport error")
            else:raise AssertionError("stale transport error must not become an optimizer outcome")
            self.audit("optimizer-dropped")
            self.reclaim();self.session.finish();self.closed=True
            need(len(self.events)==10 and len(self.steps)==4 and self.refusals==15+int(bool(self.sample["attempt_active"])),
                "whole captured per-case schedule and explicit rollback/control denominator")
            self.save()
            return dict(id=self.sample["id"],status="PASS_NATIVE_AND_ACTUAL_CAPTURED_SGD_CASE",
                frames=self.session.frames,parameter_updates=self.updates,none_gradient_steps=self.none_steps,
                caught_exceptions=sum(s["status"]=="raised" for s in self.steps),
                exact_owner_refusals=self.refusals,actual_torch_events_compared=len(self.events),
                actual_step_effects_compared=len(self.steps),reference_mismatches=0,owner_observations=len(self.owners),
                complete_reclamation=True,all_eight_tables_accounted=True)
        def save(self):
            super().save()
            save(self.output/"reference-mismatches.json",self.mismatches)
            save(self.output/"state-inventory.json",self.state_inventory)
            save(self.output/"steps.json",self.steps)
    return Case

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    parser.add_argument("--case",action="append")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root,binary,output=args.repository.absolute(),args.binary.absolute(),args.output.absolute()
    output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    report=dict(schema="heptatorch.typed-owned-sgd-captured.native.v1",status="RUNNING",binary=identity(binary),cases=[],
        complete96=False,actual_torch_executed_this_run=False,full_pytorch_rewrite_complete=False,
        state_view_operation="159 identity permutation compared with frozen actual identity_as_strided geometry",
        visible_key_order_observation="first visible state keys appended in group occurrence order; no general public state iteration API claimed")
    current=None
    try:
        fixtures=load(HERE/"cases.py","captured_native_fixtures")
        base_path=root/"tests/typed_sgd_v1/run.py";branch_path=root/"tests/typed_backward_branching_v1/run.py"
        cas_path=root/"tests/rankn_views/owner_cas.py";client_path=root/"tools/current_runtime/typed_owned_sgd_captured_v1/client.py"
        for path,pin in ((base_path,BASE_SHA),(branch_path,BRANCH_SHA),(cas_path,CAS_SHA)):
            need(identity(path)["sha256"]==pin,"fixed independent existing native helper")
        base=load(base_path,"captured_native_base");borrowed=load(branch_path,"captured_native_reader")
        wire,observer,dependencies=borrowed.dependencies(root)
        casmodule=load(cas_path,"captured_native_cas");cas=casmodule.Writer(output/"owner-cas")
        client=load(client_path,"captured_native_client")
        samples,rows,binding=read_reference(args.reference,fixtures);report["actual_reference"]=binding
        sources=[HERE/name for name in ("cases.py","custody.py","reference.py","run.py")]
        sources += [base_path,branch_path,cas_path,client_path,client_path.with_name("protocol.json"),
            root/"tests/typed_backward_branching_v1/scenarios.py",root/"tests/typed_owned_sgd_weight_decay_v1/reference.py"]
        for filename in ("runtime.hepta","build.json"):
            path=binary.parent/filename
            if path.exists():sources.append(path)
        pins={str(p):identity(p) for p in sources}
        report.update(producer_files=pins,dependencies=dependencies)
        (output/"producer").mkdir()
        for index,path in enumerate(sources):
            if path.name not in ("runtime.hepta","build.json"):(output/"producer"/f"{index:02d}-{path.name}").write_bytes(path.read_bytes())
        selected=list(range(len(samples)))
        if args.case:
            need(set(args.case)<={s["id"] for s in samples},"all requested frozen cases exist")
            selected=[i for i in selected if samples[i]["id"] in args.case]
        need(selected,"nonempty actual native population")
        report.update(selected_case_ids=[samples[i]["id"] for i in selected],
            unexecuted_case_ids=[samples[i]["id"] for i in range(len(samples)) if i not in selected])
        Case=make_case(base,client)
        for index in selected:
            sample=samples[index]
            current=Case(sample,rows[index],binary,output/sample["id"],wire,observer,borrowed,cas)
            result=current.execute();current=None;report["cases"].append(result)
            save(output/"report.json",report);print(json.dumps(result,sort_keys=True),flush=True)
        need(identity(binary)==report["binary"] and all(identity(p)==pin for p,pin in pins.items()),"whole image/producers unchanged")
        need(all(identity(pin["path"])==pin for pin in dependencies.values()),"all borrowed dependencies unchanged")
        need(read_reference(args.reference,fixtures)[2]==binding,"entire frozen actual reference unchanged")
        report.update(status="PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD",cases_executed=len(selected),complete96=len(selected)==96,
            all_selected_cases_executed=True,all_inputs_unchanged=True,actual_reference_compared=True,
            all_selected_cases_reclaimed=True,owner_storage=cas.report())
        for name in ("parameter_updates","none_gradient_steps","caught_exceptions","exact_owner_refusals",
            "actual_torch_events_compared","actual_step_effects_compared","reference_mismatches","frames"):
            report[name]=sum(case[name] for case in report["cases"])
    except BaseException as error:
        if current is not None:current.abort()
        report.update(status="FAIL_CAPTURED_TYPED_OWNED_SGD",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"]=time.monotonic()-started;save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases_executed","complete96","reference_mismatches","frames")},sort_keys=True))
if __name__=="__main__":main()
