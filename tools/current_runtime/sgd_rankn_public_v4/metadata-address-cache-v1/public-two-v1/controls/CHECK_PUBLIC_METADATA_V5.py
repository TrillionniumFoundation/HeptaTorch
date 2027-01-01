#!/usr/bin/env python3
"""Complete public-frame rank-N SGD source diagnostic using the unchanged VM.

Expected dyadic arithmetic is an independent assertion, never a HIA callee cut.
This executes no native code, Torch, external Owner transaction or qualification.
"""
import argparse, gc, gzip, hashlib, importlib.util, itertools, json, os
from pathlib import Path
import platform, re, resource, signal, struct, sys, time, traceback
from fractions import Fraction
OLD=(15674964,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd")
NEW=(15737580,"9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
VM_PIN=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
CASES_PIN=(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7")
MAGIC=3978420459511174216
MAX_STEPS=20000000
def need(ok,label):
    if not ok:raise AssertionError(label)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
      git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed complete "+str(p));return b
def source(b,n):
    f={m[1].decode():m[0].decode() for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M)}
    need(len(f)==n,"complete function population");return f
def scalar_bits(value,dtype):
    return int.from_bytes(struct.pack("<f" if dtype==0 else "<d",float(value)),"little")
def config_words(lr=.25,momentum=0,dampening=0,decay=0,nesterov=0,maximize=0):
    return [scalar_bits(x,4) for x in (lr,momentum,dampening,decay)]+[nesterov,maximize]
def expected_step(p,g,config,buffer=None):
    lr,momentum,dampening,decay,nesterov,maximize=config
    p=[Fraction(x) for x in p];g=[Fraction(x) for x in g]
    lr,momentum,dampening,decay=map(Fraction,(lr,momentum,dampening,decay))
    effective=[(-x if maximize else x)+decay*y for x,y in zip(g,p)]
    if momentum:
        buf=list(effective) if buffer is None else [momentum*Fraction(x)+(1-dampening)*y for x,y in zip(buffer,effective)]
        direction=[x+momentum*y for x,y in zip(effective,buf)] if nesterov else buf
    else:buf=buffer;direction=effective
    return [x-lr*y for x,y in zip(p,direction)],buf
def forbid(event,args):
    if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn") or event.startswith("socket."):
        raise PermissionError("source diagnostic forbids process/network: "+event)
def physical_version(p):
    s=p.stat()
    return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read_binding(path,want):
    import stat
    need(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),"whole input regular path")
    before=physical_version(path)
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"]==1,"whole input regular single link")
    body=fixed(path,(want["bytes"],want["sha256"]))
    after=physical_version(path)
    need(before==after,"whole input stable read")
    return dict(path=str(path),content=pin(body),physical_before=before,physical_after=after)
def bind_final_inputs(a):
    root=a.package
    p=root/"PROFILE.json"
    record=read_binding(p,dict(bytes=52455,sha256="56110f047fb1bc7118d6bbfd755cd2d356c312f03d5b9c6b1e31bdcd06cbcefb"))
    profile=json.loads(p.read_bytes())
    expected=dict(profile["files"])
    for role in ("builder","stack_inspector"):
        row=profile[role]
        need(row["path"] not in expected,"distinct complete package role")
        expected[row["path"]]={k:row[k] for k in ("bytes","sha256")}
    need(len(expected)==112 and "PROFILE.json" not in expected,"complete113 package population")
    need(profile["source_counts"]==dict(blocks=44599,functions=4525,instructions=210366,units_planned=64),"exact final population")
    need(a.candidate==root/"source82/tools/current_runtime/source/runtime.hepta","candidate role is final complete package")
    records=[dict(role="package/PROFILE.json",**record)]
    for rel,want in sorted(expected.items()):
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"safe fixed package member")
        records.append(dict(role="package/"+rel,**read_binding(root/rel,want)))
    for role,path,want in (("original",a.original,OLD),("VM",a.vm,VM_PIN),("cases",a.cases,CASES_PIN)):
        records.append(dict(role=role,**read_binding(path,dict(bytes=want[0],sha256=want[1]))))
    need(len(records)==116,"complete113 package plus three original inputs")
    return records
def recheck_final_inputs(records):
    after=[]
    for before in records:
        now=dict(role=before["role"],**read_binding(Path(before["path"]),before["content"]))
        need(now==before,"complete lifecycle input unchanged "+before["role"])
        after.append(now)
    return after
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("original","candidate","vm","cases","package","output"):ap.add_argument("--"+k,type=Path,required=True)
    ap.add_argument("--case",type=int,required=True);ap.add_argument("--smoke",action="store_true")
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(120);os.nice(max(0,19-os.nice(0)));began=time.monotonic();cpu=time.process_time()
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.public61130.rankn-v4.finite-source-diagnostic.v1",status="FAIL",
      case=a.case,smoke=a.smoke,files=[],observations=[],snapshots=[],native_executed=False,Torch_executed=False,
      source_constructed_trial_Owner=True,Owner_allocation_drop_rollback_host_executed=False,
      aggregate_cgroup_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,
      new_declaration_qualification=False,global_default_qualifications=0,
      explicit_R53_current110_same_nonadditive_qualifications=2,
      limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,original_VM_steps_per_instance=MAX_STEPS))
    called=set();owner=None
    def emit(name,body,packed=False):
        raw=gzip.compress(body,compresslevel=6,mtime=0) if packed else body
        if packed:need(gzip.decompress(raw)==body,"full gzip inverse")
        p=a.output/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==raw,"complete output readback")
        row=dict(path=name,**pin(raw))
        if packed:row["decoded"]=pin(body)
        report["files"].append(row);return row
    def trace(m,label,result=None,error=None):
        called.update(m.calls)
        return dict(label=label,result=result,exception=error,steps=m.steps,calls=dict(m.calls),
          blocks=[[f,b,n] for (f,b),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,
          store_trace_scope="Original VM stores omit buffer identity; complete distinct input/output/trial/scratch before and after are separately retained.")
    def frame(words,payload=b""):
        need(len(words)==8,"complete record")
        return struct.pack("<12Q",MAGIC,1,96+len(payload),1,*words)+payload
    def sgd_frame(handle,buffer=0,config=None,version=4,reserved=0,offset=96,payload_length=48):
        payload=struct.pack("<6Q",*(config or config_words()))[:payload_length]
        return frame([61130,version,handle,buffer,offset,reserved,0,0],payload)
    def invoke(texts,state,request,label):
        m=VM.VM(texts,maximum_steps=MAX_STEPS);o=bytearray(256);scratch=bytearray(5056)
        need(len({id(request),id(o),id(state),id(scratch)})==4,"four disjoint buffer objects")
        before=[bytes(request),bytes(o),bytes(state),bytes(scratch)];result=None;error=None
        try:result=m.run("entry",[request,o,state,scratch])
        except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
        after=[bytes(request),bytes(o),bytes(state),bytes(scratch)]
        for role,b,c in zip(("request","response","trial-owner","scratch"),before,after):
            emit(label+"."+role+".before.gz",b,True);emit(label+"."+role+".after.gz",c,True)
        row=dict(label=label,result=result,exception=error,reply_words=list(struct.unpack_from("<10Q",o)),
          state_status=struct.unpack_from("<Q",state)[0],steps=m.steps,calls=dict(m.calls),
          complete_trace=emit(label+".complete-trace.json.gz",enc(trace(m,label,result,error)),True),
          all_before=[pin(x) for x in before],all_after=[pin(x) for x in after])
        report["observations"].append(row)
        print(json.dumps({k:row[k] for k in ("label","result","exception","reply_words","steps")}),flush=True)
        need(before[0]==after[0] and before[3]==after[3],"immutable request and unused scratch")
        need(error is None,"actual HIA call completed without host cut or source trap")
        return row
    def snapshot(texts,state,nodes,label):
        before=bytes(state);m=VM.VM(texts,maximum_steps=MAX_STEPS);values={}
        for node in nodes:
            p=m.run("dptr",[state,node]);rank=m.run("getw",[state,p])
            shape=m.run("rankn_shape_base",[state,node]);strides=m.run("rankn_stride_base",[state,node])
            dtype=m.run("tensor_dtype",[state,node]);count=m.run("getw",[state,p+8])
            need(rank<=64 and count<=6,"predeclared snapshot domain")
            width=4 if dtype==0 else 8
            bits=[]
            for index in range(count):
                address=m.run("u1524_rankn_fill_address",[state,node,index])
                need(address!=0,"original independent checked snapshot address")
                bits.append(m.run("typed_load",[state,address,width]))
            values[str(node)]=dict(node=node,descriptor=p,rank=rank,dtype=dtype,count=count,
              shape=[m.run("getw",[state,shape+8*i]) for i in range(rank)],
              strides=[m.run("getw",[state,strides+8*i]) for i in range(rank)],
              version=m.run("tversion",[state,node]),handle=m.run("getw",[state,p+192]),logical_bits=bits)
        need(bytes(state)==before and not m.stores,"all original-source snapshots read-only")
        emit(label+".snapshot-trace.json.gz",enc(trace(m,label,values)),True)
        report["snapshots"].append(dict(label=label,values=values));return values
    def expect_values(values,node,expected,version=None):
        got=values[str(node)]
        need(got["logical_bits"]==[scalar_bits(x,case["dtype"]) for x in expected],"complete exact dyadic logical result")
        need(got["shape"]==case["shape"] and got["rank"]==case["rank"],"complete shape preserved")
        if version is not None:need(got["version"]==version,"actual tensor version")
    def success(row,version=4):
        need(row["state_status"]==0 and row["reply_words"][3]==0 and row["reply_words"][5]==0,"public frame success")
        need(row["reply_words"][4]==61130 and row["reply_words"][8]==version and row["reply_words"][9]==0,"complete SGD reply mode/status")
        need(row["result"]==80,"complete sixteen-byte SGD payload")
    try:
        report["complete_input_bindings_before"]=bind_final_inputs(a)
        oldraw=fixed(a.original,OLD);newraw=fixed(a.candidate,NEW)
        original=source(oldraw,4483);candidate=source(newraw,4525)
        vmraw=fixed(a.vm,VM_PIN);casesraw=fixed(a.cases,CASES_PIN)
        spec=json.loads(casesraw);need(0<=a.case<len(spec["cases"]),"predeclared case index")
        case=spec["cases"][a.case];need(case["case"]==a.case,"predeclared exact case")
        report["spec"]=case;report["source"]=dict(original=pin(oldraw),candidate=pin(newraw),VM=pin(vmraw),cases=pin(casesraw))
        for name,body in (("original-runtime-source.hepta",oldraw),("candidate-runtime-source.hepta",newraw)):
            # Whole runtime identities are retained; exact full source is held by
            # the source-generation capsule, not repeated per diagnostic case.
            report.setdefault("complete_source_identities",{})[name]=pin(body)
        emit("FIXED_ORIGINAL_VM.py",vmraw)
        emit("PREDECLARED_CASES.json",casesraw)
        m_spec=importlib.util.spec_from_file_location("exact_original_source_vm",a.vm)
        VM=importlib.util.module_from_spec(m_spec);m_spec.loader.exec_module(VM)
        sys.addaudithook(forbid)
        def construct_wire(strides,logical):
            if not logical:storage=[]
            else:
                offsets=[]
                for index in itertools.product(*(range(x) for x in case["shape"])):
                    offsets.append(sum(x*y for x,y in zip(index,strides)))
                need(len(offsets)==len(logical) and len(set(offsets))==len(offsets),"independent fixture mapping")
                storage=[-8]*(max(offsets)+1)
                for off,value in zip(offsets,logical):storage[off]=value
            words=[case["dtype"],case["rank"],0,len(storage)]+case["shape"]+strides
            geometry=struct.pack("<"+"Q"*len(words),*words)
            data=b"".join(struct.pack("<f" if case["dtype"]==0 else "<d",x) for x in storage)
            return geometry+data,len(geometry),len(data),storage
        m=VM.VM(original,maximum_steps=MAX_STEPS)
        owner=bytearray(139264+m.run("so_state_size",[64,262144]))
        initial=bytes(owner);need(m.run("init_state",[owner,64,262144])==1,"original initialization")
        handles=[];nodes=[]
        for role,strides,logical in (("parameter",case["parameter_strides"],case["logical_parameter_values"]),
            ("gradient",case["gradient_strides"],case["logical_gradient_values"])):
            wire,glen,dlen,storage=construct_wire(strides,logical)
            emit("fixture."+role+".wire.gz",wire,True)
            node=m.run("rankn_create_from_wire",[wire,owner,0,glen,glen,dlen,0])
            need(node!=0 and m.run("getw",[owner,0])==0,"original complete rank-N constructor "+role)
            handle=m.run("rankn_created_result",[owner,node,node])
            need(handle!=0,"original public result "+role)
            if role=="parameter":
                need(m.run("u1524_rankn_leaf_enable",[owner,handle])==handle,"original leaf enable")
            nodes.append(node);handles.append(handle)
        parameter,gradient=nodes;ph,gh=handles
        report["fixture"]=dict(parameter=parameter,gradient=gradient,handles=handles,
          input_owner=pin(initial),output_owner=pin(bytes(owner)))
        emit("fixture.initial-owner.gz",initial,True);emit("fixture.complete-owner.gz",bytes(owner),True)
        emit("fixture.complete-trace.json.gz",enc(trace(m,"complete original source construction",report["fixture"])),True)
        del m;gc.collect()
        baseline=bytes(owner)
        initial_values=snapshot(candidate,owner,nodes,"fixture")
        expect_values(initial_values,parameter,case["logical_parameter_values"],0)
        expect_values(initial_values,gradient,case["logical_gradient_values"],0)
        undefined=bytearray(baseline)
        none_row=invoke(candidate,undefined,sgd_frame(ph),"undefined-gradient-no-op")
        success(none_row)
        no_values=snapshot(candidate,undefined,nodes,"undefined-gradient")
        expect_values(no_values,parameter,case["logical_parameter_values"],0)
        owner=bytearray(baseline)
        assignment=invoke(candidate,owner,frame([92,ph,gh,0,0,0,0,0]),"public92-gradient-assignment")
        need(assignment["state_status"]==0 and assignment["reply_words"][3]==0 and assignment["reply_words"][5]==0,"real public92 success")
        bind=VM.VM(candidate,maximum_steps=MAX_STEPS);bound=bind.run("gradient_binding",[owner,parameter])
        need(bound==gradient and not bind.stores,"actual assigned source gradient identity")
        emit("binding.complete-trace.json.gz",enc(trace(bind,"real gradient binding",bound)),True)
        assigned=bytes(owner)
        old_owner=bytearray(assigned)
        old_row=invoke(original,old_owner,sgd_frame(ph,version=3),"original-version3")
        if case["rank"]>4:
            validator_owner=bytearray(assigned)
            validator=VM.VM(original,maximum_steps=MAX_STEPS)
            old_valid=validator.run("r43_sgd_node_valid_v2",[validator_owner,parameter,case["dtype"],1])
            old_status=struct.unpack_from("<Q",validator_owner)[0]
            need(old_valid==0 and old_status in (7,9),"original complete node validator reaches argument or invalid refusal")
            need(old_row["state_status"]==old_status and old_row["reply_words"][3]==old_status,"old public high-rank exact source-defined refusal reproduced")
            report["old_high_rank_refusal"]=dict(validator_result=old_valid,state_status=old_status,public_status=old_row["reply_words"][3])
            emit("original-node-admission.before-owner.gz",assigned,True)
            emit("original-node-admission.after-owner.gz",bytes(validator_owner),True)
            emit("original-node-admission.complete-trace.json.gz",enc(trace(validator,"complete original high-rank admission",old_valid)),True)
            del validator,validator_owner;gc.collect()
        else:success(old_row,3)
        fallback_owner=bytearray(assigned)
        fallback=invoke(candidate,fallback_owner,sgd_frame(ph,version=3),"candidate-unchanged-version3")
        need(bytes(fallback_owner)==bytes(old_owner),"whole original version3 Owner preserved")
        for key in ("result","exception","reply_words","state_status","all_before","all_after"):
            need(fallback[key]==old_row[key],"complete version3 observable "+key)
        for role in ("request","response","trial-owner","scratch"):
            for moment in ("before","after"):
                left=gzip.decompress((a.output/("original-version3."+role+"."+moment+".gz")).read_bytes())
                right=gzip.decompress((a.output/("candidate-unchanged-version3."+role+"."+moment+".gz")).read_bytes())
                need(left==right,"whole version3 "+role+" "+moment+" byte equality")
        report["whole_version3_old_new_buffers_equal"]=True
        plain_owner=bytearray(assigned)
        plain=invoke(candidate,plain_owner,sgd_frame(ph),"candidate-version4-plain")
        success(plain)
        expected,unused=expected_step(case["logical_parameter_values"],case["logical_gradient_values"],(.25,0,0,0,0,0))
        values=snapshot(candidate,plain_owner,nodes,"plain")
        expect_values(values,parameter,expected,1);expect_values(values,gradient,case["logical_gradient_values"],0)
        if case["rank"]<=4:
            need(bytes(old_owner)==bytes(plain_owner),"whole low-rank original and new Owners equal")
            old_words=list(old_row["reply_words"]);old_words[8]=4
            need(old_words==plain["reply_words"],"low-rank response only explicit mode differs")
        if not a.smoke:
            mom_owner=bytearray(assigned)
            first_config=(.25,.5,0,0,0,0)
            first=invoke(candidate,mom_owner,sgd_frame(ph,config=config_words(*first_config)),"momentum-first")
            success(first);bh=first["reply_words"][6];need(bh!=0,"new live momentum buffer handle")
            reader=VM.VM(candidate,maximum_steps=MAX_STEPS);bn=reader.run("rankn_previous_public_node",[mom_owner,bh])
            need(bn not in (0,parameter,gradient) and not reader.stores,"distinct live buffer")
            emit("momentum-buffer-resolve.complete-trace.json.gz",enc(trace(reader,"buffer resolve",bn)),True)
            ep,eb=expected_step(case["logical_parameter_values"],case["logical_gradient_values"],first_config)
            first_values=snapshot(candidate,mom_owner,nodes+[bn],"momentum-first")
            expect_values(first_values,parameter,ep,1);expect_values(first_values,bn,eb,0)
            continued_config=(.25,.5,.25,0,0,0)
            continued=invoke(candidate,mom_owner,sgd_frame(ph,bh,config_words(*continued_config)),"momentum-continued-dampening")
            success(continued);need(continued["reply_words"][6]==bh,"same public buffer identity")
            ep,eb=expected_step(ep,case["logical_gradient_values"],continued_config,eb)
            continued_values=snapshot(candidate,mom_owner,nodes+[bn],"momentum-continued")
            expect_values(continued_values,parameter,ep,2);expect_values(continued_values,bn,eb,2)
            for label,config in (("nesterov-first",(.25,.5,0,0,1,0)),("decay-maximize-first",(.25,.5,0,.125,0,1))):
                trial=bytearray(assigned)
                row=invoke(candidate,trial,sgd_frame(ph,config=config_words(*config)),label);success(row)
                bh2=row["reply_words"][6];reader2=VM.VM(candidate,maximum_steps=MAX_STEPS)
                bn2=reader2.run("rankn_previous_public_node",[trial,bh2]);need(bn2!=0 and not reader2.stores,"actual new momentum identity")
                emit(label+".buffer-resolve.complete-trace.json.gz",enc(trace(reader2,label+" resolve",bn2)),True)
                ep2,eb2=expected_step(case["logical_parameter_values"],case["logical_gradient_values"],config)
                v2=snapshot(candidate,trial,nodes+[bn2],label)
                expect_values(v2,parameter,ep2,1);expect_values(v2,bn2,eb2,0)
            negative=[
              ("negative-learning-rate",sgd_frame(ph,config=config_words(lr=-.25)),7),
              ("invalid-nesterov",sgd_frame(ph,config=config_words(nesterov=1)),7),
              ("invalid-maximize",sgd_frame(ph,config=config_words(maximize=2)),7),
              ("reserved-word",sgd_frame(ph,reserved=1),7),
              ("misaligned-payload",sgd_frame(ph,offset=97),100),
              ("truncated-payload",sgd_frame(ph,payload_length=40),100),
              ("unknown-version",sgd_frame(ph,version=99),7)]
            for label,request,error_code in negative:
                trial=bytearray(assigned);row=invoke(candidate,trial,request,label)
                need(row["reply_words"][3]==error_code,"exact predeclared protocol/config refusal")
                v=snapshot(candidate,trial,nodes,label)
                expect_values(v,parameter,case["logical_parameter_values"],0)
                expect_values(v,gradient,case["logical_gradient_values"],0)
        report["status"]="PASS_SOURCE_SMOKE_ONLY" if a.smoke else "PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY"
        report["original_external_callees_executed"]=sorted(called-(set(original)|set(candidate)))
        need(report["original_external_callees_executed"]==[],"no external execution or host cut")
        report["complete_input_bindings_after"]=recheck_final_inputs(report["complete_input_bindings_before"])
        report["final_full_package_population"]=113
        report["final_complete_runtime_functions"]=4525
    except BaseException as e:
        report["status"]="FAIL"
        report["failure"]=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None),traceback=traceback.format_exc())
        if owner is not None:emit("failure.current-owner.gz",bytes(owner),True)
    finally:
        report["elapsed_seconds"]=time.monotonic()-began;report["cpu_seconds"]=time.process_time()-cpu
        report["python"]=sys.version;report["platform"]=sys.platform+" / "+" / ".join(os.uname())
        report["resource_observed"]=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),aggregate_cgroup_enforced=False)
        report["maximum_rss_native_units"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report["executed_source_functions"]=sorted(called)
        report["observed_original_resource_admission"]=dict(
            CPU_seconds=report["cpu_seconds"]<=90,
            worker_wall_seconds=report["elapsed_seconds"]<=120,
            configured_CPU=report["resource_observed"]["CPU"]==[90,90],
            configured_AS=report["resource_observed"]["AS"]==[2147483648,2147483648],
            nice=report["resource_observed"]["nice"]==19)
        if report["status"].startswith("PASS_") and not all(report["observed_original_resource_admission"].values()):
            report["semantic_predicates_status"]=report["status"]
            report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
        p=a.output/"REPORT.json";b=enc(report)
        with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==b,"complete report readback")
        signal.alarm(0)
        print(json.dumps(dict(status=report["status"],elapsed_seconds=report["elapsed_seconds"],failure=report.get("failure"),report=pin(b)),sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
