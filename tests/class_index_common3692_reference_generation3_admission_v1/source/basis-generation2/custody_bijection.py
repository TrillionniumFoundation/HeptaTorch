"""Prove a complete content-and-mode bijection between two actual fixed environments."""
import copy,hashlib,json,stat
from pathlib import PurePosixPath
COUNTS=(17467,1143467578,12567)
META={"original-private-members.json","official-wheel-members.json","complete-private-manifest.json","original-member-extraction-proofs.json","official-artifact-proofs.json","original-split-manifest.json"}
STABLE_META=("original-private-members.json","official-wheel-members.json","original-split-manifest.json")
CHECKS={"direct_url_archive_sha256_matches","direct_url_matches","distribution_version_matches","git_matches_oracle_build_pin","pip_report_archive_sha256_matches","pip_report_requested","pip_report_url_matches","pip_report_version_matches","platform_matches","python_matches","version_backend_matches"}
def need(value,message):
    if not value:raise ValueError(message)
def simple(row):return {k:row[k] for k in ("bytes","sha256")}
def safe(name):
    p=PurePosixPath(name)
    need(type(name) is str and name and not p.is_absolute() and ".." not in p.parts and str(p)==name and "\\" not in name,"complete canonical relative member")
    return p
def record(row,prefix,name):
    need(set(row)=={"path","bytes","sha256","mode","identity","nlink"},"entire actual physical identity record")
    need(row["path"]==str(PurePosixPath(prefix)/safe(name)) and row["nlink"]==1,"own actual prefix and original single link")
    ident=row["identity"]
    need(type(ident) is list and len(ident)==6 and all(type(x) is int for x in ident) and ident[2]==row["bytes"] and stat.S_ISREG(ident[3]) and stat.S_IMODE(ident[3])==row["mode"],"actual complete file identity and mode")
    need(type(row["bytes"]) is int and row["bytes"]>=0 and type(row["sha256"]) is str and len(row["sha256"])==64 and all(c in "0123456789abcdef" for c in row["sha256"]),"whole ordinary member pin")
def environment(config,proof):
    need(config["schema"]=="heptatorch.fixed215.complete-CI-physical-environment.v2","entire original environment schema")
    root=PurePosixPath(config["root"])
    need(root.is_absolute() and ".." not in root.parts and config["private_prefix"]==str(root/"private") and config["reference_repository"]==str(root/"reference-repository"),"own real environment paths")
    need((config["private_files"],config["private_bytes"],config["official_installed_members"])==COUNTS and set(config["manifests"])==META,"all original complete populations and metadata")
    need(proof["schema"]=="heptatorch.fixed215.complete-CI-custody.v2" and proof["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX" and proof["config_path"]==str(root/"environment.json") and proof["private_prefix"]==config["private_prefix"] and proof["reference_repository"]==config["reference_repository"] and (proof["files"],proof["logical_bytes"],proof["official_members"])==COUNTS,"entire independently produced custody scope")
    need(proof["original_metadata"]==config["manifests"] and proof["original_restoration_report"]==config["restoration_report"] and proof["original_file_modes_and_all_single_links_checked"] is True and proof["all_complete_inputs_unchanged"] is True and proof["new_physical_environment"] is True and proof["historical_physical_prefix_impersonated"] is False and proof["native_executed"] is False and proof["Torch_executed"] is False and proof["processes_started"]==0,"complete real custody predicates without old physical identity substitution")
def provenance(value,config,proof,pins):
    need(value["schema"]=="heptatorch.fixed215.original-eleven-provenance.actual.v2" and value["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and value["Torch_executed"] is True and value["HeptaTorch_native_executed"] is False and value["mathematical_cases"]==0 and value["previous_actual_reference_observations_transferred"] is False and value["all_complete_source_inputs_unchanged"] is True and value["audit"]=={"process_attempts":0},"actual whole original eleven-predicate observation")
    need(value["environment_path"]==proof["config_path"] and value["environment"]["sha256"]==proof["config_sha256"] and value["actual_sys_prefix"]==config["private_prefix"] and value["new_physical_environment"] is True and value["old_desktop_or_cloud_physical_environment_claimed"] is False,"original probe records its actual physical environment")
    need(value["requested_cpu_capability"]=="avx2" and value["actual_cpu_capability"]=="AVX2" and value["torch_threads"]==1,"same actual fixed CPU execution contract")
    process=value["actual_process"]
    need(process["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0) and process["cwd"]==config["reference_repository"] and process["python"]==proof["whole_private_installation"][pins["python"]["path"]] and process["argv"][0]==process["python"]["path"],"actual private interpreter and genuine command/flags")
    need(value["actual_torch_module"]==proof["whole_private_installation"]["lib/python3.12/site-packages/torch/__init__.py"],"actual Torch module in the independently verified prefix")
    oracle=value["oracle_provenance"]
    need(oracle["status"]=="PASS" and oracle["metadata_error"] is None and set(oracle["checks"])==CHECKS and all(x is True for x in oracle["checks"].values()) and oracle["lock_path"]==str(PurePosixPath(config["reference_repository"])/"compatibility/pytorch-oracle-lock.json") and oracle["lock_sha256"]==pins["reference_sources"]["compatibility/pytorch-oracle-lock.json"]["sha256"],"all eleven exact unchanged provenance predicates and exact lock")
    return {k:v for k,v in oracle.items() if k!="lock_path"}

def prove(old,current,old_config,new_config,original_members,pins,old_probe,new_probe):
    environment(old_config,old);environment(new_config,current)
    need(old_config["root"]!=new_config["root"] and old_config["private_prefix"]!=new_config["private_prefix"],"two explicitly distinct real physical installations")
    need(old_config["original_pins"]==new_config["original_pins"] and old_config["source_manifest_sha256"]==new_config["source_manifest_sha256"],"same complete immutable archive pins and exact original producer source")
    need(all(old_config["manifests"][n]==new_config["manifests"][n] for n in STABLE_META),"whole original member, wheel-member and split-manifest records unchanged")
    left=old["whole_private_installation"];right=current["whole_private_installation"]
    need(set(left)==set(right)==set(original_members) and len(left)==COUNTS[0],"every original member in both installations without additions or omissions")
    mapping=hashlib.sha256();total=0
    for name in sorted(left):
        a,b,origin=left[name],right[name],original_members[name]
        record(a,old_config["private_prefix"],name);record(b,new_config["private_prefix"],name)
        need(simple(a)==simple(b)==simple(origin) and a["mode"]==b["mode"]==((origin["external_attr"]>>16)&0o7777),"all original private member bytes and modes equal the same preserved archive")
        total+=a["bytes"]
        mapping.update((json.dumps(dict(name=name,original=origin,historical=a,current=b),sort_keys=True,separators=(",",":"))+"\n").encode())
    need(total==COUNTS[1],"complete original logical byte population")
    for entry in ("wheel","python"):
        key=pins[entry]["file"] if entry=="wheel" else pins[entry]["path"]
        need(simple(left[key])==simple(right[key])==simple(pins[entry]),"entire same official wheel and actual CPython executable")
    need(len(old["whole_official_member_comparisons"])==COUNTS[2] and old["whole_official_member_comparisons"]==current["whole_official_member_comparisons"],"every official wheel-member comparison and both mode domains are identical")
    need(provenance(old_probe,old_config,old,pins)==provenance(new_probe,new_config,current,pins),"whole eleven-predicate expected/observed/source-equivalence records identical apart from explicit physical lock path")
    return dict(status="PASS_EXPLICIT_COMPLETE_REFERENCE_ENVIRONMENT_BIJECTION",files=COUNTS[0],logical_bytes=total,official_members=COUNTS[2],whole_member_mapping_sha256=mapping.hexdigest(),old_current_custody_restored=False,old_physical_records_rewritten=False,new_physical_records_rewritten=False,historical_reference_observations_replaced=False,all_original_member_bytes_and_modes_equal=True,all_original_eleven_predicates_equal=True,old_prefix=old_config["private_prefix"],new_prefix=new_config["private_prefix"])

def negative_controls(old,current,old_config,new_config,original_members,pins,old_probe,new_probe):
    base=(old,current,old_config,new_config,original_members,pins,old_probe,new_probe);controls=[]
    def rejected(name,changes):
        args=list(base)
        for index,fn in changes:
            value=copy.deepcopy(base[index]);fn(value);args[index]=value
        try:prove(*args)
        except (ValueError,KeyError,TypeError,AssertionError):controls.append(dict(name=name,status="REJECTED"))
        else:raise ValueError("damaged complete environment admitted: "+name)
    first=next(iter(current["whole_private_installation"]))
    rejected("missing original member",[(1,lambda v:v["whole_private_installation"].pop(first))])
    rejected("extra member",[(1,lambda v:v["whole_private_installation"].update({"EXTRA":v["whole_private_installation"][first]}))])
    rejected("changed private bytes",[(1,lambda v:v["whole_private_installation"][first].update(sha256="0"*64))])
    rejected("changed private mode",[(1,lambda v:v["whole_private_installation"][first].update(mode=v["whole_private_installation"][first]["mode"]^0o100))])
    rejected("new hard link",[(1,lambda v:v["whole_private_installation"][first].update(nlink=2))])
    rejected("old path substituted",[(1,lambda v:v["whole_private_installation"][first].update(path=old["whole_private_installation"][first]["path"]))])
    rejected("official member omitted",[(1,lambda v:v["whole_official_member_comparisons"].pop(next(iter(v["whole_official_member_comparisons"]))))])
    rejected("changed immutable producer source",[(3,lambda v:v.update(source_manifest_sha256="0"*64))])
    rejected("changed original member archive",[(3,lambda v:v["manifests"]["original-private-members.json"].update(sha256="0"*64))])
    rejected("false original provenance predicate",[(7,lambda v:v["oracle_provenance"]["checks"].update(platform_matches=False))])
    rejected("different observed wheel version",[(7,lambda v:v["oracle_provenance"]["observed"].update(version="different"))])
    rejected("different CPU profile",[(7,lambda v:v.update(actual_cpu_capability="different"))])
    rejected("historical environment impersonated",[(1,lambda v:v.update(historical_physical_prefix_impersonated=True))])
    rejected("different original archive mode",[(4,lambda v:v[first].update(external_attr=v[first]["external_attr"]^(0o100<<16)))])
    need(len(controls)==14,"all complete physical/provenance negative controls")
    return controls
