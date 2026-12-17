"""Ten named original239 requests; exact prior arithmetic and unrelated refusals remain."""
import ast,hashlib,struct,types
from pathlib import Path
from common2019_half47_successors_v2.cases import CASES,LABELS,CASE_SHA256,require,packet,raw_input,source_contract
from common2019_half47_successors_v2.reference_reader import read_reference
from common2019_half47_successors_v2.owner import Family,PROOF
from common2019_half47_successors_v2.alias_owner import AliasFamily
sha=lambda raw:hashlib.sha256(raw).hexdigest()
class CurrentTen:
    def __init__(self,repository,inputs):
        self.repository=Path(repository).resolve(strict=True)
        for path in sorted(Path(__file__).resolve().parent.rglob("*.py")):inputs.bind(path)
        self.reference=read_reference(self.repository,inputs)
        self.rows=self.reference["controls"];require(tuple(self.rows)==LABELS,"all ten exact original slots")
        self.proof=dict(schema="heptatorch.half47.current2019.ten-successors.v1",
            reference_sha256=self.reference["report_sha256"],reference_process_sha256=self.reference["process_sha256"],
            source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
            native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
            case_sha256=CASE_SHA256,labels=list(LABELS),original239_source=source_contract(),
            original_requests=239,predecessor_successors=88,retained_refusals=141,
            exact_additional_sqrt=2,exact_additional_views=4,exact_additional_FE_views=2,
            exact_additional_detach=2,exact_additional_data_alias=2,actual_alias_version_probes=4,
            original47_population_and_four_allocation_recoveries_unchanged=True,
            complete_original_parent_owner_predicates_retained=True,
            half_dense_only_role_explicitly_extended_for_four_named_views=True,
            family_role_derivation=PROOF,actual_Torch_reference=True,host_expected_values_computed=False,
            current_runtime_numerics_require_actual_execution=True,
            previous_F64_reference_or_native_PASS_transferred=False)
    def observe(self,driver,token,expected,label):
        got=driver.n.tensor(token)
        for key in("dtype","shape","strides","numel","element_size","storage_bytes","version",
                   "requires_grad","is_leaf","is_view","retains_grad"):
            driver.check(label+"/"+key,got[key],expected[key])
        driver.check(label+"/device",got["device"],"cpu")
        driver.check(label+"/offset-elements",got["storage_offset_elements"],expected["storage_offset"])
        driver.check(label+"/offset-bytes",got["storage_offset_bytes"],2*expected["storage_offset"])
        driver.check(label+"/no-history",got["grad_fn"],None);driver.check(label+"/no-gradient",got["grad_is_none"],True)
        driver.check(label+"/all-logical-bits",got["logical"],self.reference["blob"](expected["logical"]))
        driver.check(label+"/all-storage-bits",got["storage"],self.reference["blob"](expected["storage"]))
        return got
    def sqrt(self,driver,label,body,source,row):
        owner=driver.owner;original=owner.f64_command_metadata;old_boundary=owner.verify_frame_boundary
        before=self.observe(driver,source,row["input"],label+"/source-before")
        def metadata(before,after,command,record):
            require(command==[3,11,source,0,0,0,0,0]and record["opcode"]==3,"exact retained sqrt command")
            source_index=owner.public_node(before,source);result=owner.public_node(after,record["value"])
            old=before["nodes"][str(source_index)]
            require(owner.w(old,576)==row["spec"]["base"]["dtype"],"exact original Half sqrt dtype")
            role=owner.half_role(after,result)
            require(role["dtype"]==owner.w(old,576),"same dtype actual sqrt")
            owner._half_fresh_result(before,after,result,[source_index]);owner._f64_source_unchanged(before,after,source_index)
            return dict(operation=3,unary_operation=11,role=role,input_all84words_unchanged=True,
                exact_successor_label=label,actual_Torch_result_used=True)
        def boundary(before,after,commands,status,records,request,**kwargs):
            previous=old_boundary(before,after,commands,status,records,request,**kwargs)
            if request!=body:return previous
            require(status==0 and len(commands)==len(records)==1,"one actual successful sqrt")
            return dict(previous,explicit_half_sqrt=metadata(before,after,commands[0],records[0]))
        owner.verify_frame_boundary=boundary
        try:
            status,records=driver.n.exchange(body,label)
            driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
                expected_status=0,record_count=len(records),predecessor_expected_status=7,
                successor_reference_index=row["index"],successor_kind="Half-sqrt"))
            driver.check(label+"/actual-frame-status",status,0)
            driver.check(label+"/one-result",[r["opcode"]for r in records],[3])
            token=records[0]["value"];got=self.observe(driver,token,row["result"],label+"/result")
            for key in("tensor_identity","storage_identity","native_version_identity"):
                driver.check(label+"/fresh-"+key,got[key]!=before[key],True)
            now=driver.n.tensor(source)
            require(set(now)==set(before),"whole source observation population")
            for key in before:
                if key!="owner":driver.check(label+"/source-unchanged/"+key,now[key],before[key])
            driver.n.one(41,token)
            restored=driver.n.tensor(source)
            for key in before:
                if key!="owner":driver.check(label+"/released-result-preserves-source/"+key,restored[key],before[key])
            driver.rng_unchanged(label+"/complete-successor")
            return status
        finally:
            require(owner.verify_frame_boundary is boundary and owner.f64_command_metadata is original,
                "only the scoped whole sqrt boundary was installed")
            owner.verify_frame_boundary=old_boundary
    def view(self,driver,label,body,source,row):
        factory=row["spec"]["legacy_same_frame"]
        original=None if factory else self.observe(driver,source,row["input"],label+"/source-before")
        before,endpoint,raw=driver.n.capture(label+"/complete-successor-before")
        family=Family(driver.owner,before,raw,source,row,self.reference,factory)
        with family.installed(driver,body):
            status,records=driver.n.exchange(body,label)
            driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
                expected_status=0,record_count=len(records),predecessor_expected_status=7,
                successor_reference_index=row["index"],successor_kind="Half-noAD-view"))
            driver.check(label+"/actual-frame-status",status,0)
            root,alias=family.source,family.view
            require(root is not None and alias is not None,"all committed actual capabilities captured")
            source_now=self.observe(driver,root,row["input"],label+"/source-after")
            view_now=self.observe(driver,alias,row["result"],label+"/view")
            driver.check(label+"/fresh-Tensor",view_now["tensor_identity"]!=source_now["tensor_identity"],True)
            for key in("storage_identity","native_version_identity"):
                driver.check(label+"/shared-"+key,view_now[key],source_now[key])
            driver.check(label+"/retained-original-root",view_now["base_tensor_identity"],source_now["tensor_identity"])
            driver.n.one(41,alias);restored=driver.n.tensor(root);baseline=source_now if factory else original
            for key in baseline:
                if key!="owner":driver.check(label+"/source-after-view-release/"+key,restored[key],baseline[key])
            cleaned,_,cleaned_raw=driver.n.capture(label+"/view-released")
            require(not family.live(cleaned,family.view_index),"complete view descriptor released")
            family.unrelated(cleaned);family.inventory(cleaned_raw,[family.root_index])
            if not factory:
                require(cleaned["nodes"][str(family.root_index)]==before["nodes"][str(family.root_index)],
                    "all84 original root words restored after alias release")
                for kind,offset in((2,27),(3,28)):
                    identity=before["nodes"][str(family.root_index)][offset]
                    require(driver.owner._live_row(cleaned,kind,identity,"released-family")==
                        driver.owner._live_row(before,kind,identity,"original-family"),"whole original shared row restored")
            else:
                driver.n.one(41,root);final,_,final_raw=driver.n.capture(label+"/whole-FE-family-released")
                require(not family.live(final,family.root_index)and not family.live(final,family.view_index),
                    "both FE capabilities fully released")
                family.unrelated(final);family.inventory(final_raw,[])
            driver.rng_unchanged(label+"/successful-view")
        return status
    def alias(self,driver,label,body,source,row):
        kind=row["spec"]["kind"];opcode=19 if kind=="detach"else 55
        literal=raw_input(row["spec"]);dtype=row["spec"]["base"]["dtype"]
        before_value=self.observe(driver,source,row["input"],label+"/source-before")
        before,_,raw=driver.n.capture(label+"/complete-alias-before")
        family=AliasFamily(driver.owner,before,raw,source,kind)
        status,records=driver.n.exchange(body,label)
        driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
            expected_status=0,record_count=len(records),predecessor_expected_status=7,
            successor_reference_index=row["index"],successor_kind="Half-"+kind))
        driver.check(label+"/actual-frame-status",status,0)
        driver.check(label+"/one-original-record",[r["opcode"]for r in records],[opcode])
        require(records[0]["payload"]==b"","exact empty alias payload")
        token=records[0]["value"];after,_,after_raw=driver.n.capture(label+"/complete-alias-after")
        family.capture_identity(after,token);family.verify(after,after_raw,("root","alias"),0,0,literal)
        got=self.observe(driver,token,row["result"],label+"/result")
        driver.check(label+"/fresh-Tensor",got["tensor_identity"]!=before_value["tensor_identity"],True)
        driver.check(label+"/shared-Storage",got["storage_identity"],before_value["storage_identity"])
        driver.check(label+"/exact-Version-sharing",got["native_version_identity"]==before_value["native_version_identity"],kind=="detach")
        current=driver.n.tensor(source)
        require(set(current)==set(before_value),"whole original source observation population")
        for key in before_value:
            if key!="owner":driver.check(label+"/source-unchanged/"+key,current[key],before_value[key])
        driver.n.one(41,token);released,_,released_raw=driver.n.capture(label+"/alias-released")
        family.verify(released,released_raw,("root",),0,0,literal)
        # A separate exact-input family exercises actual Version propagation,
        # source-first destruction and remaining-alias lifetime. Original source
        # values and Versions remain unchanged throughout these extra frames.
        probe=row["version_probe"];root=driver.n.create(dtype,[2],literal)
        root_key=label+"/version-probe-root";alias_key=label+"/version-probe-alias"
        driver.live[root_key]=root
        self.observe(driver,root,probe["input"],label+"/probe-input")
        start,_,start_raw=driver.n.capture(label+"/probe-before-alias")
        tested=AliasFamily(driver.owner,start,start_raw,root,kind)
        alias=driver.n.one(opcode,root)["value"];driver.live[alias_key]=alias
        joined,_,joined_raw=driver.n.capture(label+"/probe-alias-created")
        tested.capture_identity(joined,alias);tested.verify(joined,joined_raw,("root","alias"),0,0,literal)
        self.observe(driver,alias,probe["alias_before"],label+"/probe-alias-before")
        driver.n.one(100,alias,0x3c00 if dtype==5 else 0x3f80,0)
        self.observe(driver,root,probe["source_after_alias_fill"],label+"/probe-source-after-fill")
        self.observe(driver,alias,probe["alias_after_fill"],label+"/probe-alias-after-fill")
        mutated,_,mutated_raw=driver.n.capture(label+"/probe-after-fill")
        root_version=probe["source_after_alias_fill"]["version"];alias_version=probe["alias_after_fill"]["version"]
        filled=self.reference["blob"](probe["alias_after_fill"]["logical"])
        tested.verify(mutated,mutated_raw,("root","alias"),root_version,alias_version,filled)
        driver.n.one(41,root);driver.live.pop(root_key)
        alive,_,alive_raw=driver.n.capture(label+"/probe-source-released")
        tested.verify(alive,alive_raw,("alias",),root_version,alias_version,filled)
        self.observe(driver,alias,probe["alias_after_source_release"],label+"/probe-surviving-alias")
        driver.n.one(41,alias);driver.live.pop(alias_key)
        final,_,final_raw=driver.n.capture(label+"/probe-both-released")
        tested.verify(final,final_raw,(),root_version,alias_version,filled)
        restored=driver.n.tensor(source)
        for key in before_value:
            if key!="owner":driver.check(label+"/complete-probe-preserves-original/"+key,restored[key],before_value[key])
        driver.rng_unchanged(label+"/complete-alias-successor")
        return status
    def success(self,driver,label,body,expected,wire):
        require(label in self.rows and expected==7,"only ten named old unsupported requests change")
        row=self.rows[label];spec=row["spec"];factory=spec["legacy_same_frame"]
        source=None if factory else driver.live["F16"if spec["base"]["dtype"]==5 else"BF16"]
        require(body==packet(wire,spec,source),"every original envelope literal operand FE alias and padding byte")
        if spec["kind"]=="sqrt":return self.sqrt(driver,label,body,source,row)
        if spec["kind"]in("detach","data"):return self.alias(driver,label,body,source,row)
        return self.view(driver,label,body,source,row)
