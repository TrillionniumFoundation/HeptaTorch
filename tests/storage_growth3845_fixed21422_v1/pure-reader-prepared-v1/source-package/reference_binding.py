"""Bind the complete new actual fixed reference, preserving captured and current identities."""
import ast,base64,csv,email.parser,hashlib,io,json,os,re,stat
from pathlib import Path,PurePosixPath
import pure_support as P
JOB="1a28fefba56-774e-99f3"
CONTRACT=dict(bytes=7754,sha256="59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c")
OBS=dict(bytes=124717557,sha256="6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087")
CASE="478214f1c42265269c755f244bfdd05690ce846808f9a666951a38f376ae3244"
SOURCE_ROOT="/tmp/HeptaTorch-cumprod21422-original-fixed-reference-H-v3"
def phase(originals,name,timeout,L):
    root=originals/(name+"-control")
    request=json.loads(L.read(root/"request-intent.json"))
    terminal_raw=L.read(root/"terminal.json");terminal=json.loads(terminal_raw)
    P.need(L.read(root/"runner.json")==terminal_raw,"whole original phase terminal duplicate")
    P.need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]
      and terminal["stderr_bytes"]==0 and terminal["timeout_seconds"]==timeout
      and not any(terminal.get(k)for k in("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup")),
      "actual reference phase under original budget")
    for channel in("stdout","stderr"):
        raw=L.read(root/("runner."+channel))
        P.need(P.pin(raw)==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"whole phase original stream")
    P.need(request["argv"]==terminal["argv"]and request["timeout_seconds"]==timeout,"exact original request and execution")
    return request,terminal
def bind(a,L,recipes,fixed):
    transfer_raw=L.read(Path(a.reference_transfer),dict(bytes=107972,sha256=a.reference_transfer_sha256))
    P.need(a.reference_transfer_sha256=="f60d25a895209c79f541708965863ed32a0f8f8329fbfab51dbe03d0789d5879","frozen actual complete desktop transfer")
    transfer=json.loads(transfer_raw)
    P.need(transfer["schema"]=="heptatorch.fixed21422.reference-transport-binding.v1"
      and transfer["status"]=="PASS_COMPLETE80_ORIGINAL_BYTES_MODES_AND_EXPLICIT_NEW_PHYSICAL_IDENTITIES"
      and transfer["source_host"]=="ai395"and transfer["target_host"]=="desktop"
      and transfer["original_source_root"]==SOURCE_ROOT and transfer["files"]==80 and transfer["reference_files"]==66
      and transfer["bytes_total"]==169573639 and transfer["single_XZ_CRC64_complete_EOF"]is True
      and transfer["all_tar_members_full_bytes_and_modes_checked"]is True
      and transfer["physical_identity_transfer_granted"]is False and transfer["historical_authority_restored"]is False,
      "explicit full fresh transport identity and scope")
    P.need(transfer["source_identity_order"]==["dev","ino","mode","nlink","size","mtime_ns","ctime_ns"]
      and transfer["current_identity_order"]==["dev","ino","size","mode","nlink","mtime_ns","ctime_ns"],"two distinct exact identity layouts")
    original_manifest=L.read(transfer["source_manifest"]["path"],{k:transfer["source_manifest"][k]for k in("bytes","sha256","mode","physical")})
    P.need(P.pin(original_manifest)==dict(bytes=31377,sha256="cf1237b40b7168c325ec261cce43cb0c936b48553163ce533c03e6ad92889472"),"whole source manifest unchanged")
    manifest=json.loads(original_manifest)
    P.need(transfer["original_members"]==manifest["files"],"entire old ai395 identity ledger retained")
    L.inspect(transfer["archive"]["path"],{k:transfer["archive"][k]for k in("bytes","sha256","mode","physical")})
    P.need({k:transfer["archive"][k]for k in("bytes","sha256")}==dict(bytes=10050432,sha256="5e00eb530a9101d5cba1ce310b4c851e57cd949a5b1cf9d84440f52c5c7b5da6"),"complete transported archive identity")
    originals=Path(transfer["originals_root"]);ref=Path(a.reference_root)
    P.need(ref==Path(transfer["reference_root"])==originals/"reference","exact restored reference path")
    expected={r["path"]:r for r in manifest["files"]}
    P.need(len(expected)==80 and set(transfer["restored"])==set(expected)
      and {p.relative_to(originals).as_posix()for p in originals.rglob("*")if p.is_file()}==set(expected),"all80 restored original members")
    for name,row in transfer["restored"].items():
        old=expected[name];current=row["current"]
        P.need(row["original_source_path"]==SOURCE_ROOT+"/"+name and row["original_source_identity"]==old["source_physical"]
          and row["current_path"]==str(originals/name) and {k:current[k]for k in("bytes","sha256","mode")}=={k:old[k]for k in("bytes","sha256","mode")},
          "explicit unchanged whole bytes/mode and separate actual identity join")
        L.inspect(row["current_path"],current)
    P.need(sum(n.startswith("reference/")for n in expected)==66,"complete66 original reference members")
    raw_report=L.read(ref/"report.json",dict(bytes=3879,sha256="af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d"))
    rr=json.loads(raw_report)
    P.need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["cases"]==21422 and rr["cases_sha256"]==CASE
      and rr["source_contract_sha256"]==CONTRACT["sha256"]and rr["observations"]==OBS,
      "complete fixed reference report and observation identity")
    P.need(rr["counts"]["success"]==14758 and rr["counts"]["rejected"]==6664 and rr["counts"]["observed"]==21422
      and rr["custody"]["installed_before_members"]==rr["custody"]["installed_after_members"]==12567
      and len(rr["custody"]["original_eleven_checks"])==11 and all(v is True for v in rr["custody"]["original_eleven_checks"].values()),
      "full original denominator and11/12567 recorded custody")
    outer=json.loads(L.read(originals/"report.json"))
    plan=json.loads(L.read(originals/"input-contract.json"))
    copies=json.loads(L.read(originals/"source-copy.json"))
    P.need(outer["status"]=="PASS_COMPLETE21422_FRESH_FIXED_REFERENCE_AND_EXACT_HISTORICAL_OBSERVATION_BODY"
      and outer["reference_report"]==P.pin(raw_report)and outer["observations"]==OBS
      and outer["cases"]==21422 and outer["geometries"]==1666 and outer["success"]==14758 and outer["rejected"]==6664
      and outer["all_inputs_unchanged"]is True and outer["original_observer_unchanged"]is True
      and outer["historical_reference_authority_recreated"]is False
      and outer["original_reference_timeout_seconds"]==1800 and outer["original_reference_memory_max_bytes"]==4294967296
      and outer["original_reference_cpu_quota_percent"]==100,"new actual complete original reference controller")
    P.need(plan["original_contract"]==CONTRACT and plan["original_observations"]==OBS
      and plan["original_case_digest"]==CASE and plan["python_identity_is_new_explicit_binding"]is True
      and plan["original_reference_timeout_seconds"]==1800 and plan["original_reference_memory_max_bytes"]==4294967296
      and plan["original_reference_cpu_quota_percent"]==100 and plan["preparation_timeout_seconds"]==900,
      "whole fresh source and unchanged resource contract")
    P.need(copies["status"]=="PASS_COMPLETE47_ORIGINAL_SOURCE_AND_REFERENCE_RESOURCE_COPIES"
      and copies["original_observer_bytes_unchanged"]is True and copies["original_case_generator_bytes_unchanged"]is True
      and copies["original_custody_bytes_unchanged"]is True and copies["historical_reference_restored"]is False
      and len(copies["files"])==len(plan["files"])==47,"entire original40 source and7 external resource copies")
    copy_rows={}
    for expected_row,actual_row in zip(plan["files"],copies["files"]):
        P.need(all(actual_row[k]==v for k,v in expected_row.items())and actual_row["path"]not in copy_rows,"every exact original copied source/resource row")
        for field in("source_physical","candidate_physical"):
            q=actual_row[field]
            P.need(len(q)==7 and all(type(x)is int for x in q)and q[2]&0o170000==0o100000
              and q[3]==1 and q[4]==actual_row["bytes"]and stat.S_IMODE(q[2])==actual_row["mode"],"original complete copy identity and mode")
        copy_rows[actual_row["path"]]=actual_row
    prep_request,prep_terminal=phase(originals,"original-installed-preparation",900,L)
    ref_request,ref_terminal=phase(originals,"original21422-reference",1800,L)
    P.need(outer["phases"]==[dict(name="original-installed-preparation",terminal=prep_terminal),
      dict(name="original21422-reference",terminal=ref_terminal)],"both complete original executed phases")
    original_scope=dict(json=json,need=P.need)
    whole_authority=P.whole_definitions(L.read(P.HERE/"basis3845/basis1437/admit.py").decode(),
      ["unwrap","authority"],original_scope,str(P.HERE/"basis3845/basis1437/admit.py"))
    authority_raw=L.read(P.HERE/"reference-authority.json")
    authority=json.loads(authority_raw)
    launch_raw=L.read(P.HERE/"original-reference-launch.json",dict(bytes=9906,sha256="1122e0c4aa8ae48f1d550efb48293415e6f7fe7915d54a7e56721285befee827"))
    launch=json.loads(launch_raw);job=launch["job"]
    request_raw=L.read(P.HERE/"original-reference-request.json",dict(bytes=28120,sha256="7486cd9e94c285a621d0a1beac866777794491b1184be686b2d6afc51d1549d6"))
    request=json.loads(request_raw)
    P.need(job["id"]==JOB and job["host"]==request["host"]=="ai395"
      and job["launch_state"]=="launched"and job["launch_error"]is None and launch["launch"]["ok"]is True
      and job["request_digest"]=="186480ff6e0b882b6f6f70ba1480a85821b9066994ef0039077c5c556a44dcce"
      and job["request_fingerprint"]==1757671589132601387
      and job["executable"]==request["executable"]and job["args"]==request["args"]
      and job["idempotency_key"]==request["idempotency_key"]
      and request["stdin"].encode()==L.read(originals/"input-contract.json")
      and request["env"]==plan["original_environment"]
      and request["timeout_seconds"]==2880 and request["cpu_quota_percent"]==100
      and request["memory_max_bytes"]==4294967296,"complete original99f3 launch, full request and unchanged original outer budget")
    P.need(job["env_keys"]==sorted(request["env"])and job["cwd"]is None,"exact original launch environment keys and cwd")
    emitted=original_scope["authority"](authority["terminal_raw"],authority["output_raw"],JOB,5456)
    P.need(emitted=={k:outer[k]for k in("status","cases","success","rejected","reference_report","observations")},
      "whole fresh durable job and emitted controller result")
    stdout=L.read(originals/"original21422-reference-control/runner.stdout")
    P.need(len(stdout)==4529 and json.loads(stdout.decode().splitlines()[-1])==rr,"complete original observer printed report")
    physical_sources=json.loads(L.read(ref/"source-input-manifest.json"))
    P.need(len(physical_sources)==40,"complete original captured source census")
    captured={}
    for original_path,row in physical_sources.items():
        P.need(set(row)=={"bytes","sha256","mode","snapshot"}and row["snapshot"]=="source-inputs/"+row["sha256"]+".bin",
          "full original source snapshot schema")
        body=L.read(ref/row["snapshot"],dict(bytes=row["bytes"],sha256=row["sha256"],mode=0o400))
        if original_path.startswith(SOURCE_ROOT+"/candidate/"):
            rel=original_path[len(SOURCE_ROOT+"/candidate/"):]
            P.need(rel in copy_rows,"exact original candidate source path")
            counterpart=copy_rows[rel]
        else:
            matches=[x for x in copies["files"]if x["source_path"]==original_path]
            P.need(len(matches)==1,"explicit unique old external source label")
            counterpart=matches[0]
        P.need({k:counterpart[k]for k in("bytes","sha256","mode")}=={k:row[k]for k in("bytes","sha256","mode")},
          "all captured source bytes and original source modes join the actual producer ledger")
        captured[original_path]=body
    base=SOURCE_ROOT+"/candidate/tools/current_runtime/rankn_i64_cumprod_reference_v1/"
    rc_raw=captured[base+"reference-contract.json"];P.need(P.pin(rc_raw)==CONTRACT,"complete original31 reference source contract")
    rc=json.loads(rc_raw)
    for name,want in rc["local_inputs"].items():P.need(P.pin(captured[base+name])["sha256"]==want,"all complete frozen reference source "+name)
    P.need(len(rc["local_inputs"])==30 and captured[base+"cases.py"]==L.read(P.HERE/"basis3845/basis1437/cases.py"),
      "entire same premeasurement recipes and31 source population")
    derivation=json.loads(captured[base+"observer-derivation.json"])
    original=captured[rc["template"]["path"]];current=captured[base+"reference.py"];back=current;forward=original
    for e in reversed(derivation["edits"]):
        P.need(back.count(e["after"].encode())==e["count"]==1,"whole original observer inverse occurrence")
        back=back.replace(e["after"].encode(),e["before"].encode(),1)
    for e in derivation["edits"]:
        P.need(forward.count(e["before"].encode())==e["count"],"whole original observer forward occurrence")
        forward=forward.replace(e["before"].encode(),e["after"].encode(),1)
    P.need(back==original and forward==current and P.pin(current)==plan["original_observer"]
      and P.pin(original)=={k:rc["template"][k]for k in("bytes","sha256")},"complete unchanged original reference wrapper both directions")
    P.need(len(fixed)==21422 and recipes.digest(fixed)==CASE and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
      "complete fixed input census and order")
    capraw=L.read(ref/"reference-capsule/reference-inputs.json");cap=json.loads(capraw)
    P.need(cap["schema"]=="heptatorch.rng-consumer.reference-inputs.v2"and cap["local_observed_oracle"]is False
      and cap["full_installation_provenance_verified"]is True and cap["production_oracle_qualified"]is True
      and cap["original_eleven_checks_recomputed"]is True and cap["reference_device"]=="cpu"
      and cap["metadata_error"]is None and cap["missing_inputs"]==[],"whole actual strict capsule")
    actual=cap["actual_process"]
    P.need(actual["schema"]=="heptatorch.pinned-reference.actual-process.v1"
      and actual["pid"]==ref_terminal["pid"]and actual["argv"]==ref_terminal["argv"][5:]
      and actual["cwd"]==ref_request["cwd"]==SOURCE_ROOT+"/candidate"
      and actual["script"]==dict(path=base+"reference.py",bytes=7450,mode=0o644,sha256=plan["original_observer"]["sha256"]),
      "exact original supervised execve successor process and script")
    P.need(actual["flags"]==dict(dont_write_bytecode=1,ignore_environment=1,isolated=1,no_site=0,no_user_site=1,optimize=0)
      and actual["platform"]==dict(machine="x86_64",sys_platform="linux")
      and actual["python_runtime"]["version"]==[3,12]and actual["python_runtime"]["implementation"]=="cpython",
      "fixed actual Python/platform/optimization")
    P.need(ref_request["reference_environment"]==plan["original_environment"]==prep_request["reference_environment"]
      and all(actual["environment"].get(k)==v for k,v in plan["original_environment"].items()),
      "same original five explicit reference environment settings")
    P.need(P.pin(L.read(originals/"reference-environment.py"))=={k:plan["reference_environment_bridge"][k]for k in("bytes","sha256")},
      "complete executed environment bridge, never reapplied by reader")
    custody=captured[SOURCE_ROOT+"/candidate/tests/pinned_reference_custody.py"]
    P.need(P.pin(custody)==dict(bytes=52536,sha256="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"),"entire original custody implementation")
    context=dict(ast=ast,base64=base64,csv=csv,email=email,hashlib=hashlib,io=io,json=json,os=os,re=re,stat=stat,
      Path=Path,PurePosixPath=PurePosixPath,require=P.need,sha=lambda raw:hashlib.sha256(raw).hexdigest())
    constants={"SUPPORT","LOCK","INVENTORY","REQUIREMENTS","PIN","CHECK_NAMES","BASE_INPUTS","OPTIONAL_INPUTS",
      "WHEEL_MEMBERS","WHEEL_SHA256","WHEEL_BYTES","INSTALLED_PATH"}
    for node in ast.parse(custody).body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name)and target.id in constants:context[target.id]=ast.literal_eval(node.value)
    P.need(constants<=set(context),"all original immutable custody constants")
    functions=P.whole_definitions(custody.decode(),["checks_from_original","_installed_record","_observed_base",
      "_version_values","immutable_members","installed_mode","_verify_mapped_torch_entities"],context,"complete_original_custody.py")
    inputs=cap["inputs"]
    P.need(set(inputs)==context["BASE_INPUTS"]|context["OPTIONAL_INPUTS"]and len(inputs)==15,"all15 original complete raw capsule inputs")
    raw_inputs={}
    for name,row in inputs.items():
        P.need(set(row)=={"path","bytes","sha256","mode"}and row["path"].startswith("/")
          and str(PurePosixPath(row["path"]))==row["path"]and type(row["mode"])is int,"exact original input entity role")
        raw_inputs[name]=L.read(ref/"reference-capsule/reference-inputs"/name,{k:row[k]for k in("bytes","sha256")})
    P.need(inputs["python.bin"]==actual["python"]and {k:actual["python"][k]for k in("bytes","sha256")}==plan["torch_python_identity"]==outer["new_reference_python"]
      and actual["python"]["path"]==plan["torch_python"]and actual["python"]["mode"]&0o111
      and raw_inputs["python.bin"].startswith(b"\x7fELF"),"whole explicitly new original reference interpreter bytes")
    for name,key,path in(("support.py","SUPPORT","tests/pytorch_oracle.py"),
      ("oracle-lock.json","LOCK","compatibility/pytorch-oracle-lock.json"),
      ("inventory-lock.json","INVENTORY","compatibility/upstream-lock.json"),
      ("reference-requirements.txt","REQUIREMENTS","compatibility/pytorch-reference-requirements.txt")):
        P.need(P.pin(raw_inputs[name])["sha256"]==context[key]and inputs[name]["path"]==SOURCE_ROOT+"/candidate/"+path
          and {k:copy_rows[path][k]for k in("bytes","sha256")}==P.pin(raw_inputs[name]),"complete original source/lock input "+name)
    lock=json.loads(raw_inputs["oracle-lock.json"]);inventory=json.loads(raw_inputs["inventory-lock.json"])
    P.need(lock["format"]=="heptatorch.pytorch-oracle-lock.v1"and lock["inventory_commit"]==inventory["commit"]==context["PIN"]
      and lock["inventory_tag"]=="v2.15.0"
      and lock["release_source_equivalence"]["wheel_build_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
      and lock["release_source_equivalence"]["wheel_build_is_direct_parent_of_inventory_commit"]is True,
      "exact recorded release/build distinction")
    distribution=cap["distribution"];metadata=email.parser.BytesParser().parsebytes(raw_inputs["torch-METADATA"])
    P.need(distribution["name"]==metadata["Name"].lower()=="torch"and distribution["version"]==metadata["Version"]=="2.15.0+cpu",
      "whole original installed distribution metadata")
    values=context["_version_values"](raw_inputs["torch-version.py"])
    observed=context["_observed_base"](actual,values)
    direct=json.loads(raw_inputs["torch-direct_url.json"]);pip=json.loads(raw_inputs["pip-install.json"])
    observed.update(distribution_version=distribution["version"],direct_url=direct,install_report=context["_installed_record"](pip))
    P.need(observed==cap["observed"]and values==cap["torch_values"],"all observed fields reconstructed from exact raw source/version/pip")
    checks=context["checks_from_original"](raw_inputs["support.py"],observed,lock["oracle"])
    P.need(all(checks.values())and checks==cap["checks"]==rr["custody"]["original_eleven_checks"]==outer["original_eleven_checks"],
      "all original11 predicates actually re-evaluated from unchanged source")
    provenance=json.loads(L.read(ref/"oracle-provenance.json"))
    P.need(cap["original_provenance"]==provenance and provenance["status"]=="PASS"and provenance["metadata_error"]is None
      and provenance["expected"]==lock["oracle"]and provenance["observed"]==observed and provenance["checks"]==checks
      and provenance["release_source_equivalence"]==lock["release_source_equivalence"]
      and provenance["lock_sha256"]==context["LOCK"]and provenance["lock_path"]==SOURCE_ROOT+"/candidate/compatibility/pytorch-oracle-lock.json",
      "complete original provenance equality and all recorded conditions")
    anchor_raw=L.read(Path(a.official_anchor),dict(bytes=2227036,sha256="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"))
    anchor=json.loads(anchor_raw)
    P.need(anchor["schema"]=="heptatorch.pinned-pytorch-wheel-members.v1"
      and anchor["wheel"]["sha256"]==context["WHEEL_SHA256"]and anchor["wheel"]["bytes"]==context["WHEEL_BYTES"]
      and anchor["member_count"]==len(anchor["members"])==13337 and anchor["file_count"]==12568
      and anchor["directory_count"]==769 and len(anchor["shared_libraries"])==12,
      "complete independently fixed official wheel member anchor")
    P.need({k:copy_rows["compatibility/pytorch-official-wheel-members.json"][k]for k in("bytes","sha256")}==P.pin(anchor_raw)
      and {k:copy_rows["build/pytorch-reference-wheel.whl"][k]for k in("bytes","sha256")}
       ==dict(bytes=209530490,sha256=context["WHEEL_SHA256"]),"same exact official wheel and anchor in original complete producer")
    before=json.loads(L.read(ref/"reference-capsule/installed-before.json"))
    after=json.loads(L.read(ref/"reference-capsule/installed-after.json"))
    members=context["immutable_members"](anchor)
    P.need(set(before)==set(after)=={"schema","official_wheel_sha256","official_member_anchor_sha256","snapshot_role",
      "distribution_root","dist_info","actual_process","members","maps"}
      and before["schema"]=="heptatorch.pinned-reference.installed-wheel-entities.v1"
      and before["official_wheel_sha256"]==context["WHEEL_SHA256"]
      and before["official_member_anchor_sha256"]==context["WHEEL_MEMBERS"]
      and before["snapshot_role"]==context["INSTALLED_PATH"]and before["actual_process"]==actual
      and {k:v for k,v in before.items()if k!="maps"}=={k:v for k,v in after.items()if k!="maps"}
      and set(before["members"])==set(members)and len(members)==12567,
      "complete unchanged before/after official member population and actual process")
    P.need(before["distribution_root"]==distribution["root"]
      and before["dist_info"]==distribution["dist_info"]==before["distribution_root"]+"/"+anchor["dist_info"],
      "original installed and raw capsule same physical distribution")
    record_rows=list(csv.reader(io.StringIO(raw_inputs["torch-RECORD"].decode())))
    P.need(all(len(x)==3 for x in record_rows)and len({x[0]for x in record_rows})==len(record_rows),"complete unique original installed RECORD")
    record={x[0]:x[1:]for x in record_rows};total=0
    for name,expected in members.items():
        row=before["members"][name]
        P.need(set(row)=={"path","bytes","sha256","mode","device","inode"}and row["path"]==before["distribution_root"]+"/"+name
          and {k:row[k]for k in("bytes","sha256","mode")}
           ==dict(bytes=expected["bytes"],sha256=expected["sha256"],mode=context["installed_mode"](expected))
          and type(row["inode"])is int and row["inode"]>0 and type(row["device"])is int and row["device"]>=0,
          "every actual installed captured member equals independent official bytes and mode")
        encoded=base64.urlsafe_b64encode(bytes.fromhex(expected["sha256"])).decode().rstrip("=")
        P.need(record.get(name)==["sha256="+encoded,str(expected["bytes"])],"entire immutable official member RECORD")
        total+=row["bytes"]
    mapped={}
    for name,installed in(("before",before),("after",after)):
        row=installed["maps"]
        P.need(set(row)=={"path","bytes","sha256"}and row["path"]=="installed-"+name+".maps","exact original mapping role")
        raw=L.read(ref/"reference-capsule"/row["path"],{k:row[k]for k in("bytes","sha256")})
        mapped[name]=context["_verify_mapped_torch_entities"](raw,installed,anchor)
    for name,member in anchor["captured_core_members"].items():
        if name=="original-wheel-RECORD":continue
        expected=anchor["members"][member]
        P.need(P.pin(raw_inputs[name])=={k:expected[k]for k in("bytes","sha256")}
          and inputs[name]["mode"]==context["installed_mode"](expected),"all imported core bytes independently official")
    for name in("torch-init.py","torch-version.py","torch-extension.bin","torch-METADATA","torch-WHEEL","torch-INSTALLER","torch-direct_url.json"):
        row=inputs[name];relative=str(PurePosixPath(row["path"]).relative_to(distribution["root"]))
        encoded=base64.urlsafe_b64encode(bytes.fromhex(P.pin(raw_inputs[name])["sha256"])).decode().rstrip("=")
        P.need(record.get(relative)==["sha256="+encoded,str(len(raw_inputs[name]))],"actual imported core full installed RECORD")
    P.need(inputs["torch-init.py"]["path"]==distribution["root"]+"/torch/__init__.py"
      and inputs["torch-version.py"]["path"]==distribution["root"]+"/torch/version.py"
      and raw_inputs["torch-extension.bin"][:4]==b"\x7fELF"
      and inputs["torch-RECORD"]["path"]==distribution["dist_info"]+"/RECORD","actual imported module paths")
    for name in("torch-METADATA","torch-WHEEL","torch-INSTALLER","torch-direct_url.json"):
        P.need(inputs[name]["path"]==distribution["dist_info"]+"/"+name.removeprefix("torch-"),"exact original metadata path")
    for name,relative in(("pip-install.json","build/pytorch-install.json"),("numpy-pip-install.json","build/pytorch-reference-support-install.json")):
        P.need(inputs[name]["path"]==SOURCE_ROOT+"/candidate/"+relative
          and {k:copy_rows[relative][k]for k in("bytes","sha256")}==P.pin(raw_inputs[name]),"same complete original pip bytes")
    support=[x for x in json.loads(raw_inputs["numpy-pip-install.json"])["install"]if x.get("metadata",{}).get("name","").lower()=="numpy"]
    requirements=[s.strip()for s in raw_inputs["reference-requirements.txt"].decode().splitlines()if s.strip()and not s.lstrip().startswith("#")]
    P.need(len(support)==len(requirements)==1,"one full fixed support requirement")
    url,digest=requirements[0].split("#sha256=")
    P.need(support[0]["download_info"]["url"]==url and support[0]["download_info"]["archive_info"]["hashes"]["sha256"]==digest
      and support[0]["metadata"]["version"]=="2.3.5"and support[0]["requested"]is True,"complete fixed support dependency")
    for channel in("stdout","stderr"):
        raw=L.read(ref/("reference-capsule/torch-import."+channel))
        P.need(raw==b""and P.pin(raw)==cap["import_streams"][channel],"silent complete original Torch import")
    L.inspect(ref/"observations.jsonl",OBS)
    return dict(status="PASS_COMPLETE_NEW_FIXED_REFERENCE_CAPTURE_AND_CURRENT80_PHYSICAL_REBINDING",
      authority_job=JOB,authority=P.pin(authority_raw),original_launch=P.pin(launch_raw),original_request=P.pin(request_raw),whole_authority_functions=whole_authority,
      counts=rr["counts"],matrix=rr["matrix"],report=P.pin(raw_report),observations=OBS,reference_contract=CONTRACT,
      new_reference_python=plan["torch_python_identity"],historical_reference_authority_transferred=False,
      complete_source_snapshots=40,complete_reference_source_files=31,all47_original_copy_rows_bound=True,
      full_observer_inverse=True,original_eleven_checks=checks,whole_custody_helper_functions=functions,
      official_wheel_member_anchor=P.pin(anchor_raw),recorded_official_wheel=dict(bytes=context["WHEEL_BYTES"],sha256=context["WHEEL_SHA256"]),
      installed_original_before_after_members=12567,installed_original_bytes=total,full_original_mapped_entities=mapped,
      complete_raw_capsule_inputs=15,reference_original_files=66,all_transported_originals=80,
      transport=P.pin(transfer_raw),source_identity_preserved_as_original_record=True,desktop_physical_identities_independently_verified=True,
      installed_payloads_reexecuted_or_rehashed_on_desktop=False,complete_original_captured_member_records_and_official_anchor_verified=True,
      original_reference_timeout_seconds=1800,original_reference_memory_max_bytes=4294967296,
      original_reference_cpu_quota_percent=100,Torch_executed_by_reader=False,native_executed_by_reader=False)
