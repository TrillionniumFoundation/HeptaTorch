"""Run all original 2,130 numerical cases and 14 controls on the exact joint-v6 cold image."""
import argparse,ast,hashlib,io,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import original2130_common as c

def main():
    c.guard()
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("evidence","cold-report","client","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--cold-report-sha256",required=True)
    ap.add_argument("--inputs-sha256",required=True)
    ap.add_argument("--timeout",type=float,default=600)
    a=ap.parse_args()
    pkg=c.direct(Path(__file__).absolute().parent);evidence=c.direct(a.evidence);out=c.direct(a.output);client=c.direct(a.client)
    c.need(0<a.timeout<=1800,"bounded timeout")
    c.need(not out.exists()and out.parent.is_dir(),"absent output")
    idx_raw,_=c.read(pkg/"ORIGINAL2130_INPUTS.json");c.need(c.sha(idx_raw)==a.inputs_sha256,"fixed input index");idx=c.parse(idx_raw)
    c.need(idx["schema"]=="heptatorch.joint-v6.original2130-public.inputs.r40.v1","fixed input schema")
    for name,pin in idx["files"].items():c.read(pkg/c.relative(name),pin)
    manifest=c.parse(c.read(evidence/"MANIFEST.json",idx["evidence_manifest"])[0])
    c.need(manifest["schema"]=="heptatorch.complex-rankn-alias64-final.evidence-members.r40.v1","published complete evidence manifest")
    for name,pin in idx["evidence_members"].items():
        c.need(manifest["members"][name]==pin,"published member pin")
        c.read(evidence/c.relative(name),pin)
    def member(name):
        return c.read(evidence/c.relative(name),idx["evidence_members"][name])[0]
    base="v5/original2130-binding-v1/"
    old_prepare=member(base+"before.prepare.py").decode()
    old_driver=member(base+"before.native-driver.py").decode()
    assembler=member(base+"assembler.py").decode()
    old_p=c.parse(member(base+"prepare-before.json"))
    old_d=c.parse(member(base+"driver-before.json"))
    c.need(old_p["source"]==old_prepare and old_d["driver"]==old_driver and old_d["source"]==assembler,"complete original source and executed input")
    def edit(text,name):
        changed=text
        for row in idx["census_edits"]:
            if row["file"]==name:
                c.need(changed.count(row["old"])==1,"unique original physical-census literal")
                changed=changed.replace(row["old"],row["new"])
        inverse=changed
        for row in reversed(idx["census_edits"]):
            if row["file"]==name:
                c.need(inverse.count(row["new"])==1,"unique inverse physical-census literal")
                inverse=inverse.replace(row["new"],row["old"])
        c.need(inverse==text,"whole original source inverse")
        c.need({"bytes":len(changed.encode()),"sha256":c.sha(changed.encode())}==idx["adapted_source"][name],"same actual qualified joint source")
        ast.parse(changed)
        return changed
    prepare=edit(old_prepare,"prepare.py");driver=edit(old_driver,"native-driver.py");ast.parse(assembler)
    cold_raw,cold_pin=c.read(c.direct(a.cold_report));c.need(cold_pin["sha256"]==a.cold_report_sha256,"actual cold report pin");cold=c.parse(cold_raw)
    c.need(cold["status"]=="PASS_ONE_COLD_BUILD" and cold["actual_elf_external_calls"]==32767 and cold["native_compiler_and_linker_processes"]==43 and cold["identical_whole_products"]==46,"actual complete joint cold qualification")
    c.need(cold["limits"]==idx["limits"]==old_p["limits"] and len(idx["limits"])==14,"all original compiler limits")
    native=c.direct(Path(cold["products"]["cold1"]["directory"]));products={}
    for key,name in (("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
        _,products[key]=c.read(native/name,idx["products"][key])
    build_raw,products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"]);build=c.parse(build_raw)
    c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==3950 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False,"fixed joint source census")
    for name,pin in idx["modules"].items():c.read(client/name,pin)
    helpers=json.loads(json.dumps(old_p["fixed_helpers"]))
    for row in helpers:
        path="v5/original2130-inputs-v1/repository/"+row["path"]
        pin=idx["evidence_members"][path]
        c.need(pin=={"bytes":row["bytes"],"sha256":row["sha256"]},"unchanged original helper bytes")
        row["source"]=str(evidence/c.relative(path))
    c.need(len(helpers)==3 and len(old_p["git_files"])==18,"complete original frozen inputs and helpers")
    c.unchanged();out.mkdir(mode=0o700);root=out/"inputs"
    ci=c.put(out/"CLIENT_INPUTS.json",c.encoded(idx["modules"]))
    new_p=json.loads(json.dumps(old_p));new_p.update(root=str(root),cold_report=cold_pin,cold_directory=str(native),products=products,client=str(client),client_index=ci,modules=idx["modules"],fixed_helpers=helpers,source=prepare)
    changed=("root","cold_report","cold_directory","products","client","client_index","modules","fixed_helpers","source")
    c.need(set(new_p)==set(old_p) and all(new_p[k]==old_p[k]for k in old_p if k not in changed),"all frozen semantic preparation inputs unchanged")
    inverse=json.loads(json.dumps(new_p))
    for key in changed:inverse[key]=old_p[key]
    c.need(inverse==old_p and new_p["git_files"]==old_p["git_files"],"complete preparation binding inverse")
    for name,raw in (("before.prepare.py",old_prepare),("after.prepare.py",prepare),("before.native-driver.py",old_driver),("after.native-driver.py",driver),("assembler.py",assembler)):
        c.put(out/name,raw.encode())
    c.put(out/"literal-edits.json",c.encoded(idx["census_edits"]))
    c.put(out/"prepare-before.json",c.encoded(old_p));c.put(out/"prepare-after.json",c.encoded(new_p))
    def stage(name,program,value):
        c.put(out/(name+"-request.json"),c.encoded(value));stream=io.StringIO();old_stdin=sys.stdin
        try:
            sys.stdin=io.StringIO(json.dumps(value,allow_nan=False));old_stdout=sys.stdout;sys.stdout=stream
            try:exec(compile(program,str(out/(name+".py")),"exec"),{"__name__":"__main__"})
            finally:sys.stdout=old_stdout
        finally:
            sys.stdin=old_stdin;c.put(out/(name+".stdout"),stream.getvalue().encode())
    stage("prepare",prepare,new_p)
    prep_raw,prep_pin=c.read(root/"preparation-report.json");prep=c.parse(prep_raw)
    c.need(prep["status"]=="PASS_COMPLETE_FROZEN_INPUTS_AND_NEW_BINDINGS" and prep["functions"]==3950 and prep["actual_elf_external_calls"]==32767,"actual unchanged preparation checks")
    new_d=json.loads(json.dumps(old_d));new_d.update(root=str(root),preparation=prep_pin,driver=driver)
    c.need(set(new_d)==set(old_d) and all(new_d[k]==old_d[k]for k in old_d if k not in("root","preparation","driver")),"unchanged assembler and all frozen source rows")
    inverse=json.loads(json.dumps(new_d))
    for key in("root","preparation","driver"):inverse[key]=old_d[key]
    c.need(inverse==old_d,"whole driver input inverse")
    c.put(out/"driver-before.json",c.encoded(old_d));c.put(out/"driver-after.json",c.encoded(new_d));stage("assemble",assembler,new_d)
    raw,dp=c.read(root/"driver-v1/run.py",idx["adapted_source"]["native-driver.py"]);c.need(raw==driver.encode(),"executed driver source")
    _,ip=c.read(root/"driver-v1/RUN_INPUTS.json")
    c.unchanged()
    phase=c.phase(out,"original2130-and14",[sys.executable,"-I","-S","-B",root/"driver-v1/run.py","--output",out/"native","--inputs-sha256",ip["sha256"],"--timeout",str(a.timeout)],1800)
    native_raw,native_pin=c.read(out/"native/report.json");nr=c.parse(native_raw)
    c.need(nr["status"]=="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING" and nr["original_numerical_cases"]==2130 and nr["declared_protocol_cases"]==14 and nr["native_sessions"]==2134 and nr["numerical_fields"]==358756,"all unchanged original numerical and protocol checks")
    c.need(nr["all_input_product_bytes_and_nine_fields_unchanged"] and nr["all_accepted_result_bytes_nine_fields_membership_unchanged"],"complete actual bytes and physical records unchanged")
    for key,pin in nr["products"].items():c.need({k:pin[k]for k in("bytes","sha256")}=={k:products[key][k]for k in("bytes","sha256")},"same explicit joint image")
    c.unchanged()
    report={"schema":"heptatorch.joint-v6.original2130-public.report.r40.v1","status":"PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V6","original_numerical_cases":2130,"declared_protocol_cases":14,"native_sessions":2134,"numerical_fields":358756,"native_frames":nr["native_frames"],"native_commands":nr["native_commands"],"products":products,"modules":idx["modules"],"preparation":prep_pin,"native_report":native_pin,"phases":[phase],"original_frozen_semantic_inputs_and_comparisons_unchanged":True,"complete_census_source_forward_reverse_verified":True,"helper_source_paths_only_rebound_to_published_evidence":True,"all_inputs_and_outputs_bytes_and_nine_fields_unchanged":True,"actual_native_execution":True,"torch_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"original_numerical_cases":2130,"declared_protocol_cases":14}).decode(),end="",flush=True)
if __name__=="__main__":main()
