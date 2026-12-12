"""Explicit whole v1 source inverse and unchanged26 actual H pagination controls."""
from pathlib import Path
import copy,json,struct,types,zlib
ORIGINAL=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_resources_v1")
ORIGINAL_CONTRACT="f0c293bec094d8b5fd970fdc2d9f283d30a0437ea8c8970e5af22b74980eb9eb"
FIXTURE_ROOT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reduce_pure_v4")
AUTHORITY_PIN="3ef5343ca95411f7d21b9cce257583160e6a9e4414b71d8c5d0a4a05a25c43da"
REPORT_PIN="c059dc58c351933ff085c98651fa478a14eb58e9fb48fad9f8b67cc4b2da384a"
EVIDENCE_PIN="6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a"
CONTROLS_PIN="ebeff48142aabeeb54cfb4adca4b48679cda456132c29aa3e601f5ca058c7d1c"
def need(value,message):
 if not value:raise AssertionError(message)
def verify(directory,c,bind):
 directory=Path(directory);parent=ORIGINAL.with_name("rankn_i64_dims_resources_v2")
 oldc=json.loads(bind(parent/"source-contract.json","efea36effe9ccc0763261d31dd1565512578387afcc9109771724bf4a067fe4a"))
 oldraw=bind(parent/"pagination_controls.py","fde6282e7bd8bb8e0df84e05de88cc531d685aab7a378b86894e1ff5782e03dd")
 frozen=types.ModuleType("rankn1411_frozen_pagination_inverse");frozen.__file__=str(parent/"pagination_controls.py");exec(compile(oldraw,frozen.__file__,"exec",dont_inherit=True,optimize=0),frozen.__dict__)
 original=frozen.verify(parent,oldc,bind)
 need(bind(directory/"authority.py",EVIDENCE_PIN)==bind(FIXTURE_ROOT/"evidence.py",EVIDENCE_PIN),"whole original canonical H parser unchanged")
 derivation=json.loads(bind(parent/"pagination-derivation.json",oldc["local_inputs"]["pagination-derivation.json"]))
 block=derivation["original_26_control_block"].encode()
 need(bind(directory/"pagination_controls.py",c["local_inputs"]["pagination_controls.py"]).count(block)==1
  and oldraw.count(block)==1,"complete original26 corruption controls unchanged")
 return dict(original_resource12_v2_complete_inverse=original,original26_control_block_unchanged=True,parser_sha256=EVIDENCE_PIN)
def check(s,c,bind=None):
    if bind is None:bind=s.read
    verify(Path(s.__file__).parent,c,bind)
    E=s.load(Path(s.__file__).with_name("authority.py"),"rankn152_actual_pagination_control_parser",EVIDENCE_PIN,bind)
    multi=json.loads(bind(FIXTURE_ROOT/"fixtures/actual-v3-controls-authority.json",AUTHORITY_PIN))
    multi_report=json.loads(bind(FIXTURE_ROOT/"fixtures/actual-v3-controls-report.json",REPORT_PIN))
    multi_job="1a2694d63c3-10ced-d5d0"
    need(multi["schema"]=="heptatorch.original-H-authority.v1"and multi["job_id"]==multi_job and len(multi["output_pages_raw"])==2,"unchanged actual two-page fixture")
    multi_state,multi_streams=E.complete_h_authority(multi["terminal_raw"],multi["output_pages_raw"],multi_job)
    need(len(multi_streams["stdout"])==18842 and multi_streams["stderr"]==b""and json.loads(multi_streams["stdout"])==multi_report and multi_report["negative_count"]==139 and multi_report["native_executed"]is False,"whole actual SOURCE fixture output, no numerical qualification")
    negative=[]
    def reject(name,call):
        try:call()
        except (AssertionError,ValueError,KeyError,TypeError,OSError,EOFError,zlib.error)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("accepted altered complete record: "+name)
    multi_pages=[E.unpack_raw_tool(x)for x in multi["output_pages_raw"]]
    need([x["stdout"]["size"]for x in multi_pages]==[18842,18842]
         and [x["stdout"]["offset"]for x in multi_pages]==[0,16384]
         and [x["stdout"]["next_offset"]for x in multi_pages]==[16384,18842],
         "actual total-size and page cursor evidence")
    pagination_start=len(negative)
    def reject_pages(name,mutate):
        changed=copy.deepcopy(multi_pages);mutate(changed)
        reject("multipage-"+name,lambda:E.complete_h_authority(multi["terminal_raw"],
               [json.dumps(x)for x in changed],multi_job))
    reject_pages("missing-final",lambda p:p.pop())
    reject_pages("reordered",lambda p:p.reverse())
    reject_pages("duplicated-first",lambda p:p.insert(1,copy.deepcopy(p[0])))
    reject_pages("extra-final-EOF",lambda p:p.append(copy.deepcopy(p[-1])))
    reject_pages("wrong-job",lambda p:p[1].update(job_id="wrong"))
    for index,key,value in((0,"size",16384),(1,"size",2458),(1,"size",18843),
                            (1,"offset",16385),(1,"offset",0),(0,"next_offset",16383),
                            (0,"offset",True),(0,"eof",True),(1,"eof",False),
                            (0,"text","wrong"),(1,"bytes_hex","zz"),(0,"size",True)):
        reject_pages("%d-%s-%s"%(index,key,value),
          lambda p,index=index,key=key,value=value:p[index]["stdout"].update({key:value}))
    reject_pages("nonadvancing",lambda p:p[0]["stdout"].update(next_offset=0,text="",bytes_hex="",eof=False))
    reject_pages("stderr-size",lambda p:p[1]["stderr"].update(size=1))
    reject_pages("stderr-eof",lambda p:p[1]["stderr"].update(eof=False))
    reject_pages("missing-channel",lambda p:p[1].pop("stderr"))
    for name,mutate in(
      ("seen-drift",lambda t:t["log_bytes"]["stdout"].update(seen=18843)),
      ("stored-drift",lambda t:t["log_bytes"]["stdout"].update(stored=18841)),
      ("truncated",lambda t:t["log_truncated"].update(stdout=True)),
      ("unsynced",lambda t:t["log_synced"].update(stdout=False)),
      ("boolean-seen",lambda t:t["log_bytes"]["stderr"].update(seen=False))):
        changed=copy.deepcopy(multi_state);mutate(changed)
        reject("multipage-terminal-"+name,lambda changed=changed:E.complete_h_authority(
               json.dumps(changed),multi["output_pages_raw"],multi_job))
    pagination_rejections=len(negative)-pagination_start
    need(pagination_rejections==26,"all original actual-multipage corruptions refused")

    # Execute the exact original v1 pagination statements against the same real pages.
    original_reader=bind(ORIGINAL/"read_record.py","b53e28148198516c99a0c5a32334e0c080e9e0fc277e8ad8d998d373124cd48c").decode()
    start=original_reader.index('  positions={"stdout":0,"stderr":0}')
    end=original_reader.index('  s.need(raws["stderr"]==b""',start)
    lines=original_reader[start:end].splitlines(True)
    exact="".join(line[2:]for line in lines)
    scope=dict(s=types.SimpleNamespace(need=need,unpack_tool=E.unpack_raw_tool),a=types.SimpleNamespace(expected_job_id=multi_job),
      outputs=multi["output_pages_raw"],t=multi_state)
    try:exec(compile(exact,"exact-frozen-resource-v1-pagination-statements","exec",dont_inherit=True,optimize=0),scope)
    except AssertionError as error:previous_false_refusal=dict(error_type=type(error).__name__,message=str(error))
    else:raise AssertionError("old v1 actual-multipage false refusal not reproduced")
    return dict(status="PASS_ORIGINAL_ACTUAL18842_TWO_PAGE_AND26_REFUSALS_ONLY",actual_job_id=multi_job,stdout_bytes=18842,stderr_bytes=0,pages=2,refusals=negative,
      previous_v1_false_refusal=previous_false_refusal,whole_v1_source_inverse=True,native_or_Torch_executed=False,
      fixture_native_qualification_transferred=False)
