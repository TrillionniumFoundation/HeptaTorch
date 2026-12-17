"""A separately bounded I64 ViewInfo transition ledger; preserve the old no-history ledger."""
import ast
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE / "owner672_saved2841.py"
_spec = importlib.util.spec_from_file_location("saved4_history_complete_owner", OWNER)
observer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(observer)
w = observer.w
need = observer.need

def marked(snapshot):
    return {int(i): n for i,n in snapshot["nodes"].items() if w(n,664)}

def argument(snapshot, handle):
    slots=snapshot["header"]["slots"]
    need(handle>>24&255==1 and 0<(handle&0xffffff)<=slots,"history-command-T-handle")
    row=snapshot["tables"]["1"][(handle&0xffffff)-1]
    need(row[0]==handle>>32 and row[1]==1,"history-command-T-generation")
    n=snapshot["nodes"][str(row[6])]
    need(w(n,200)==w(n,240)==w(n,304)==1,"history-command-public-live-T")
    return row[6],n

def domain(before,after,command,records,status):
    need(len(command)==8,"history-eight-word-command")
    left,right=marked(before),marked(after)
    need(left or right,"separate history domain requires real ViewInfo")
    need(len(left)<=1 and len(right)<=1,"one original holes-view domain")
    allowed={69,97,60,42,103,107,41,40,43,44,70,66,53}
    need(command[0] in allowed,"I64-holes-view-transition-scope",opcode=command[0])
    for snapshot,views in ((before,left),(after,right)):
        for index,node in views.items():
            need(w(node,664)==1 and w(node,576)==2 and w(node,32)==w(node,40)==0
                 and w(node,240)==w(node,304)==w(node,408)==1,
                 "I64-holes-view-no-autograd-history-role",node=index)
            need(w(node,0)==1 and w(node,8)==2 and node[12:16]==[2,0,0,0]
                 and node[16:20]==[2,0,0,0] and w(node,232)==8,
                 "exact-original-I64-holes-geometry",node=index)
            base_index=w(node,640)
            base=snapshot["nodes"][str(base_index)]
            need(w(base,0)==1 and w(base,8)==5 and base[12:16]==[5,0,0,0]
                 and base[16:20]==[1,0,0,0] and w(base,232)==0
                 and w(base,576)==2 and w(base,32)==w(base,40)==w(base,408)==w(base,664)==0
                 and w(base,240)==w(base,304)==1,
                 "exact-original-I64-holes-ultimate-base",node=index)
            need(w(node,648)==w(base,320) and w(base,320)<w(node,320)
                 and w(node,216)==w(base,216) and w(node,224)==w(base,224),
                 "I64-holes-original-base-storage-version-incarnation",node=index)
            version=snapshot["tables"]["3"][(w(node,224)&0xffffff)-1]
            need(w(node,656)==version[2]==0,"I64-holes-no-version-refresh-domain",node=index)
    if status:
        # The complete unmodified original rollback and storage ledger runs next.
        need(left.keys()==right.keys(),"failed-history-view-population-unchanged")
        return
    need(len(records)==1 and records[0]["opcode"]==command[0],"history-exact-single-result")
    created=set(right)-set(left);released=set(left)-set(right)
    if command[0]==69:
        need(not left and len(created)==1 and not released
             and command[2]==96 and command[3]==80 and not any(command[4:]),
             "one-full-original-holes-view-command")
        base_index,base=argument(before,command[1])
        view_index,node=next(iter(right.items()))
        need(view_index==before["header"]["next"] and w(node,640)==base_index
             and w(node,648)==w(base,320)
             and records[0]["value"]==w(node,192) and w(node,200)==1,
             "new-ViewInfo-attributed-to-actual-public-base-and-result")
    else:
        need(not created,"no-unrequested-I64-ViewInfo-creation")
    for index in set(left)&set(right):
        old,new=left[index],right[index]
        fields=(0,8,32,40,216,224,232,240,304,320,408,576,640,648,656,664)
        need(all(w(old,k)==w(new,k) for k in fields)
             and old[12:20]==new[12:20],
             "retained-I64-ViewInfo-full-identity-geometry-history-unchanged",node=index)
        old_token,new_token=w(old,192),w(new,192)
        old_public,new_public=w(old,200),w(new,200)
        if new_token!=old_token:
            need(command[0]==107 and old_public==0 and new_public==1
                 and (new_token&0xffffffff)==(old_token&0xffffffff)
                 and new_token>>32==(old_token>>32)+1 and records[0]["value"]==new_token,
                 "Saved-republication-exact-next-T-generation",node=index)
            owner_index,owner=argument(before,command[1])
            pairs=before["binary_saved_roots"][str(owner_index)]
            slot=command[2]
            need(slot in (0,1) and pairs[2*slot:2*slot+2]==[index,w(old,320)],
                 "Saved-republication-original-node-incarnation",node=index)
            old_row=before["tables"]["1"][(old_token&0xffffff)-1]
            new_row=after["tables"]["1"][(new_token&0xffffff)-1]
            need(new_row==[old_row[0]+1,*old_row[1:]],
                 "Saved-republication-only-T-generation-changes",node=index)
        elif old_public!=new_public:
            need(command[0]==41 and old_public==1 and new_public==0
                 and command[1]==old_token and w(new,600)>0,
                 "public-drop-retains-exact-private-Saved-view",node=index)
    if released:
        need(command[0]==41 and len(released)==1,"only-public-release-retires-original-ViewInfo")
        index,node=argument(before,command[1])
        need(released=={index},"retired-ViewInfo-is-exact-original-release-argument")
        after_node=after["nodes"][str(index)]
        need(w(after_node,200)==w(after_node,240)==0
             and not any(w(after_node,k) for k in (640,648,656,664)),
             "released-original-view-clears-entire-ViewInfo")
    bases={w(n,640) for n in [*left.values(),*right.values()]}
    for base_index in bases:
        old=before["nodes"][str(base_index)];new=after["nodes"][str(base_index)]
        delta=sum(w(n,640)==base_index for n in right.values())-sum(w(n,640)==base_index for n in left.values())
        need(w(new,600)-w(old,600)==delta and w(new,208)-w(old,208)==delta,
             "one-exact-base-private-and-node-reference-per-ViewInfo",base=base_index)
    need(not any(w(n,664) for i,n in after["nodes"].items() if int(i) not in right),
         "complete-I64-ViewInfo-population")

_CACHE = None
def history_ledger():
    global _CACHE
    if _CACHE is not None:return _CACHE
    raw=OWNER.read_bytes()
    tree=ast.parse(raw)
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="verify_isolated_transition")
    original=b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    before=b'    need(not any(w(n,664) for s in (before,after) for n in s["nodes"].values()),\n         "new-view-history-transition-not-qualified")\n'
    after=b'    verify_exact_I64_holes_history_domain(before,after,command,records,status)\n'
    need(original.count(before)==1,"exact-complete-original-history-scope-selector")
    derived=original.replace(before,after)
    need(derived.replace(after,before)==original,"entire-original-storage-allocation-incarnation-and-rollback-ledger-inverse")
    namespace=dict(observer.__dict__)
    namespace["verify_exact_I64_holes_history_domain"]=domain
    exec(compile(derived,str(HERE/"history_transition.py")+":separate-I64-domain","exec",dont_inherit=True,optimize=0),namespace)
    proof=dict(original_function_sha256=hashlib.sha256(original).hexdigest(),
        separate_history_function_sha256=hashlib.sha256(derived).hexdigest(),
        complete_original_function_inverse=True,
        original_no_history_function_unchanged=True,
        all_original_storage_allocation_incarnation_and_failure_rollback_predicates_preserved=True,
        separate_domain="one original non-differentiable I64 holes view, exact shape/stride/offset/base and every ViewInfo retain/release",
        no_structural_only_downgrade=True)
    _CACHE=namespace["verify_isolated_transition"],proof
    return _CACHE

def verify_isolated_transition(before,after,command,records,status=0):
    if not marked(before) and not marked(after):
        result=observer.verify_isolated_transition(before,after,command,records,status)
        return dict(result,selected_transition_domain="unchanged-original-no-ViewInfo")
    function,proof=history_ledger()
    result=function(before,after,command,records,status)
    return dict(result,selected_transition_domain="complete-original-I64-holes-ViewInfo",
        exact_history_transition_proof=proof)


def run_copied_controls(actual_root,output):
    import copy
    import gzip
    import json
    actual_root,output=Path(actual_root),Path(output)
    output.mkdir()
    report=json.loads((actual_root/"report.json").read_bytes())
    case=next(row for row in report["cases"] if row["name"]=="mixed-view-release")
    with gzip.open(actual_root/"mixed-view-release/snapshots.jsonl.gz","rb") as stream:
        snapshots={row["label"]:row["snapshot"] for line in stream for row in [json.loads(line)]}
    events={row["label"]:row for row in case["events"]}
    def pair(label,command):
        return snapshots[label+":before"],snapshots[label+":after"],command,events[label]["records"],0
    create_before=snapshots["real integer holes view:before"]
    create_after=snapshots["real integer holes view:after"]
    vi,vn=next(iter(marked(create_after).items()))
    base=w(create_after["nodes"][str(w(vn,640))],192)
    create=pair("real integer holes view",[69,base,96,80,0,0,0,0])
    publish_before=snapshots["publish original Saved view:before"]
    root=next(int(i) for i in publish_before["binary_saved_roots"])
    root_handle=w(publish_before["nodes"][str(root)],192)
    publish=pair("publish original Saved view",[107,root_handle,1,0,0,0,0,0])
    release_before=snapshots["release published Saved view:before"]
    held=w(next(iter(marked(release_before).values())),192)
    release=pair("release published Saved view",[41,held,0,0,0,0,0,0])
    for fixture in (create,publish,release):
        need(verify_isolated_transition(*fixture)["status"]=="PASS","actual-history-control-baseline")
    tests=[]
    def add(name,base_fixture,mutate,rule):
        tests.append((name,base_fixture,mutate,rule))
    def opcode(code):
        def change(row):
            row[2][0]=code;row[3][0]["opcode"]=code
        return change
    add("no unrelated command creates ViewInfo",create,opcode(97),"no-unrequested-I64-ViewInfo-creation")
    add("original full view configuration width",create,lambda r:r[2].__setitem__(3,64),"one-full-original-holes-view-command")
    add("original base generation",create,lambda r:r[2].__setitem__(1,r[2][1]+(1<<32)),"history-command-T-generation")
    add("result belongs to new view",create,lambda r:r[3][0].__setitem__("value",base),"new-ViewInfo-attributed-to-actual-public-base-and-result")
    add("only Saved accessor republishes",publish,opcode(53),"Saved-republication-exact-next-T-generation")
    add("actual selected Saved original pair",publish,lambda r:r[2].__setitem__(2,0),"Saved-republication-original-node-incarnation")
    add("republish exposes new public generation",publish,lambda r:r[3][0].__setitem__("value",held-(1<<32)),"Saved-republication-exact-next-T-generation")
    add("only exact public release retires ViewInfo",release,opcode(53),"only-public-release-retires-original-ViewInfo")
    def failed(row):
        row[3]=[];row[4]=7
    add("failure keeps entire original Owner bytes",publish,failed,"failed-frame-full-owner-rollback")
    def geometry(row):
        index=next(iter(marked(row[1])))
        row[1]["nodes"][str(index)][16]=0
    add("bounded original holes geometry",create,geometry,"exact-original-I64-holes-geometry")
    results=[]
    for index,(name,fixture,mutate,rule) in enumerate(tests,1):
        originals=[observer.canonical(fixture[0]),observer.canonical(fixture[1])]
        changed=copy.deepcopy(list(fixture));mutate(changed)
        observed=None
        try:verify_isolated_transition(*changed)
        except AssertionError as error:
            if error.args and isinstance(error.args[0],dict):observed=error.args[0].get("observer_rule")
        unchanged=originals==[observer.canonical(fixture[0]),observer.canonical(fixture[1])]
        need(observed==rule and unchanged,"actual-history-copied-negative",case=name,expected=rule,observed=observed)
        with gzip.open(output/("case-%02d.json.gz"%index),"wb") as stream:
            stream.write(observer.canonical(dict(name=name,before=changed[0],after=changed[1],
                command=changed[2],records=changed[3],status=changed[4],expected_rule=rule,observed_rule=observed)))
        results.append(dict(name=name,expected_rule=rule,observed_rule=observed,native_snapshots_unchanged=unchanged))
    result=dict(status="PASS_ALL_SEPARATE_HISTORY_COPIED_NEGATIVES",cases=results,count=len(results),
        new_native_executions=0,target_memory_written=False,original_17_controls_replaced=False)
    with (output/"report.json").open("x") as stream:
        json.dump(result,stream,sort_keys=True,indent=2);stream.write("\n")
    return result
