"""Append a complete raw-memory domain to the unchanged resource7 checks."""
import ast
from collections import Counter
import gzip,hashlib,json,lzma,os,stat,struct,types
from pathlib import Path
BASE=139264
DESCRIPTOR=672
TAG=1<<63
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
CASES={"r4":["entry_guards_and_relative_tokens","saved_scalar_and_temporary_lifetime","result_allocation_oom_recovery"],
       "backward":["backward_private_preserve_allocation_oom_recovery"],
       "r3":["tail_release_reuse","preserve_capacity_oom_recovery","tail_then_saved_error_prefix"]}
def need(ok,rule,**facts):
    if not ok:raise AssertionError({"resource_domain_rule":rule,**facts})
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate-json-key",key=key);result[key]=value
    return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def leaf(name):
    need(type(name)is str and name and Path(name).name==name and name not in(".",".."),"plain-relative-file")
    return name
def read(path,watch):
    path=Path(path)
    need(path.is_absolute()and".."not in path.parts and not any(p.is_symlink()for p in(path,*path.parents)),"direct-input-path")
    with path.open("rb")as stream:
        before=os.fstat(stream.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single-regular-input")
        raw=stream.read();after=os.fstat(stream.fileno())
    physical={key:str(getattr(before,key))for key in FIELDS}
    need(physical=={key:str(getattr(after,key))for key in FIELDS}=={key:str(getattr(path.lstat(),key))for key in FIELDS},"stable-nine-fields")
    pin={"path":str(path),"bytes":len(raw),"sha256":sha(raw),"physical":physical}
    need(str(path)not in watch or watch[str(path)]==pin,"accepted-input-unchanged");watch[str(path)]=pin
    return raw,pin
def unchanged(watch):
    for name,pin in tuple(watch.items()):need(read(Path(name),watch)[1]==pin,"all-input-bytes-and-nine-fields-unchanged")
def put(path,value):
    path=Path(path);need(path.parent.is_dir()and not path.exists()and not any(p.is_symlink()for p in(path,*path.parents)),"fresh-direct-output")
    raw=encoded(value)
    with path.open("xb")as stream:need(stream.write(raw)==len(raw),"complete-write");stream.flush();os.fsync(stream.fileno())
    back,pin=read(path,{});need(back==raw,"complete-readback");return pin

def inspect_raw(raw,snapshot):
    """Read every added source precondition from the complete copied owner."""
    need(type(raw)is bytes and len(raw)==snapshot["length"]and sha(raw)==snapshot["full_sha256"],"whole-owner-binding")
    counts={"live":0,"nonempty":0,"empty_tensors":0,"views":0,"descriptors":0,"descriptor_words":0,"record_rows":0}
    if not raw:
        need(snapshot["pointer"]==0 and not snapshot["nodes"]and not snapshot["tables"],"empty-owner-binding")
        return{**counts,"bytes":0,"sha256":sha(raw),"dtypes":[],"ranks":[],"flags":[],"all84_words_and_all8_tables_bound":True}
    need(len(raw)>=BASE+128,"complete-owner-header");q=lambda at:struct.unpack_from("<Q",raw,at)[0]
    need(raw[64:72]==b"HTSINT02"and raw[BASE:BASE+8]==b"HTOSIN02","current-owner-tags")
    header_words=[q(offset)for offset in(4064,4072,4080,4088)]
    need(header_words[0]in(0,1,2,3),"current-header-execution-mode")
    need(header_words[1]in(0,4),"current-header-default-dtype")
    need(header_words[2]in(0,1),"current-header-grad-mode")
    need(header_words[3]==0,"original-header-dispatch-family")
    slots,pool=q(BASE+16),q(BASE+24);start=BASE+144+552*slots
    need(0<slots<=65536 and slots&(slots-1)==0 and 0<pool<=1<<30 and pool&(pool-1)==0 and len(raw)==start+pool
         and snapshot["header"]["slots"]==slots and snapshot["header"]["pool"]==pool,"complete-owner-extent")
    next_node=q(8)
    need(1<=next_node<=65536 and snapshot["header"]["next"]==next_node and
         set(snapshot["nodes"])=={str(i)for i in range(1,next_node)},"complete-descriptor-domain")
    need(set(snapshot["tables"])=={str(k)for k in range(1,9)},"all-eight-tables");tables={}
    for kind in range(1,9):
        rows=[list(struct.unpack_from("<8Q",raw,BASE+128+((kind-1)*slots+i)*64))for i in range(slots)]
        need(rows==snapshot["tables"][str(kind)],"complete-table-byte-binding",kind=kind)
        tables[kind]=rows;counts["record_rows"]+=slots
    for slot,record in enumerate(tables[1],1):
        if record[1]:
            need(record[4]<=1<<30,"original-tensor-offset-domain",slot=slot,offset=record[4],span=record[5])
    for slot,record in enumerate(tables[5],1):
        if record[1]:
            need(record[5]<=1<<30,"original-saved-offset-domain",slot=slot,offset=record[5],span=record[6])
    nodes={}
    for node in range(1,next_node):
        address=q(4096+(node>>8)*8);need(address&TAG,"relative-descriptor-page",node=node)
        offset=(address&(TAG-1))+(node&255)*DESCRIPTOR
        need(offset<=pool and DESCRIPTOR<=pool-offset,"complete-descriptor-extent")
        words=list(struct.unpack_from("<84Q",raw,start+offset))
        need(words==snapshot["nodes"][str(node)],"all84-descriptor-byte-binding",node=node)
        nodes[node]=words;counts["descriptors"]+=1;counts["descriptor_words"]+=84
    def row(kind,identity):
        slot=identity&0xffffff
        need((identity>>24)&255==kind and 0<slot<=slots and 0<identity>>32<=0xffffffff,"actual-typed-record",kind=kind)
        value=tables[kind][slot-1]
        need(value[0]==identity>>32 and value[1]==1,"actual-live-record",kind=kind);return value
    dtypes,ranks,flags=set(),set(),set()
    for node,words in nodes.items():
        w=lambda offset:words[offset//8]
        if not w(304):continue
        counts["live"]+=1;dtype,rank,numel,marker=w(576),w(0),w(8),w(664)
        need(dtype in(0,1,2,3),"original-dtype-domain",node=node,dtype=dtype)
        need(rank<=4,"original-rank-domain",node=node,rank=rank)
        if numel:
            need(all(dim<1<<63 for dim in words[12:12+rank]),"nonempty-nonnegative-dimensions",node=node);counts["nonempty"]+=1
        else:counts["empty_tensors"]+=1
        need(marker in(0,1,3),"original-view-flags",node=node,flags=marker)
        need(w(200)<=2,"exclude-softmin-public-count",node=node)
        need(w(40)!=81,"exclude-rrelu-saved-domain",node=node)
        dtypes.add(dtype);ranks.add(rank);flags.add(marker)
        if marker:
            counts["views"]+=1
            need(w(304)==w(240)==w(408)==1,"actual-view-tensor-role",node=node);base=nodes.get(w(640))
            need(base is not None,"actual-view-base-present",node=node);bw=lambda offset:base[offset//8]
            need(bw(304)==bw(240)==1 and bw(320)==w(648)and bw(600)>0 and bw(408)==bw(664)==0,"actual-view-base-identity-and-count",node=node)
            need(bw(576)==dtype and bw(216)==w(216)and bw(224)==w(224)and bw(320)<w(320),"actual-view-storage-version-order",node=node)
            version=row(3,w(224));need(w(656)<=version[2],"actual-view-stored-version",node=node)
            requires=int(bool(marker&2 or w(40)!=0 or bw(32)))
            need(w(32)==requires,"actual-view-requires-formula",node=node)
    return{**counts,"bytes":len(raw),"sha256":sha(raw),"dtypes":sorted(dtypes),"ranks":sorted(ranks),"flags":sorted(flags),"header_words_4064_to_4088":header_words,"header_window_hex":raw[4064:4096].hex(),"all84_words_and_all8_tables_bound":True}
def identity(raw,snapshot):
    return{"owner_sha256":sha(raw),"owner_bytes":len(raw),"pointer":snapshot["pointer"],"snapshot_sha256":sha(canonical(snapshot))}
def _owners_in(value):
    if type(value)is dict:
        if{"path","bytes","sha256","archive_sha256"}<=set(value):yield value
        else:
            for item in value.values():yield from _owners_in(item)
    elif type(value)is list:
        for item in value:yield from _owners_in(item)

def replay(actual_root,observer,online,suite):
    """Recheck every original archived owner and committed 84-word snapshot."""
    root=Path(actual_root);watch={};raw,report_pin=read(root/"report.json",watch);report=parse(raw)
    need(suite in CASES,"fixed-resource-suite")
    if report["status"]=="PREPARED_NOT_RUN":
        need(report["native_executed"]is False and not report["cases"]and not online,"preparation-has-no-native-credit")
        unchanged(watch)
        return{"status":"PREPARED_NOT_RUN","native_executed":False,"cases":0,"snapshots":0,"owner_references":0,"inputs":watch}
    need(report["status"]=="PASS"and report["native_executed"]is True and[case["name"]for case in report["cases"]]==CASES[suite]
         and report["case_count"]==report["passed"]==len(CASES[suite]),"complete-original-native-case-population")
    observed,case_rows=[],[]
    for case in report["cases"]:
        need(case["status"]=="PASS"and case["EOF_exit_code"]==0,"original-resource-case-and-exit")
        directory=root/leaf(case["name"]);references=list(_owners_in(case));by_name={}
        for reference in references:
            name=leaf(reference["path"])
            need(name==reference["sha256"]+".owner.xz"and 0<=reference["bytes"]<=128<<20,"original-owner-archive-reference")
            need(name not in by_name or by_name[name]==reference,"identical-shared-owner-reference");by_name[name]=reference
        need(set(p.name for p in directory.glob("*.owner.xz"))==set(by_name),"complete-original-owner-archive-membership")
        def owner(reference):
            compressed,pin=read(directory/leaf(reference["path"]),watch)
            need(sha(compressed)==reference["archive_sha256"],"complete-original-owner-archive-pin")
            decoder=lzma.LZMADecompressor();value=decoder.decompress(compressed,max_length=reference["bytes"]+1)
            need(decoder.eof and not decoder.unused_data and len(value)==reference["bytes"]and sha(value)==reference["sha256"],"complete-original-owner-raw-pin")
            return value
        domains={}
        for name,reference in sorted(by_name.items()):
            value=owner(reference);snapshot=observer.decode_owner(value,0);observer.verify_snapshot(snapshot)
            domains[name]=inspect_raw(value,snapshot)
        snapshots=case["snapshots"]
        need(len(snapshots)==case["committed_84Q_snapshots"]and set(p.name for p in directory.glob("*.snapshot.json.gz"))==
             {leaf(item["snapshot_file"])for item in snapshots},"complete-original-committed84-population")
        for item in snapshots:
            value=owner(item["owner"]);compressed,pin=read(directory/leaf(item["snapshot_file"]),watch)
            saved_raw=gzip.decompress(compressed)
            need(len(saved_raw)<=32*len(value)+65536 and sha(saved_raw)==item["snapshot_sha256"],"complete-original-snapshot-pin")
            saved=parse(saved_raw);snapshot=observer.decode_owner(value,saved["pointer"])
            need(canonical(snapshot)==saved_raw,"all-original-snapshot-fields-unchanged")
            original_result=observer.verify_snapshot(snapshot)
            need(original_result==item["result"],"all-original-owner-equations-unchanged")
            inspect_raw(value,snapshot);observed.append(identity(value,snapshot))
        case_rows.append({"case":case["name"],"snapshots":len(snapshots),"owner_references":len(references),"unique_owners":len(by_name),
                          "domains":domains,"original_owner_equations_unchanged":True,"event_pointer_available":False})
    need(Counter(canonical(row)for row in online)==Counter(canonical(row)for row in observed),"complete-online-decode-snapshot-correspondence")
    need(len(observed)==report["committed_84Q_snapshots"],"all-seven-recipe-snapshots");unchanged(watch)
    return{"status":"PASS_COMPLETE_RESOURCE_ORIGINAL_RAW_DOMAIN","native_executed":True,"cases":len(case_rows),"snapshots":len(observed),
           "owner_references":sum(row["owner_references"]for row in case_rows),"unique_owner_archives":sum(row["unique_owners"]for row in case_rows),
           "online_decoder_calls":len(online),"case_results":case_rows,"all84_words_and_all8_tables_bound":True,
           "original_600_616_storage_version_saved_equations_retained":True,"inputs":watch}

class Monitor:
    def __init__(self,observer,output,suite):
        self.observer,self.output,self.suite=observer,Path(output),suite
        self.original_decode=observer.decode_owner;self.online=[]
        def wrapped(raw,pointer=0):
            snapshot=self.original_decode(raw,pointer);self.observer.verify_snapshot(snapshot);before=canonical(snapshot)
            inspect_raw(raw,snapshot);need(canonical(snapshot)==before,"added-observer-is-read-only")
            self.online.append(identity(raw,snapshot));return snapshot
        observer.decode_owner=wrapped
    def finish(self,actual_root):
        plain=types.SimpleNamespace(decode_owner=self.original_decode,verify_snapshot=self.observer.verify_snapshot)
        value=replay(actual_root,plain,self.online,self.suite)
        online_pin=put(self.output/"physical-domain-online.json",self.online)
        replay_pin=put(self.output/"physical-domain-replay.json",value)
        report={"schema":"heptatorch.resource7.raw-domain.r40.v1","status":value["status"],"suite":self.suite,"cases":value["cases"],
                "snapshots":value["snapshots"],"native_executed":value["native_executed"],
                "original_decoder_called_once_per_live_observation":True,"original_owner_verifier_unchanged":True,
                "online":online_pin,"replay":replay_pin,"full_pytorch_rewrite_complete":False}
        report_pin=put(self.output/"physical-domain-report.json",report)
        return{"status":value["status"],"cases":value["cases"],"snapshots":value["snapshots"],"native_executed":value["native_executed"],"report":report_pin}
def install(observer,output,suite):
    need(suite in CASES,"fixed-monitor-suite");return Monitor(observer,output,suite)
def qualify(actual_root,adaptation,proof,bind):
    """Repeat the exact original checker after full native transport validation."""
    adaptation=Path(adaptation);watch={}
    candidates=[row for row in proof["edits"]if row["derived_path"]=="owner_view05.py"]
    need(len(candidates)==1,"one-original-owner-derivation");row=candidates[0]
    original,original_pin=read(Path(row["original_path"]),watch)
    derived,derived_pin=read(adaptation/"owner_view05.py",watch)
    need(sha(original)==row["original_sha256"]and sha(derived)==row["derived_sha256"],"complete-original-derived-owner-pins")
    inverse=derived
    for edit in reversed(row["edits"]):
        before,after=bytes.fromhex(edit["before_hex"]),bytes.fromhex(edit["after_hex"])
        need(inverse.count(after)==edit["count"],"unique-original-owner-inverse");inverse=inverse.replace(after,before,edit["count"])
    need(inverse==original and row["changed_definitions"]==["pin_profile","decode_owner"],"whole-original-owner-inverse")
    def functions(raw):
        text=raw.decode()
        return{node.name:ast.get_source_segment(text,node).encode()for node in ast.parse(text).body
               if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    before_defs,after_defs=functions(original),functions(derived)
    need(set(before_defs)==set(after_defs)and all(before_defs[name]==after_defs[name]for name in before_defs
         if name not in("pin_profile","decode_owner")),"all-original-owner-checker-definitions-unchanged")
    observer=types.ModuleType("resource7_independent_original_owner");observer.__file__=str(adaptation/"owner_view05.py")
    exec(compile(derived,observer.__file__,"exec"),observer.__dict__)
    raw,receipt_pin=read(adaptation/"physical-domain-report.json",watch);receipt=parse(raw);fixed=proof["physical_original_domain"]
    need(receipt_pin==fixed["report"]and receipt["status"]==fixed["status"],"worker-original-domain-receipt");bound={}
    for key in("online","replay"):
        raw,pin=read(Path(receipt[key]["path"]),watch);need(pin==receipt[key],"complete-worker-domain-input");bound[key]=parse(raw)
    actual=replay(actual_root,observer,bound["online"],receipt["suite"])
    need(actual==bound["replay"],"independent-complete-original-raw-replay");unchanged(watch)
    for path,pin in watch.items():bind(Path(path),pin["sha256"])
    return{"status":actual["status"],"native_executed":actual["native_executed"],"cases":actual["cases"],"snapshots":actual["snapshots"],
            "owner_references":actual["owner_references"],"receipt":receipt_pin,"whole_original_owner_checker_inverse":True,
            "complete_raw_replay_repeated_after_original_transport_checks":True}


# Additional preconditions for the complete R4/BWD source continuations.
# The entire previous raw inspector and every original owner predicate remain.
_original_complete_resource_inspect_before_wrappers = inspect_raw
def inspect_raw(raw, snapshot):
    previous = _original_complete_resource_inspect_before_wrappers(raw, snapshot)
    domain = {"complete_previous_raw_inspector_executed": True,
              "all_original_owner_predicates_retained": True,
              "allocated_descriptors_checked": 0, "live_hold_rows_checked": 0}
    if raw:
        mode = struct.unpack_from("<Q", raw, 4080)[0]
        need(mode == 0, "original-resource-record-mode-zero", mode=mode)
        forbidden = (20, 84, 63320, 63321)
        for node, words in snapshot["nodes"].items():
            need(words[5] not in forbidden, "original-resource-operation-domain",
                 node=int(node), operation=words[5])
            domain["allocated_descriptors_checked"] += 1
        for index, row in enumerate(snapshot["tables"]["6"], 1):
            if row[1]:
                need(row[4] <= 3, "original-resource-Hold-role-domain",
                     slot=index, role=row[4])
                domain["live_hold_rows_checked"] += 1
        domain.update(actual_header4080=mode, excluded_operations=list(forbidden),
                      live_Hold_role_minimum=0, live_Hold_role_maximum=3,
                      complete84Q_and_eight_tables_reused_without_projection=True)
    return {**previous, "additional_complete_wrapper_source_domain": domain}
