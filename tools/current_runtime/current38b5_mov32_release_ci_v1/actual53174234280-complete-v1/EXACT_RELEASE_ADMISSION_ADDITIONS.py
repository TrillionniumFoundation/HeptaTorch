# Pure read-only additions to the retained complete original CI admission.
def final_report_contract(d,stages,proof_summary):
    need(d["schema"]=="heptatorch.current38b5-mov32.complete-ci-result.v1"and d["status"]=="PASS_CURRENT_RELEASE_FOUR_ORIGINAL_STAGES_AND_FRESH_IMAGE"and d["head"]==HEAD and d["suffix"]==SUFFIX,"exact original final identity")
    no_grant(d)
    need(d["native_or_compiler_executed_by_reader"]is False and d["full_SOURCE_admission"]is None and d["original_source_job11116"]=="UNKNOWN","unchanged final scope")
    need(d["all_complete_inputs_unchanged"]is True and d["whole_fresh_image_equal_installed"]is True,"actual final complete predicates")
    equal(d["source"],SOURCE,"exact final full source")
    equal(d["source_counts"],COUNTS,"exact final whole population")
    equal(d["native"],IMAGE,"exact final image")
    equal(d["all_original14_limits"],CAPS,"final original14caps")
    equal(d["whole_image_equality"],dict(IMAGE,whole_bytes_equal=True),"entire final image equality witness")
    equal(d["complete_machine_proof"],proof_summary,"entire final proof summary")
    equal(d["actual_limits"],{"AS_bytes":2147483648,"CPU_seconds":90,"nice":19,"wall_seconds":120},"original final90/120/2GiB")
    need(0<=d["CPU_seconds"]<=90 and 0<=d["wall_seconds"]<=120,"original final measured bounds")
    expected={s:{k:stages[s][k]for k in("status","limits","process")}for s in STATUSES}
    equal(d["stages"],expected,"all four original reports and final complete projection")
    need(set(d["whole_controls"])=={"ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py","ADMIT_CURRENT_CI.py"},"all six exact final controls")

def admit_final(A,stages,proof_summary,prep):
    d=A.doc("final/REPORT.json")
    final_report_contract(d,stages,proof_summary)
    cp=CHECKOUT+"/tools/current_runtime/current38b5_mov32_release_ci_v1"
    argv=["/usr/bin/python3","-I","-S","-B",cp+"/RELEASE_CI.py","final","--repo",CHECKOUT,"--root",ORIGINAL.rstrip("/"),"--head",HEAD,"--manifest-bytes","28209","--manifest-sha256","c519c977795b959c4ec890244a154cd622559c328731df88b61af72a0a6e7650","--suffix",SUFFIX]
    process=local_original_process(A,"final-process",90,120,2147483648,argv)
    stdout=parse(A.raw("final-process/stdout"))
    need(stdout["status"]==d["status"]and stdout["head"]==HEAD and stdout["full_pytorch_rewrite_complete"]is False,"complete original final stdout status")
    need(A.bind(stdout["report"],"final/stdout-report")=="final/REPORT.json","exact final stdout report path")
    need(A.bind(d["preparation"],"final/preparation")=="preparation/REPORT.json","exact final preparation")
    equal(d["whole_controls"],prep["preparation"]["formal_controls"],"all final/preparation control identities")
    for name,row in d["whole_controls"].items():
        need(A.bind(row,"final/control/"+name)=="preparation/formal/"+name,"exact final control role")
    need(A.bind(d["fresh_image"],"final/fresh-image")=="native/result/cold/heptatorch","exact fresh image role")
    need(A.bind(d["installed_image"],"final/installed-image")=="preparation/installed/bin/heptatorch","exact installed image role")
    fresh=A.raw("native/result/cold/heptatorch",IMAGE)
    installed=A.raw("preparation/installed/bin/heptatorch",IMAGE)
    need(fresh==installed,"all bytes of fresh and installed exact image")
    cases=[]
    def reject(name,edit):
        m=copy.deepcopy(d);edit(m)
        try:final_report_contract(m,stages,proof_summary)
        except(ValueError,KeyError,TypeError):cases.append({"name":name,"rejected":True})
        else:raise ValueError("final report mutant accepted: "+name)
    reject("other_head",lambda m:m.__setitem__("head","0"*40))
    reject("other_suffix",lambda m:m.__setitem__("suffix","0-1"))
    reject("false_image_equality",lambda m:m.__setitem__("whole_fresh_image_equal_installed",False))
    reject("new_qualification",lambda m:m.__setitem__("runtime_qualified",True))
    reject("incomplete_recheck",lambda m:m.__setitem__("all_complete_inputs_unchanged",False))
    reject("changed_image_hash",lambda m:m["native"].__setitem__("sha256","0"*64))
    reject("wrong_image_extent",lambda m:m["whole_image_equality"].__setitem__("bytes",IMAGE["bytes"]+1))
    reject("wrong_source_population",lambda m:m["source_counts"].__setitem__("functions",COUNTS["functions"]-1))
    reject("missing_one_proof_unit",lambda m:m["complete_machine_proof"].__setitem__("all_units",63))
    reject("changed_final_budget",lambda m:m["actual_limits"].__setitem__("wall_seconds",121))
    reject("changed_service_PID",lambda m:m["stages"]["native"]["process"].__setitem__("pid",0))
    reject("missing_final_control",lambda m:m["whole_controls"].pop("ADMIT_CURRENT_CI.py"))
    A.walk(d,"complete-original-final-result")
    return {"original_final_report":d,"actual_original_final_process":process,"whole_fresh_and_installed_image_bytes_equal":True,"actual_rejected_final_mutants":len(cases),"final_rejection_controls":cases,"archived_final_controller_executed":False}
