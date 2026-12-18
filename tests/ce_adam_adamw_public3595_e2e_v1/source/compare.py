#!/usr/bin/env python3
"""Read complete saved public traffic and fixed-reference data; execute neither backend."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("pure reader cannot import Torch")
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("pure reader cannot launch a process")
sys.addaudithook(audit)
import argparse,collections,hashlib,json,math,stat,struct
from pathlib import Path
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
FULL=FIELDS+("is_view","storage_hex")
STATES=("step","exp_avg","exp_avg_sq","max_exp_avg_sq")
OPTIONS=("lr","beta1","beta2","eps","weight_decay","amsgrad","maximize")
BAD=("timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def wire_words(values):
    return struct.pack("<"+"Q"*len(values),*values)


def command_words(command):
    need(1<=len(command)<=8,"one complete declared public command")
    return tuple(command)+(0,)*(8-len(command))


def decode_saved_frames(requests,responses,ledger,pid):
    """Decode both complete saved streams; retain the bytes of every command."""
    at=bt=0;decoded=[]
    for index,record in enumerate(ledger):
        request_start,response_start=at,bt
        need(at+16<=len(requests) and bt+16<=len(responses),"complete saved outer envelopes")
        request_magic,request_size=struct.unpack_from("<8sQ",requests,at)
        response_magic,response_size=struct.unpack_from("<8sQ",responses,bt)
        at+=16;bt+=16
        need(request_magic==b"HTOWNR01" and response_magic==b"HTOWNS01" and
             32<=request_size<=1<<20 and 32<=response_size<=1<<20,"normal saved outer envelopes")
        body=requests[at:at+request_size];reply=responses[bt:bt+response_size]
        at+=request_size;bt+=response_size
        need(len(body)==request_size and len(reply)==response_size,"every saved frame byte present")
        magic,count,total,flags=struct.unpack_from("<8s3Q",body)
        magic2,version,response_count,status=struct.unpack_from("<8s3Q",reply)
        need(magic==b"HTORCH03" and total==len(body) and flags==0 and 0<count and
             32+64*count<=len(body) and magic2==b"HTORSP03" and version==3 and
             response_count==count and status==0,"complete successful saved public frame")
        commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
        values=[];pos=32
        for command in commands:
            need(pos+32<=len(reply),"complete saved response record")
            opcode,error,value,size=struct.unpack_from("<4Q",reply,pos);pos+=32
            payload=reply[pos:pos+size];pos+=size
            need(opcode==command[0] and error==0 and len(payload)==size,"matching successful whole response")
            values.append((value,payload))
        need(pos==len(reply),"every response record byte consumed")
        need(record["frame"]==index+1 and record["pid"]==pid and
             record["opcodes"]==[c[0] for c in commands] and
             record["request"]==pin(requests[request_start:at]) and
             record["response"]==pin(responses[response_start:bt]),"exact saved frame ledger")
        decoded.append(dict(commands=commands,responses=values,body=body))
    need(at==len(requests) and bt==len(responses),"both complete saved streams at EOF")
    return decoded


def literal_factory_frame(frame,description):
    """Check the actual opcode-97 configuration and every literal input byte."""
    raw=bytes.fromhex(description["raw_hex"]);shape=description["shape"]
    dtype=description["dtype"];requires=description["requires"]
    need(dtype in (0,2) and len(shape)<=4 and all(type(n) is int and n>=0 for n in shape) and
         requires in (0,1) and (dtype!=2 or requires==0),"declared ordinary literal input roles")
    width=4 if dtype==0 else 8
    need(len(raw)==math.prod(shape)*width,"complete typed literal input")
    need(frame["commands"]==[command_words((97,dtype,96))] and len(frame["body"])==160+len(raw),
         "actual literal factory command and complete body")
    actual=struct.unpack_from("<8Q",frame["body"],96)
    expected=tuple([len(shape),requires,*shape,*([0]*(4-len(shape))),160,len(raw)])
    need(actual==expected and frame["body"][actual[6]:actual[6]+actual[7]]==raw,
         "exact saved literal dtype, shape, requires_grad, offsets, extent and bytes")
    value,payload=frame["responses"][0]
    need(value>0 and not payload,"actual literal Tensor publication")
    return value


def scalar_option_words(options):
    values=[options["lr"],*options["betas"],options["eps"],options["weight_decay"]]
    return tuple(struct.unpack("<I",struct.pack("<f",x))[0] for x in values)+(int(options["amsgrad"]),int(options["maximize"]),0)


def optimizer_create_frame(frame,options,parameter,kind):
    """Verify the kind-1/2 payload, inherited group options and actual membership."""
    need(kind in (1,2) and frame["commands"]==[command_words((71,kind,96,160))] and len(frame["body"])==256,
         "complete actual Adam/AdamW creation packet")
    need(struct.unpack_from("<8Q",frame["body"],96)==scalar_option_words(options) and
         struct.unpack_from("<12Q",frame["body"],160)==tuple([1,1,0]+[0]*8+[parameter]),
         "every actual F32 scalar option and one-group parameter word")
    value,payload=frame["responses"][0]
    need(value>0 and payload==wire_words([1,1,1,0]),"complete actual Adam/AdamW create response")
    return value


def group_inventory_response(response,options,parameter):
    value,payload=response
    need(value==1 and len(payload)==96,"one complete actual parameter-group record")
    words=struct.unpack("<12Q",payload)
    need(words[:2]==(0,1) and words[2:10]==scalar_option_words(options) and words[10]>0 and words[11]==parameter,
         "exact saved group options, generation and parameter membership")
    return words


def state_inventory_response(response,mask):
    value,payload=response;slots=4 if mask&16 else 3
    need(len(payload)==16+16*slots,"complete original three-slot or active AMSGrad inventory")
    words=struct.unpack("<"+"Q"*(2+2*slots),payload)
    need(words[0]>0 and words[1]==mask and value==int(bool(mask)),"actual lazy state mask and entry generation")
    for field in range(1,slots+1):
        generation,publication=words[2*field:2*field+2]
        if mask&(1<<field):need(generation>0,"positive active state incarnation")
        else:need(generation==publication==0,"both absent state fields are zero")
    return words


def tensor_frames(metadata,data,token,identities):
    """Recover the twelve exposed fields for this exact published Tensor."""
    need(metadata["commands"]==[command_words((13,token)),command_words((96,token,0)),command_words((94,token))] and
         len(metadata["body"])==224,"exact same-handle public Tensor metadata request")
    values=metadata["responses"]
    need(len(values)==3 and len(values[0][1])==128 and len(values[1][1])==32 and not values[2][1],
         "complete public Tensor metadata response")
    words=struct.unpack("<16Q",values[0][1]);dtype,width,generation,leaf=struct.unpack("<4Q",values[1][1])
    rank,numel,requires=words[:3];shape=list(words[3:3+rank]);strides=list(words[7:7+rank])
    storage,version_id,version,offset,storage_bytes=words[11:];retains=values[2][0]
    need(rank<=4 and (dtype,width) in ((0,4),(2,8),(4,8)) and generation>0 and requires in (0,1) and
         leaf in (0,1) and retains in (0,1) and math.prod(shape)==numel and offset%width==0,
         "all actual public Tensor field domains")
    identity=(storage,version_id,generation)
    need(token not in identities or identities[token]==identity,"stable actual Tensor storage/version/incarnation identity")
    identities[token]=identity
    need(data["commands"]==[command_words((98,token,0,numel))] and len(data["body"])==96,
         "exact next complete logical read for the same Tensor")
    count,payload=data["responses"][0]
    need(count==numel and len(payload)==width*numel,"all actual logical Tensor bytes")
    if dtype!=2:
        need(all(math.isfinite(x) for x in struct.unpack("<"+("f" if dtype==0 else "d")*numel,payload)),
             "all saved floating Tensor values finite")
    return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,
                storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),
                retains_grad=bool(retains),logical_hex=payload.hex())


class SavedTrainingReader:
    """Consume the normal training trace in order, with no backend execution."""
    def __init__(self,frames,row,spec):
        self.frames=frames;self.row=row;self.spec=spec;self.at=0;self.snapshots=0
        self.identities={};self.owned=[];self.held_gradients=[];self.held_states={};self.state_generations={}
        self.entry_generation=None;self.group_generation=None;self.current_gradient=0;self.previous_gradient=None
        self.default_trace=[];self.opcodes=collections.Counter();self.factories=[];self.literal_descriptions={};self.literal_snapshots=set()
        options=spec["options"]
        self.mask=30 if options["amsgrad"] else 14
        self.names=[name for field,name in enumerate(STATES,1) if self.mask&(1<<field)]
        self.options=scalar_option_words(options)

    def take(self,commands,payload=False):
        need(self.at<len(self.frames),"every declared public operation has a saved frame")
        frame=self.frames[self.at];self.at+=1
        need(frame["commands"]==[command_words(c) for c in commands],"exact next declared public command and handle")
        if not payload:need(len(frame["body"])==32+64*len(commands),"no undeclared request payload")
        self.opcodes.update(c[0] for c in commands)
        return frame

    def one(self,command,value=None,empty=True):
        result=self.take([command])["responses"][0]
        if value is not None:need(result[0]==value,"actual public response value for opcode "+str(command[0]))
        if empty:need(not result[1],"empty ordinary response payload for opcode "+str(command[0]))
        return result

    def keep(self,token):
        need(type(token) is int and token>0,"positive actual public Tensor handle")
        if token not in self.owned:self.owned.append(token)
        return token

    def drop(self,token):
        need(token in self.owned,"one normal release for every retained public Tensor")
        self.one((41,token));self.owned.remove(token)

    def factory(self,description):
        frame=self.take([(97,description["dtype"],96)],payload=True)
        token=literal_factory_frame(frame,description)
        need(token not in self.owned,"new factory publication is distinct from all held Tensors")
        self.factories.append(token);self.literal_descriptions[token]=description
        return self.keep(token)

    def snapshot(self,token,expected):
        need(token in self.owned and isinstance(expected,dict) and set(expected)==set(FIELDS),"complete expected snapshot of a held Tensor")
        metadata=self.take([(13,token),(96,token,0),(94,token)])
        need(len(metadata["responses"][0][1])==128,"complete metadata before logical extent")
        numel=struct.unpack("<16Q",metadata["responses"][0][1])[1]
        data=self.take([(98,token,0,numel)])
        actual=tensor_frames(metadata,data,token,self.identities)
        need(actual==expected,"every reported Tensor field reconstructed for its actual handle")
        if token in self.literal_descriptions and token not in self.literal_snapshots:
            literal=self.literal_descriptions[token]
            need(actual["dtype"]==literal["dtype"] and actual["shape"]==literal["shape"] and
                 actual["requires_grad"]==bool(literal["requires"]) and actual["logical_hex"]==literal["raw_hex"],
                 "first actual factory snapshot preserves every literal input byte exactly")
            self.literal_snapshots.add(token)
        self.snapshots+=1
        return actual

    def default_dtype(self,expected):
        value,payload=self.one((60081,),value=expected)
        need(value in (0,4),"actual public scalar dtype domain")
        self.default_trace.append(value)
        return value

    def set_default(self,dtype):
        self.one((60080,dtype),value=1)

    def gradient(self,expected=None,fresh=False):
        token=self.one((91,self.parameter))[0]
        if expected is not None:need(token==expected,"actual gradient identity matches the declared transition")
        if fresh:need(token>0 and token not in self.held_gradients,"fresh actual backward gradient distinct from held gradients")
        if token:
            self.keep(token)
            if token not in self.held_gradients:self.held_gradients.append(token)
        return token

    def inventory(self,expected_words):
        response=self.one((74,self.optimizer,0),empty=False)
        words=group_inventory_response(response,self.spec["options"],self.parameter)
        if self.group_generation is None:self.group_generation=words[10]
        need(self.group_generation==words[10],"same actual group generation throughout training")
        self.one((75,self.optimizer,0,0),value=self.parameter)
        need(expected_words==list(words[2:10]),"reported scalar inventory equals actual group response")

    def phase(self,expected,initialized,fresh_gradient=False):
        need(set(expected)=={"parameter","gradient","state_mask","state"},"complete declared public training phase")
        gradient=self.gradient(None if fresh_gradient else self.current_gradient,fresh=fresh_gradient)
        if fresh_gradient:self.current_gradient=gradient
        mask=self.mask if initialized else 0
        need(expected["state_mask"]==mask and set(expected["state"])==(set(self.names) if initialized else set()),
             "all report slots match the actual Adam lazy-state transition")
        words=state_inventory_response(self.one((76,self.optimizer,0,0),empty=False),mask)
        if self.entry_generation is None:self.entry_generation=words[0]
        need(words[0]==self.entry_generation,"same actual optimizer parameter-state entry generation")
        tokens=[]
        for field,name in enumerate(self.names,1):
            pair=words[2*field:2*field+2]
            if pair:generation,publication=pair
            else:
                need(field==4 and mask==0 and len(words)==8,"no fourth inventory pair before lazy AMSGrad initialization")
                generation=publication=0
            token=self.one((77,self.optimizer,0,0,field))[0]
            need(bool(token)==initialized,"actual optional state publication follows lazy initialization")
            if not initialized:continue
            self.keep(token);tokens.append(token)
            need(publication in (0,token),"inventory and publication name the same actual state Tensor")
            if name in self.held_states:
                need(self.held_states[name]==token and self.state_generations[name]==generation,
                     "state Tensor and incarnation persist across every update and None skip")
            else:self.held_states[name]=token;self.state_generations[name]=generation
            snapshot=self.snapshot(token,expected["state"][name])
            need(snapshot["dtype"]==0,"all original Adam scalar-step and moment states are F32")
        after=state_inventory_response(self.one((76,self.optimizer,0,0),empty=False),mask)
        need(after[:2]==words[:2],"state reads preserve actual mask and entry incarnation")
        for field in range(1,(len(after)-2)//2+1):
            name=STATES[field-1]
            pair=(words[2*field],self.held_states[name]) if mask&(1<<field) else (0,0)
            need(after[2*field:2*field+2]==pair,"all exposed actual state publication pairs")
        self.snapshot(self.parameter,expected["parameter"])
        if gradient:self.snapshot(gradient,expected["gradient"])
        else:need(expected["gradient"] is None,"actual absent gradient has no reported Tensor")
        storages=[self.identities[self.parameter][0]]+[self.identities[t][0] for t in tokens]
        need(len(storages)==len(set(storages)) and len(tokens)==len(set(tokens)),
             "independent actual parameter and all moment storage")
        return gradient

    def run(self):
        row,spec=self.row,self.spec
        need(row["error"] is None and not row.get("cleanup_errors") and not row.get("finish_error"),
             "normal complete observation without cleanup errors")
        self.one((53,),value=1)
        self.parameter=self.factory(spec["parameter"]);self.target=self.factory(spec["target"])
        need(spec["algorithm"] in ("Adam","AdamW"),"frozen optimizer algorithm")
        kind=1 if spec["algorithm"]=="Adam" else 2
        creation=self.take([(71,kind,96,160)],payload=True)
        self.optimizer=optimizer_create_frame(creation,spec["options"],self.parameter,kind)
        need(spec["scalar_mode"]=="wire_f32" and row["wire_config_words"]==list(self.options),
             "actual F32 scalar payload matches the frozen case and report")
        need(set(row["inputs"])=={"parameter","target"},"complete original initial input population")
        for name,token in (("parameter",self.parameter),("target",self.target)):
            self.snapshot(token,row["inputs"][name])
        need(len(row["cycles"])==len(spec["cycles"])==8,"all eight complete saved training cycles")
        updates=0
        for wanted,event in zip(spec["cycles"],row["cycles"],strict=True):
            need(event["index"]==wanted["index"] and event["action"]==wanted["action"],"exact next declared cycle")
            action=wanted["action"];fresh=False
            if action=="none":
                self.one((73,self.optimizer,1),value=1);self.current_gradient=0
            elif action=="zero_grad":
                need(self.current_gradient>0,"defined actual gradient before zero_grad")
                self.gradient(self.current_gradient);self.one((73,self.optimizer,0),value=1)
            elif action=="ce":
                self.one((73,self.optimizer,1),value=1);self.current_gradient=0
                response=self.one((63271,1,self.parameter,self.target,spec["reduction"],spec["ignore_index"]&((1<<64)-1),0,0))
                loss=self.keep(response[0]);seed=self.factory(wanted["seed"])
                need(set(event["forward"])=={"loss","seed"},"complete actual unweighted CE forward population")
                self.snapshot(loss,event["forward"]["loss"]);self.snapshot(seed,event["forward"]["seed"])
                opcode=wanted["backward_opcode"]
                value,payload=self.one((opcode,loss,seed,0),empty=False)
                if opcode==57:need(value==1 and not payload,"complete actual ordinary backward success")
                else:need(opcode==58 and value==0 and payload==wire_words([0,3,1,0]),
                          "complete actual partial backward success and visits")
                self.drop(loss);self.drop(seed);fresh=True
            else:raise ValueError("undeclared saved training action")
            if action!="ce":need(event["forward"] is None,"no forward operation on None or defined-zero cycles")
            before=event["before_step"];after=event["after_step"]
            self.phase(before,updates>0,fresh_gradient=fresh)
            self.inventory(event["option_words"])
            if action=="zero_grad":need(before["gradient"]["logical_hex"]=="00"*24,
                                       "all six actual defined gradient elements are positive zero")
            self.one((72,self.optimizer),value=1)
            if action!="none":updates+=1
            gradient=self.phase(after,updates>0)
            if action=="none":need(before==after and after["gradient"] is None,
                                   "actual None step preserves every parameter and state field")
            else:
                step=after["state"]["step"]
                need(step["shape"]==[] and step["dtype"]==0 and
                     struct.unpack("<f",bytes.fromhex(step["logical_hex"]))[0]==updates,
                     "exact actual F32 scalar-step increment for each defined gradient")
            same=None if not gradient or self.previous_gradient is None else gradient==self.previous_gradient
            need(event["gradient_same_as_previous"] is same,
                 "reported gradient identity is derived from actual public handles")
            if gradient:self.previous_gradient=gradient
        self.snapshot(self.target,row["target_after"])
        need(len(self.held_gradients)==len(row["held_gradients"])==3,
             "all three distinct actual backward gradient handles retained")
        for token,snapshot in zip(self.held_gradients,row["held_gradients"],strict=True):self.snapshot(token,snapshot)
        self.one((73,self.optimizer,1),value=1);self.current_gradient=0;self.one((78,self.optimizer),value=1)
        held=row["held_states_after_optimizer_release"]
        need(set(held)==set(self.names),"all actual state Tensors retained after normal optimizer release")
        for name in self.names:self.snapshot(self.held_states[name],held[name])
        need(updates==row["updates"]==spec["expected_updates"]==5,"all five actual defined-gradient updates")
        need(self.snapshots==row["snapshot_count"]==row["snapshots"]==spec["expected_snapshot_count"],
             "all actual same-handle snapshots consumed")
        for token in list(reversed(self.owned)):self.drop(token)
        self.one((53,),value=1)
        need(not self.owned and self.at==len(self.frames)==row["frames"] and len(self.literal_snapshots)==5,
             "every saved command and literal snapshot consumed and every retained Tensor normally released")
        slots=len(self.names)
        expected={53:2,97:5,71:1,13:self.snapshots,96:self.snapshots,94:self.snapshots,
                  98:self.snapshots,74:8,75:8,76:32,77:16*slots,91:18,73:9,63271:3,57:2,58:1,
                  41:11+slots,72:8,78:1}
        need(dict(self.opcodes)==expected and self.at==185+45*slots,
             "complete independently derived Adam public command and frame census")
        return dict(frames=self.at,snapshots=self.snapshots,literal_factories=len(self.factories),
                    group_inventories=self.opcodes[74],state_inventories=self.opcodes[76],state_publications=self.opcodes[77],
                    gradient_queries=self.opcodes[91],dtype_queries=self.opcodes[60081],dtype_updates=self.opcodes[60080],
                    held_gradient_identities=len(self.held_gradients),held_state_identities=len(self.held_states),
                    all_commands_consumed=True,every_snapshot_bound_to_actual_handle=True,
                    complete_literal_requests_exact=True,all_native_observer_assertions_replayed=True)


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("source","native","reference","output"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--manifest-sha256",required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete pure reader")
    inputs={}
    def get(path,want=None):
        p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
        raw=p.read_bytes();after=p.lstat()
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
        value=pin(raw)
        if want is not None:need(value=={k:want[k] for k in ("bytes","sha256")},"complete expected input "+str(p))
        key=str(p);need(key not in inputs or inputs[key]==value,"one input identity");inputs[key]=value;return raw
    def obj(p,want=None):return json.loads(get(p,want))
    def terminal(t,directory,timeout):
        need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and t["timeout_seconds"]==timeout and not any(t.get(k) for k in BAD),"complete actual process terminal")
        for s in ("stdout","stderr"):get(directory/("runner."+s),dict(bytes=t[s+"_bytes"],sha256=t[s+"_sha256"]))
    manifest_raw=get(a.source/"source-manifest.json");need(pin(manifest_raw)["sha256"]==a.manifest_sha256,"whole frozen application source manifest")
    manifest=json.loads(manifest_raw)
    for rel,want in manifest["files"].items():get(a.source/rel,want)
    plan_raw=get(a.source/"cases.json");plan=json.loads(plan_raw)
    need(plan["expected_case_count"]==12 and plan["expected_cycle_count"]==96 and plan["expected_snapshot_count"]==1044,"complete frozen matrix")
    policy=plan["tolerance"];need(policy==dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),"original frozen finite tolerance")
    Nouter=obj(a.native/"report.json");Nraw=get(a.native/"native/report.json",Nouter["native_report"]);N=json.loads(Nraw)
    need(Nouter["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and Nouter["original_resource_limits_unchanged"] and Nouter["whole_original_supervisor_preserved"],"actual original resource gate")
    terminal(Nouter["process"],a.native/"control",1800)
    resource=obj(a.native/"control/resource-report.json",Nouter["resource_report"])
    need(resource["sample_count"]>0 and resource["final_resource_violation"] is None and resource["actual_process_resource_violation"] is None,"complete actual resource observations")
    need(N["status"]=="PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS" and N["cases"]==12 and N["cycles"]==96 and N["snapshots"]==1044 and not N["failed_cases"] and N["only_public_protocol_used"] and not N["process_memory_accessed"],"all actual public observations")
    need(N["cases_file"]==pin(plan_raw) and Nouter["source"]==N["source"]==manifest["source"] and
         Nouter["native"]==N["native"]==manifest["native"] and
         Nouter["native_manifest"]==manifest["files"]["native/native-source-manifest.json"],
         "same exact plan, frozen producer and admitted runtime")
    for ledger in (N["inputs"],Nouter["inputs"]):
        for p,want in ledger.items():get(p,want)
    outer=obj(a.reference/"report.json")
    need(outer["status"]=="PASS_FIXED_TORCH_CE_OWNED_OPTIMIZER_E2E_AND_FULL_CUSTODY" and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"] and outer["private_files"]==17467 and outer["official_members"]==12567,"complete actual fixed reference custody")
    need(outer["source_manifest"]==manifest["files"]["reference/source-index.json"],"same unchanged fixed-reference producer index")
    terminal(outer["process"],a.reference/"process",1200)
    get(a.reference/"complete-private-before.json",outer["before"]);get(a.reference/"complete-private-after.json",outer["after"])
    need({k:outer["before"][k] for k in ("bytes","sha256")}=={k:outer["after"][k] for k in ("bytes","sha256")},"same whole original custody files")
    provenance=obj(a.reference/"actual-provenance/report.json",outer["actual_eleven_report"])
    Rraw=get(a.reference/"actual-provenance/ce-optimizer-report.json",outer["actual_ce_optimizer_report"]);R=json.loads(Rraw)
    need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and R["actual_process"]==provenance["actual_process"] and R["original_eleven_report"]==outer["actual_eleven_report"],"same original eleven predicates in actual reference worker")
    need(R["status"]=="OBSERVED_FIXED_TORCH_CE_OWNED_OPTIMIZER_E2E" and R["cases"]==12 and R["cycles"]==96 and R["snapshots"]==1044 and R["case_source"]==pin(plan_raw) and R["audit"]==R["original_audit"]=={"process_attempts":0},"all exact actual reference cases")
    need(pin(Rraw)==dict(bytes=753398,sha256="b14dd1d04c10c5aa5c031495421e31b9a2be342e9ec43234d33aaf1d6886c86b") and
         pin(plan_raw)==dict(bytes=24548,sha256="173918a537c3b44476612e75d909998361e8b897fef8751df1b78c73d56ab0bb"),
         "the unchanged original actual reference and literal case bytes")
    need(R["source_manifest"]==outer["source_manifest"] and R["observer"]==manifest["files"]["reference/observer.py"] and
         R["original_tensor_fields"]==plan["original_tensor_fields"] and R["rng_unchanged"] and R["inputs_unchanged"],
         "all unchanged original reference fields, observer and source custody")
    for ledger in (outer["inputs"],outer["fixed_sources"],R["inputs"],provenance["inputs"]):
        for p,want in ledger.items():get(p,want)
    differences=[];counts=dict(snapshots=0,field_comparisons=0,float32_words=0,exact_float32_words=0,within_frozen_tolerance_words=0,exact_float64_step_words=0,exact_i64_words=0,replayed_frames=0,replayed_snapshots=0)
    def tensor(n,r,where):
        if n is None or r is None:
            need(n is None and r is None,"same actual absent gradient "+where);return
        need(set(n)==set(FIELDS) and set(r)==set(FULL),"whole declared public and original reference fields")
        counts["snapshots"]+=1
        for f in FIELDS:
            counts["field_comparisons"]+=1
            if f!="logical_hex":
                if n[f]!=r[f]:differences.append(dict(where=where+"/"+f,native=n[f],reference=r[f]))
                continue
            nb=bytes.fromhex(n[f]);rb=bytes.fromhex(r[f]);width=r["element_size"]
            need(len(nb)==len(rb)==r["numel"]*width,"complete declared logical extent")
            if r["dtype"]!=0:
                need(r["dtype"] in (2,4) and width==8,"only declared integral or scalar-F64 roles")
                if r["dtype"]==4:need(r["shape"]==[],"F64 scope is scalar step only")
                counts["exact_i64_words" if r["dtype"]==2 else "exact_float64_step_words"]+=r["numel"]
                if nb!=rb:differences.append(dict(where=where+"/"+f,native=n[f],reference=r[f]))
                continue
            need(width==4,"F32 width")
            for i in range(0,len(nb),4):
                counts["float32_words"]+=1;nn=nb[i:i+4];rr=rb[i:i+4]
                x,y=struct.unpack("<f",nn)[0],struct.unpack("<f",rr)[0];need(math.isfinite(x) and math.isfinite(y),"finite declared comparison")
                if nn==rr:counts["exact_float32_words"]+=1
                elif not(x==0.0 and y==0.0) and abs(x-y)<=policy["absolute"]+policy["relative"]*abs(y):counts["within_frozen_tolerance_words"]+=1
                else:differences.append(dict(where=where+"/"+f+"/"+str(i//4),native_hex=nn.hex(),reference_hex=rr.hex()))
    def group(n,r,where):
        need(set(n)==set(r),"same complete tensor population")
        for name in n:tensor(n[name],r[name],where+"/"+name)
    def phase(n,r,where):
        expected_mask=sum(1<<field for field,name in enumerate(STATES,1) if name in r["state"])
        need(set(r)=={"parameter","gradient","state"} and set(n)=={"parameter","gradient","state_mask","state"} and
             n["state_mask"]==expected_mask,"actual public mask agrees with the original reference state population")
        tensor(n["parameter"],r["parameter"],where+"/parameter");tensor(n["gradient"],r["gradient"],where+"/gradient");group(n["state"],r["state"],where+"/state")
    wire_case_reports=[]
    def replay(directory,row,spec):
        t=row["transport"]
        need(t==obj(directory/"transport.json"),"whole individual saved public transport record")
        need(t["exit_code"]==0 and t["stdin_closed_normally"] and t["stdout_EOF"] and t["stderr_EOF"] and
             t["only_public_protocol_used"] and not t["process_memory_accessed"] and t["native"]==N["native"],
             "normal actual public transport")
        need(row["only_public_protocol_used"] and not row["process_memory_accessed"],"normal complete individual public observation")
        requests=get(directory/"requests.frames.bin",t["requests"])
        responses=get(directory/"responses.frames.bin",t["responses"])
        need(not get(directory/"stderr.bin",t["stderr"]) and not get(directory/"stdout-after-eof.bin",t["stdout_after_final_response"]),
             "both actual public EOFs clean")
        ledger=obj(directory/"frames.json")
        need(len(ledger)==t["frames"]==row["frames"],"entire actual frame ledger")
        frames=decode_saved_frames(requests,responses,ledger,t["pid"])
        checks=SavedTrainingReader(frames,row,spec).run()
        counts["replayed_snapshots"]+=checks["snapshots"];counts["replayed_frames"]+=checks["frames"]
        wire_case_reports.append(dict(name=spec["name"],**checks))
    need(len(N["rows"])==len(R["rows"])==len(plan["cases"])==12,"all actual row populations")
    for i,(spec,n,r) in enumerate(zip(plan["cases"],N["rows"],R["rows"],strict=True)):
        directory=a.native/"native"/f"{i:02d}"
        need(n==obj(directory/"report.json") and n["spec"]==r["spec"]==spec and n["name"]==r["name"]==spec["name"],"whole literal case and actual individual report")
        need(n["status"]=="PASS_PUBLIC_NATIVE_OBSERVATION" and r["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and n["updates"]==r["updates"]==5 and n["snapshot_count"]==r["snapshot_count"]==spec["expected_snapshot_count"] and n["normal_public_releases_complete"],"complete actual training outcomes")
        declared=list(scalar_option_words(spec["options"]));actual=r["actual_options"]
        need(n["wire_config_words"]==declared,"all eight actual F32 optimizer option words")
        numeric=[actual["lr"],*actual["betas"],actual["eps"],actual["weight_decay"]]
        need(numeric==[struct.unpack("<f",struct.pack("<I",word))[0] for word in declared[:5]] and
             actual["amsgrad"]==spec["options"]["amsgrad"] and actual["maximize"]==spec["options"]["maximize"],
             "actual fixed Torch options equal the original exact F32 wire scalars")
        replay(directory,n,spec);name=spec["name"];group(n["inputs"],r["inputs"],name+"/inputs")
        need(len(n["cycles"])==len(r["cycles"])==len(spec["cycles"])==8,"every declared training cycle")
        for wanted,nc,rc in zip(spec["cycles"],n["cycles"],r["cycles"],strict=True):
            where=name+"/cycle"+str(wanted["index"])
            need(nc["index"]==rc["index"]==wanted["index"] and nc["action"]==rc["action"]==wanted["action"] and nc["option_words"]==n["wire_config_words"],"same actual actions and scalar inventory")
            if wanted["action"]=="ce":group(nc["forward"],rc["forward"],where+"/forward")
            else:need(nc["forward"] is rc["forward"] is None,"no artificial forward for None or zero")
            phase(nc["before_step"],rc["before_step"],where+"/before");phase(nc["after_step"],rc["after_step"],where+"/after")
            if nc["gradient_same_as_previous"]!=rc["gradient_same_as_previous"]:differences.append(dict(where=where+"/gradient-identity",native=nc["gradient_same_as_previous"],reference=rc["gradient_same_as_previous"]))
        tensor(n["target_after"],r["target_after"],name+"/target-after")
        need(len(n["held_gradients"])==len(r["held_gradients"])==3,"three actual retained gradient objects")
        for j,(ng,rg) in enumerate(zip(n["held_gradients"],r["held_gradients"],strict=True)):tensor(ng,rg,name+"/held"+str(j))
        group(n["held_states_after_optimizer_release"],r["held_states_after_optimizer_release"],name+"/states-after-release")
    need(counts["snapshots"]==counts["replayed_snapshots"]==1044 and counts["field_comparisons"]==12528 and counts["replayed_frames"]==N["frames"],"entire public-field and traffic populations")
    need(counts["float32_words"]==4944 and counts["exact_i64_words"]==48 and counts["exact_float64_step_words"]==0 and
         counts["exact_float32_words"]+counts["within_frozen_tolerance_words"]==4944,
         "all original finite F32 and exact I64 logical words accounted for")
    wire_totals={name:sum(row[name] for row in wire_case_reports) for name in
                 ("frames","snapshots","literal_factories","group_inventories","state_inventories","state_publications",
                  "gradient_queries","dtype_queries","dtype_updates","held_gradient_identities","held_state_identities")}
    need(wire_totals==dict(frames=4110,snapshots=1044,literal_factories=60,group_inventories=96,
         state_inventories=384,state_publications=672,gradient_queries=216,dtype_queries=0,dtype_updates=0,
         held_gradient_identities=36,held_state_identities=42),"all independently derived actual public command populations")
    for p,want in list(inputs.items()):get(p,want)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure reader attempted no backend execution")
    result=dict(schema="heptatorch.ce-adam-adamw-public3595.complete-public-e2e-join.v1",status="FAIL_PUBLIC_E2E_COMPARISON" if differences else "PASS_CE_ADAM_ADAMW12_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC",
        cases=12,cycles=96,counters=counts,difference_count=len(differences),differences=differences,policy=policy,wire_totals=wire_totals,wire_cases=wire_case_reports,source=N["source"],native=N["native"],cases_file=pin(plan_raw),fixed_reference=pin(Rraw),native_observation=pin(Nraw),inputs=inputs,audit=AUDIT,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,original_14_field_CE_E2E_matrix_replaced=False,legacy_fourteen_field_Owner_qualification='OPEN',independent_public_qualification=True,full_PyTorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False);(a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ("status","cases","cycles","counters","difference_count")}),flush=True);return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())
