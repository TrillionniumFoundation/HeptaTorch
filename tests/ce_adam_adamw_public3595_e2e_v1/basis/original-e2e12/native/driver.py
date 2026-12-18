"""Observe real CE/backward/owned-optimizer updates with the unchanged full Owner transport."""
import importlib.util,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def module(name):
    p=HERE/(name+".py");s=importlib.util.spec_from_file_location("ce_optimizer_e2e_"+name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def observe(binary,out,spec):
    O=module("observer");wire=module("protocol");memory=module("memory");lifetime=module("lifetime")
    n=O.Observer(binary,out,wire,memory,lifetime)
    row=dict(name=spec["name"],spec=spec,status="FAIL",inputs={},cycles=[],held_gradients=[],held_states_after_optimizer_release={},snapshot_count=0,error=None)
    owned=[];held=[];held_state={};previous=None;opt=None;p=None
    def keep(token):
        need(type(token) is int and token>0,"real public Tensor handle")
        if token in owned:need(memory.Memory(n.after["bytes"]).node(token)[25]==1,"repeated publication has one public ownership flag")
        else:owned.append(token)
        return token
    def drop(token):
        need(token in owned,"drop exactly one actual public Tensor reference")
        n.one((41,token));owned.remove(token)
    def make(source):
        token,handles=n.create(source);need(handles==[token],"literal contiguous complete Tensor factory")
        return keep(token)
    def snap(token):
        if token is None or token==0:return None
        value=n.tensor(token);need(set(value)==set(FIELDS)|{"node_words"} and len(value["node_words"])==84,"all fourteen fields and entire descriptor")
        row["snapshot_count"]+=1;return value
    def grad():
        r=n.one((91,p));need(r["payload"]==b"","original public gradient query")
        g=r["value"]
        if g:
            keep(g)
            if g not in held:held.append(g)
        return g
    def state_handles():
        inventory=n.one((76,opt,0,0));iv=struct.unpack("<"+"Q"*(len(inventory["payload"])//8),inventory["payload"])
        values=[n.one((77,opt,0,0,i))["value"] for i in range(1,len(names)+1)]
        if any(values):
            need(all(values) and len(set(values+[p]))==len(names)+1,"independent complete owned state objects")
            need(iv[1]==(30 if len(names)==4 else 14) and len(iv)==(10 if len(names)==4 else 8),"complete original state inventory")
            for name,t in zip(names,values,strict=True):keep(t);held_state[name]=t
        else:need(iv[1]==0 and len(iv)==8,"None keeps state absent before first gradient")
        return {name:t for name,t in zip(names,values,strict=True) if t}
    def phase():
        g=grad();st=state_handles()
        return dict(parameter=snap(p),gradient=snap(g),state={name:snap(t) for name,t in st.items()}),g
    lifetime_before=None
    try:
        need(n.one((53,))["value"]==1,"original complete Owner audit before construction")
        p=make(spec["parameter"]);target=make(spec["target"])
        lifetime_before=lifetime.capture(memory,n.after["bytes"])
        o=spec["options"];cfg=[wire.bits(x) for x in (o["lr"],*o["betas"],o["eps"],o["weight_decay"])]
        cfg += [int(o["amsgrad"]),int(o["maximize"]),0]
        group=[1,0]+[0]*8+[p]
        Q=lambda xs:struct.pack("<"+"Q"*len(xs),*xs)
        opt=n.one((71,1 if spec["algorithm"]=="Adam" else 2,wire.Payload(Q(cfg)),wire.Payload(Q([1]+group))))["value"]
        need(opt>0 and spec["scalar_mode"]=="wire_f32","actual owned optimizer with exact wire scalars")
        names=("step","exp_avg","exp_avg_sq","max_exp_avg_sq")[:4 if o["amsgrad"] else 3]
        row["wire_config_words"]=cfg;row["inputs"]={"parameter":snap(p),"target":snap(target)};updates=0
        for cycle in spec["cycles"]:
            action=cycle["action"];forward=None
            if action=="none":n.one((73,opt,1))
            elif action=="zero_grad":
                need(grad()!=0,"zero-gradient step starts with an actual defined binding")
                n.one((73,opt,0))
            elif action=="ce":
                n.one((73,opt,1))
                loss=keep(n.one((63271,1,p,target,spec["reduction"],spec["ignore_index"]&((1<<64)-1),0,0))["value"])
                seed=make(cycle["seed"]);forward=dict(loss=snap(loss),seed=snap(seed))
                opcode=cycle["backward_opcode"];rec=n.one((opcode,loss,seed,0))
                if opcode==57:need(rec["value"]==1 and rec["payload"]==b"","complete original ordinary57 success")
                else:
                    need(opcode==58 and rec["value"]==0 and len(rec["payload"])==32,"complete original partial58 success")
                    partial=list(struct.unpack("<4Q",rec["payload"]))
                    need(partial==[0,3,1,0],"CE loss, logsoftmax and required leaf visited exactly once")
                drop(loss);drop(seed)
            else:raise ValueError("undeclared gradient action")
            before,g=phase()
            if action=="zero_grad":need(before["gradient"]["logical_hex"]=="00"*24,"defined complete positive-zero gradient")
            n.one((72,opt));after,g=phase()
            if action=="none":need(before==after and after["gradient"] is None,"None skips parameter and every state/version byte")
            else:
                updates+=1;need(struct.unpack("<f",bytes.fromhex(after["state"]["step"]["logical_hex"]))[0]==updates,"one scalar step increment per defined gradient")
            same=None if not g or previous is None else g==previous
            if g:previous=g
            row["cycles"].append(dict(index=cycle["index"],action=action,forward=forward,before_step=before,after_step=after,gradient_same_as_previous=same))
        row["target_after"]=snap(target);row["held_gradients"]=[snap(g) for g in held]
        n.one((73,opt,1));n.one((78,opt));opt=None
        row["held_states_after_optimizer_release"]={name:snap(held_state[name]) for name in names}
        need(len(held)==3 and updates==spec["expected_updates"]==5,"all three actual gradient objects and five updates")
        for token in list(reversed(owned)):drop(token)
        need(n.one((53,))["value"]==1,"full Owner audit after every public and optimizer release")
        row["final_complete_lifetime"]=lifetime.finish(memory,n.after["bytes"],lifetime_before)
        need(row["snapshot_count"]==spec["expected_snapshot_count"],"complete frozen snapshot population")
        row.update(status="PASS_COMPLETE_OBSERVATION_ONLY",updates=updates)
    except BaseException:row["error"]=traceback.format_exc()
    finally:
        if opt is not None:
            try:n.one((73,opt,1));n.one((78,opt));opt=None
            except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc())
        for token in list(reversed(owned)):
            try:drop(token)
            except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),actual_pid=n.s.pid,native_exit_code=n.s.exit_code,native_executed=True,Torch_executed=False)
        O.save(out/"report.json",row)
    return row
