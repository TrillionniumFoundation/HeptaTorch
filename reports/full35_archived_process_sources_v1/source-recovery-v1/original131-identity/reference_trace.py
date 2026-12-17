"""Record the original live Torch comparison's full expected bytes at its hash boundary."""
import builtins
import json
from pathlib import Path
import struct
import types

class Capture:
    def __init__(self,S,original,source_path,native_root,output,plan):
        self.S=S;self.original=original;self.source_path=Path(source_path)
        self.native_root=Path(native_root);self.output=Path(output)
        self.output.mkdir(parents=True);self.plan=list(plan);self.rows=[];self.calls=0
    def execute_definitions(self,code,scope):
        expected=compile(self.original,str(self.source_path),"exec",dont_inherit=True,optimize=0)
        self.S.need(self.calls==0 and isinstance(code,types.CodeType)
          and code.co_filename==expected.co_filename and code.co_code==expected.co_code
          and code.co_consts==expected.co_consts and code.co_names==expected.co_names
          and scope["__file__"]==str(self.source_path)
          and scope["__name__"]=="generator712_original24_definitions","exact original live oracle definitions")
        self.calls+=1;builtins.exec(code,scope)
        self.S.need(scope["PLAN"]==self.plan,"unchanged complete original24 plan")
        comparison=scope["Comparison"];original_init=comparison.__init__;capture=self
        def observed_init(instance,native,torch):
            original_init(instance,native,torch)
            index=len(capture.rows);capture.S.need(index<len(capture.plan),"one reference per original case")
            directory=capture.output/("case-%02d"%index);directory.mkdir()
            row=dict(index=index,case=capture.plan[index],actual_native_pid=native.process.pid,
                     channels={},events=[],streams={},native=native)
            capture.rows.append(row)
            for kind,attribute in (("values","reference_values_hash"),("states","reference_states_hash")):
                original_hash=getattr(instance,attribute);stream=(directory/(kind+".bin")).open("xb")
                row["channels"][kind]=dict(path="case-%02d/%s.bin"%(index,kind),bytes=0)
                row["streams"][kind]=stream
                class HashTap:
                    def __init__(self,channel,hasher):self.channel,self.hasher=channel,hasher
                    def update(self,raw):
                        capture.append(row,self.channel,raw);return self.hasher.update(raw)
                    def __getattr__(self,name):return getattr(self.hasher,name)
                setattr(instance,attribute,HashTap(kind,original_hash))
            row["comparison"]=instance
        comparison.__init__=observed_init
    def append(self,row,kind,raw):
        self.S.need(type(raw) is bytes,"actual original Torch comparison hash input bytes")
        native=row["native"];frames=native.audit_child["frames"]
        self.S.need(native.frames==len(frames) and frames,"original comparison follows one complete native reply")
        frame=frames[-1];self.S.need(frame["original_call_returned"] and frame["error"] is None,"complete actual compared frame")
        directory=self.native_root/frame["directory"]
        request=(directory/"request.bin").read_bytes();response=(directory/"response.bin").read_bytes()
        self.S.need(self.S.sha(request)==frame["request_sha256"] and self.S.sha(response)==frame["response_sha256"],
                    "actual full compared wire bytes")
        op=struct.unpack_from("<Q",request,24)[0]
        self.S.need((kind=="states" and op==5 and len(raw)==5056) or (kind=="values" and 8<=op<=15),
                    "unchanged original state/value comparison boundary")
        self.S.need(struct.unpack_from("<Q",response,24)[0]==0 and response[80:]==raw,"original expected bytes match complete actual payload")
        channel=row["channels"][kind];offset=channel["bytes"]
        row["streams"][kind].write(raw);channel["bytes"]+=len(raw)
        row["events"].append(dict(index=len(row["events"]),kind=kind,offset=offset,bytes=len(raw),
           sha256=self.S.sha(raw),native_frame=frame["index"],
           actual_request_sha256=frame["request_sha256"],actual_response_sha256=frame["response_sha256"]))
    def finish(self,group,original_report):
        rows=[]
        for row in self.rows:
            for stream in row["streams"].values():stream.close()
            for kind,channel in row["channels"].items():
                raw=(self.output/channel["path"]).read_bytes()
                self.S.need(len(raw)==channel["bytes"],"all recorded original reference bytes")
                channel["sha256"]=self.S.sha(raw)
            rows.append({k:row[k] for k in ("index","case","actual_native_pid","channels","events")})
        successful=group is not None and group.get("status")=="PASS"
        if successful:
            self.S.need(self.calls==1 and len(rows)==24 and [r["case"] for r in rows]==self.plan,"all original24 reference channels")
            self.S.need(original_report["status"]=="PASS" and original_report["cases"]==24,"actual complete original oracle")
            for captured,actual in zip(rows,original_report["rows"]):
                self.S.need(captured["case"]==actual["case"] and
                  captured["channels"]["values"]["bytes"]==actual["exact_values"]*8 and
                  captured["channels"]["states"]["bytes"]==actual["serialized_state_bytes_compared"] and
                  captured["channels"]["values"]["sha256"]==actual["reference_values_sha256"] and
                  captured["channels"]["states"]["sha256"]==actual["reference_states_sha256"],
                  "all full recorded expected bytes equal original reference hashes and counts")
        report=dict(schema="heptatorch.generator131.original24.full-reference-bytes.v1",
          status="PASS_COMPLETE_ORIGINAL24_EXPECTED_BYTES" if successful else "PARTIAL_ACTUAL_ORIGINAL_REFERENCE_BYTES",
          original_source=self.S.pin(self.original),cases=rows,original_comparison_methods_unchanged=True,
          observed_original_hash_update_inputs=True,reference_bytes_produced_by_native=False,
          full_original131_qualified=False)
        self.S.save(self.output/"report.json",report);return report

def verify(S,root,native_root,group,original,inputs):
    report=json.loads(inputs.bind(root/"report.json"))
    S.need(report["status"]=="PASS_COMPLETE_ORIGINAL24_EXPECTED_BYTES"
      and report["original_comparison_methods_unchanged"] is True and report["observed_original_hash_update_inputs"] is True
      and report["reference_bytes_produced_by_native"] is False and len(report["cases"])==24,
      "complete fixed original live expected-byte observations")
    S.need(group["cases"]==original["cases"]==len(group["native_children"])==len(original["rows"])==24,
           "all24 original actual children and original comparison rows")
    total_values=total_states=events=0;expected_files={"report.json"}
    for index,(row,child,actual) in enumerate(zip(report["cases"],group["native_children"],original["rows"])):
        S.need(row["index"]==index and row["case"]==child["case"]==actual["case"]
               and row["actual_native_pid"]==child["pid"],"actual same original24 child and case")
        buffers={};offsets={"values":0,"states":0};used=set()
        for kind,channel in row["channels"].items():
            S.need(kind in offsets,"exact reference channel")
            expected_files.add(channel["path"])
            raw=inputs.bind(root/channel["path"],channel["sha256"])
            S.need(len(raw)==channel["bytes"],"entire actual original expected channel")
            buffers[kind]=raw
        S.need(set(buffers)==set(offsets),"both complete expected channels")
        for at,event in enumerate(row["events"]):
            kind=event["kind"];number=event["native_frame"]
            S.need(event["index"]==at and kind in offsets and event["offset"]==offsets[kind]
                   and number not in used and 0<=number<len(child["frames"]),"all exact ordered unique comparison events")
            frame=child["frames"][number];path=native_root/frame["directory"]
            request=inputs.bind(path/"request.bin",event["actual_request_sha256"])
            response=inputs.bind(path/"response.bin",event["actual_response_sha256"])
            S.need(event["actual_request_sha256"]==frame["request_sha256"]
                   and event["actual_response_sha256"]==frame["response_sha256"],"original actual complete frame identity")
            expected=buffers[kind][offsets[kind]:offsets[kind]+event["bytes"]]
            S.need(len(expected)==event["bytes"] and S.sha(expected)==event["sha256"]
                   and response[80:]==expected and struct.unpack_from("<Q",response,24)[0]==0,
                   "every complete actual response payload equals actual full Torch expected bytes")
            opcode=struct.unpack_from("<Q",request,24)[0]
            S.need((kind=="states" and opcode==5 and len(expected)==5056) or
                   (kind=="values" and 8<=opcode<=15),"exact original state/value comparison opcode")
            offsets[kind]+=len(expected);used.add(number);events+=1
        S.need(all(offsets[k]==len(buffers[k]) for k in offsets),"all expected reference bytes consumed")
        S.need(len(buffers["values"])==actual["exact_values"]*8
               and len(buffers["states"])==actual["serialized_state_bytes_compared"]
               and S.sha(buffers["values"])==actual["reference_values_sha256"]
               and S.sha(buffers["states"])==actual["reference_states_sha256"],"whole original expected hashes and denominators")
        total_values+=len(buffers["values"])//8;total_states+=len(buffers["states"])
    S.need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}==expected_files,
           "all and only complete49 reference artifacts")
    S.need(total_values==original["exact_values"] and total_states==original["serialized_state_bytes_compared"],
           "complete original24 aggregate expected bytes")
    return dict(cases=24,reference_files=49,exact_values=total_values,serialized_state_bytes=total_states,
                comparison_events=events,native_executed=False,Torch_executed=False)
