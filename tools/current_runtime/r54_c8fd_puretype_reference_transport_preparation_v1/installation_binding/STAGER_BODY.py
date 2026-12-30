def stage(qraw,code):
 started=time.monotonic();q=rf_parse(qraw)
 need(type(q)is dict and set(q)=={"schema","ready","controller","root","output","installation_report","expectations_utf8","templates","files","resource"},"exact reference staging request")
 need(q["schema"]=="r54.c8fd.puretype-reference-binding-stage-request.v1"and q["ready"]is True,"actual INSTALL required before control staging")
 need(q["controller"]==pin(code)and q["root"]==STAGE_FIXED["root"]and q["output"]==STAGE_FIXED["output"]and q["resource"]==STAGE_FIXED["resource"],"fixed whole staging controller paths and resources")
 need(type(q["templates"])is dict and set(q["templates"])=={"request","launch"}and all(type(x)is str for x in q["templates"].values())and type(q["expectations_utf8"])is str,"complete original textual inputs")
 rf_row(q["installation_report"],RF_FIXED["report_path"])
 installation_raw=read(q["installation_report"])
 bound=derive(installation_raw,q["installation_report"],q["expectations_utf8"].encode(),q["templates"]["request"].encode(),q["templates"]["launch"].encode())
 expected=rf_parse(q["expectations_utf8"].encode());installed_request=read(expected["request"])
 need(type(q["files"])is list and len(q["files"])==2,"two complete original transport controls")
 originals={};syntax=[]
 for row in q["files"]:
  need(type(row)is dict and set(row)=={"path","bytes","sha256","whole_utf8"}and type(row["whole_utf8"])is str,"whole fixed control row")
  name=Path(row["path"]).name;need(name in STAGE_FIXED["files"]and name not in originals and row["path"]==STAGE_FIXED["root"]+"/"+name,"exact two control names and paths")
  raw=row["whole_utf8"].encode();need(pin(raw)==ident(row)==STAGE_FIXED["files"][name],"whole original transport control bytes")
  ast.parse(raw,filename=name);compile(raw,name,"exec",dont_inherit=True);originals[name]=raw;syntax.append(dict(name=name,**pin(raw)))
 need(set(originals)==set(STAGE_FIXED["files"]),"both complete unchanged controls")
 parent=ordinary(STAGE_FIXED["parent"]);root=ordinary(q["root"]);out=ordinary(q["output"]);installed=ordinary(STAGE_FIXED["contract_root"])
 need(parent.is_dir()and installed.is_dir()and root.parent==out.parent==parent,"existing installed root and exact sibling output parents")
 need(not os.path.lexists(installed/"reference-input"),"reference-input must still be absent")
 need(not os.path.lexists(root)and not os.path.lexists(out),"both new staging roots absent")
 installed_identity=(installed.stat().st_dev,installed.stat().st_ino)
 root.mkdir(mode=0o700);out.mkdir(mode=0o700)
 rows={name:put(root/name,raw)for name,raw in originals.items()}
 evidence={name:put(out/name,raw)for name,raw in bound.items()}
 for name,raw in[("STAGE_CONTROLLER.py",code),("STAGE_REQUEST.ready.json",qraw),("INSTALLATION_REPORT.raw.json",installation_raw)]:evidence[name]=put(out/name,raw)
 for name,raw in originals.items():need(read(rows[name])==raw,"complete original control final reread")
 need(read(q["installation_report"])==installation_raw and read(expected["request"])==installed_request,"complete actual installation inputs final reread")
 need((installed.stat().st_dev,installed.stat().st_ino)==installed_identity and not os.path.lexists(installed/"reference-input"),"same installed root and no reference directory created")
 need(sorted(p.name for p in root.iterdir())==sorted(originals)and sorted(p.name for p in out.iterdir())==sorted(evidence),"exact complete two-control and evidence directories")
 for directory in(root,out):
  for path in directory.iterdir():need(not path.is_symlink()and path.is_file()and path.stat().st_nlink==1,"all staged members are unique regular files")
 report=dict(schema="r54.c8fd.puretype-reference-control-staging-result.v1",status="PASS_TWO_ORIGINAL_CONTROLS_AND_ACTUAL_INSTALL_BINDING_ONLY",controls=rows,syntax=syntax,evidence=evidence,actual_installation_report=q["installation_report"],resource=STAGE_FIXED["resource"],elapsed_seconds=time.monotonic()-started,only_original_transport_controls_staged=True,original_sender_and_receiver_unchanged=True,reference_input_created=False,INSTALL_executed=False,SSH_executed=False,HIA_executed=False,native_executed=False,oracle_executed=False,full_contract_qualification=None)
 report_row=put(out/"REPORT.json",report)
 need(sorted(p.name for p in out.iterdir())==sorted(set(evidence)|{"REPORT.json"}),"final exact evidence membership")
 print(json.dumps(dict(status=report["status"],report=report_row,transport_launch=evidence["LAUNCH.ready.json"],transport_request=evidence["REQUEST.ready.json"],controls=2,reference_input_created=False),sort_keys=True),flush=True)
 return report
def stage_main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded whole staging request")
 stage(raw,sys.orig_argv[-1].encode("utf-8","strict"));signal.alarm(0)
if __name__=="__main__":stage_main()
