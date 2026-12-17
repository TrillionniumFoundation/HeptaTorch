"""Explicit zero-process transport for the unchanged original37 control body."""
import copy
import json
from pathlib import Path
import struct
import types

def factory(S,inputs,original,group,record_root,replay_output,image,owner):
    captured=group["native_children"]
    original_root=Path(record_root)/"controls/native"
    instances=[];audits=[]
    base_neutral=original.Neutral

    class Audit:
        def __init__(self,output,actual_image,images,tensor_owner=None,plan=None):
            S.need(not audits and Path(output)==Path(replay_output)/"native" and Path(actual_image)==image
                 and images=={str(image):S.IMAGE} and tensor_owner is owner
                 and plan==original.PRODUCTION_PLAN and len(captured)==len(plan)==6,
                 "exact original six-service replay admission")
            self.output=original_root;self.cursor=0;self.sessions=[];self.path_bindings=[]
            audits.append(self)

        def adopt(self,session,executable,constructor,case=None):
            S.need(case is None and callable(constructor) and Path(executable)==image
                 and self.cursor<len(captured),"only original complete six children")
            child=captured[self.cursor]
            S.need(child["case"]==original.PRODUCTION_PLAN[self.cursor]
                 and child["proc_exe_sha256"]==S.IMAGE
                 and inputs.bind(image)==image.read_bytes(),"same actual production image and ordered control")
            state=dict(child=child,frames=0,closed=False,pending=None,read_offset=0,written=False,stdin_closed=False)
            session.replay_state=state;session.audit_child=dict(frames=[])
            audit=self

            class Pipe:
                def write(self,data):
                    S.need(state["pending"] is not None and not state["written"]
                         and bytes(data)==state["pending"][0],"unchanged original complete write equals captured request")
                    state["written"]=True;return len(data)
                def flush(self):
                    S.need(state["written"],"original flush follows whole actual write")
                def close(self):
                    S.need(not state["stdin_closed"] and not state["closed"]
                         and state["pending"] is None and state["frames"]==len(child["frames"]),"all actual frames before original close")
                    state["stdin_closed"]=True

            class Process:
                def __init__(self):self.stdin=Pipe();self.returncode=None
                def communicate(self,*args,**kwargs):
                    S.need(args==() and kwargs=={"timeout":30} and self.stdin is None
                         and state["stdin_closed"] and not state["closed"],"one complete original normal close")
                    S.need(len(child["communications"])==1,"one actual close communication")
                    end=child["communications"][0];directory=audit.output/child["directory"]
                    stdout=inputs.bind(directory/"close-00.stdout",end["stdout_sha256"])
                    stderr=inputs.bind(directory/"close-00.stderr",end["stderr_sha256"])
                    S.need(end["stdout_EOF"] and end["stderr_EOF"] and end["exit_code"]==0
                         and end["stdout_bytes"]==len(stdout)==0 and end["stderr_bytes"]==len(stderr)==0,
                         "entire successful actual empty close streams")
                    state["closed"]=True;self.returncode=end["exit_code"];return stdout,stderr
                def kill(self):raise RuntimeError("pure replay never owns a live process")
                def poll(self):return self.returncode

            session.process=Process();self.sessions.append(session);instances.append(session);self.cursor+=1
            self.path_bindings.append(dict(case=child["case"],actual_pid=child["pid"],actual_native_directory=str(original_root/child["directory"]),
                                           native_executed=False,constructor_executed=False))

        def exact(self,session,size):
            state=session.replay_state
            S.need(type(size) is int and size>=0 and state["pending"] is not None and state["written"],"original read follows actual complete request")
            response=state["pending"][1];at=state["read_offset"]
            S.need(at+size<=len(response),"original parser stays within actual response")
            state["read_offset"]+=size;return response[at:at+size]

        def frame(self,session,body,invoke):
            state=session.replay_state;child=state["child"]
            S.need(not state["closed"] and state["pending"] is None and state["frames"]<len(child["frames"]),"next complete actual original frame")
            frame=child["frames"][state["frames"]];directory=self.output/frame["directory"]
            request=inputs.bind(directory/"request.bin",frame["request_sha256"])
            response=inputs.bind(directory/"response.bin",frame["response_sha256"])
            S.need(request==b"HTOWNR01"+struct.pack("<Q",len(body))+bytes(body)
                 and len(request)==frame["request_bytes"] and len(response)==frame["response_bytes"],
                 "unchanged original generated packet equals every actual captured wire byte")
            state.update(pending=(request,response),read_offset=0,written=False)
            result=invoke()
            S.need(state["written"] and state["read_offset"]==len(response)
                 and frame["original_call_returned"] is True and frame["error"] is None,
                 "unchanged original response parser consumes whole captured response")
            state["pending"]=None;state["frames"]+=1
            session.audit_child["frames"].append(copy.deepcopy(frame))
            return result

        def closing(self,session,failed,invoke):
            state=session.replay_state
            S.need(failed is False and not state["closed"]
                 and state["child"]["close_calls"]==[{"failed_argument":False,"returned":True,"error":None}],
                 "same original successful close contract")
            result=invoke();S.need(state["closed"],"original close consumed actual terminal");return result

        def cleanup(self):
            S.need(self.cursor==6 and all(s.replay_state["closed"] for s in self.sessions),"no missing or synthetic replay completion")

        def reports(self):
            S.need(self.cursor==6 and all(s.replay_state["closed"] and s.replay_state["frames"]==len(s.replay_state["child"]["frames"])
                                        for s in self.sessions),"all recorded service events consumed before original metadata is returned")
            return copy.deepcopy(captured)

    class Neutral(base_neutral):
        def exact(self,count):return self.audit.exact(self,count)

    return Audit,Neutral,instances,audits

class Tools:
    def __init__(self,S,P,inputs,old_group,actual,group,original_tools):
        self.S=S;self.rows=copy.deepcopy(old_group["tool_and_probe_processes"])
        self.entry_output=actual.records/"entry59/original"
        self.probe_image=old_group["actual_current51_probe_sha256"]
        self.reordered_image=old_group["actual_current51_reordered_image_sha256"]
        self.recorded=group["probe_processes"]
        self.transport=P.ToolReplay(self.recorded,self.entry_output,inputs)
        self.original_tools=original_tools
        linked=[r for r in self.rows if r["current51_object_probe_link"]]
        compiled=[r for r in self.rows if r["binary_sha256"]==S.COMPILER and r["exit_code"]==0
             and r["input_sha256"]==S.sha(inputs.bind(actual.stage/"qualifier/probe.hia"))]
        S.need(len(linked)==len(compiled)==1,"same complete actual probe origin")
        self.probe_object=inputs.bind(Path(compiled[0]["directory"])/"stdout.bin",compiled[0]["stdout_sha256"])
        self.path_bindings=[]
    def run(self,argv,**kwargs):
        index=self.transport.index
        result=self.transport.run(argv,**kwargs)
        row=copy.deepcopy(self.recorded[index]);self.rows.append(row)
        self.path_bindings.append(dict(actual_record_index=row["index"],actual_pid=row["pid"],
            replay_index=index,complete_transport=self.transport.path_bindings[-1]))
        return result
    def require_complete(self):
        self.S.need(self.transport.index==31 and len(self.rows)==102,"all original31 whole ABI requests consumed")
        self.original_tools.require_complete(self)

def replay(S,P,inputs,originals,old_group,actual,group,record_root,out,image,owner):
    controls=originals["controls"];client=originals["run"].loaded_module(Path(controls.__file__).parent/"client.py",
        inputs.bind(Path(controls.__file__).parent/"client.py"),"original37_pure_complete_client")
    target=out/"controls"
    Audit,Neutral,instances,audits=factory(S,inputs,controls,group,record_root,target,image,owner)
    tools=Tools(S,P,inputs,old_group,actual,group,originals["processes"].ToolAudit)
    old_audit,old_neutral=controls.Audit,controls.Neutral
    controls.Audit,controls.Neutral=Audit,Neutral
    try:result=controls.run(target,image,S.IMAGE,client.packet,owner,tools)
    finally:controls.Audit,controls.Neutral=old_audit,old_neutral
    S.need(result==group and len(instances)==6 and len(audits)==1
         and sum(s.replay_state["frames"] for s in instances)==18
         and all(s.replay_state["closed"] for s in instances),"all unchanged original37 assertions and complete actual events replayed")
    original=inputs.bind(Path(record_root)/"controls/report.json")
    replayed=inputs.bind(target/"report.json")
    S.need(original==replayed,"entire original37 native subgroup report reproduced byte-for-byte")
    for name in ("actual-generator-pool.bin","actual-tensor-pool.bin"):
        S.need(inputs.bind(target/name)==inputs.bind(Path(record_root)/"controls"/name),"both complete actual source Owners recreated only from captured raw bytes")
    return dict(original_report=S.pin(original),replayed_report=S.pin(replayed),cases=37,persistent_services=6,
       persistent_frames=18,complete_Owner_endpoints=36,probe_calls=31,
       original_controls_source_unchanged=True,original_Neutral_init_raw_close_unchanged=True,
       only_Audit_and_exact_read_transport_replaced=True,actual_native_path_bindings=audits[0].path_bindings,
       actual_probe_path_bindings=tools.path_bindings,native_executed=False,Torch_executed=False)
