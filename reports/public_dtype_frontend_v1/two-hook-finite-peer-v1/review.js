function reviewDtypeDualHookInterfaces(c,U){
 "use strict";
 const checks=[];
 function check(label,ok,details){checks.push({label,pass:ok===true,...(details===undefined?{}:{details})});if(ok!==true)throw Error("dtype dual-hook finite peer: "+label);}
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const has=(s,t)=>s.includes(t),unique=(s,t)=>s.split(t).length===2;
 function definition(raw,name){
  const starts=[...raw.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)(?:\(|:)/gm)];
  const i=starts.findIndex(x=>x[1]===name);
  if(i<0)throw Error("Missing complete definition "+name);
  return raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length);
 }
 check("source-only capsule; original assertions and execution unchanged",c.source_only===true&&c.CPython_controls_executed_here===false&&c.HIA_executed_here===false&&c.original_assertions_modified===false);
 const bound={};
 for(const key of ["actual_stderr","actual_stderr_transport_receipt","complete_old_route","complete_new_route","complete_old_check","complete_new_check","complete_original_argument_capture","complete_original_object_capture","complete_original_bridge"]){
  check("complete whole source "+key,same(U.identity(c[key].raw),c[key]));
  bound[key]={blob:c[key].blob,bytes:c[key].bytes,sha256:c[key].sha256};
 }
 const old=c.complete_old_route.raw,now=c.complete_new_route.raw,e=c.route_edit;
 check("the sole route edit has exact original and current whole identities",same(U.identity(old),e.original_identity)&&same(U.identity(now),e.current_identity));
 check("one full old route body at exact offset",unique(old,e.before)&&old.indexOf(e.before)===e.offset);
 check("whole positive route derivation",old.slice(0,e.offset)+e.after+old.slice(e.offset+e.before.length)===now);
 check("whole global route inverse",unique(now,e.after)&&now.replace(e.after,e.before)===old);
 check("whole positional route inverse",now.slice(0,e.offset)+e.before+now.slice(e.offset+e.after.length)===old);
 const argument=definition(c.complete_original_argument_capture.raw,"load"),object=definition(c.complete_original_object_capture.raw,"module");
 check("argument observer exact loader order",argument.startsWith("def load(path,name,raw):\n"));
 check("object observer exact loader order",object.startsWith("def module(path, raw, name):\n"));
 check("actual argument observer calls original bridge with name second and bytes third",has(c.complete_original_argument_capture.raw,'bridge = load(BRIDGE,"public_dtype_transitional_bridge",bridge_raw)'));
 check("actual object observer calls original bridge with bytes second and name third",has(c.complete_original_object_capture.raw,'bridge = module(ROOT / bridge_path, sources[bridge_path], "hia_dtype_object_bridge")'));
 check("argument original compiles exact supplied source and filename",has(argument,'exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)'));
 check("object original compiles exact supplied source and filename",has(object,'exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)'));
 const route=definition(now,"route_observer");
 check("two exact supported hooks only",has(route,'need(kind in ("arguments", "objects"), "one exact original observer hook")')&&has(route,'name, hook = ("capture", "load") if kind == "arguments" else ("object_capture", "module")'));
 check("raw and name selected according to actual hook",unique(route,'raw, module_name = (third, second) if hook == "load" else (second, third)'));
 check("original positional call forwarded unchanged",unique(route,"loaded = original_load(path, second, third)"));
 check("bridge selection uses complete resolved original path",has(route,'original_bridge_path = Path(legacy_root).resolve(strict=True) / "tools/public_dtype_object_v1/bridge.py"')&&has(route,'is_bridge = Path(path).resolve(strict=True) == original_bridge_path'));
 check("bridge raw must be immutable bytes and name exact str",has(route,"need(type(raw) is bytes and type(module_name) is str,"));
 const beforeCall=route.slice(0,route.indexOf("loaded = original_load(path, second, third)"));
 const afterCall=route.slice(route.indexOf("loaded = original_load(path, second, third)"));
 check("whole physical bytes and catalogue digest checked before original compile",has(beforeCall,'need(Path(path).read_bytes() == raw\n                 and identity(raw) == public._catalogue()[0]["sources"]["tools/public_dtype_object_v1/bridge.py"],'));
 check("whole physical bytes checked after original compile",has(afterCall,'need(Path(path).read_bytes() == raw, "the complete compiled bridge bytes remain unchanged")'));
 check("only exact bridge wrapped; other original modules returned unchanged",has(afterCall,"if is_bridge:")&&has(afterCall,"return ReceivingBridge(loaded, public, runtime, calls)\n        return loaded"));
 check("no raw encoding, decoding or line translation in routing function",!/\.(?:encode|decode|replace)\(/.test(route));
 check("original observer run code filename and entire file remain checked",has(route,"observer.run.__code__.co_filename")&&has(route,"Path(observer.__file__).read_bytes() == original_raw"));
 const receiving=definition(now,"ReceivingBridge"),previousReceiving=definition(old,"ReceivingBridge");
 check("entire existing ReceivingBridge class unchanged",receiving===previousReceiving);
 const init=receiving.slice(receiving.indexOf("    def __init__"),receiving.indexOf("    def __getattr__"));
 check("constructing bridge wrapper does not load a native owner",!has(init,"load_dtype")&&!has(init,".load(")&&has(init,"self._original = original_bridge"));
 check("entire direct source loader unchanged",definition(old,"module")===definition(now,"module"));
 check("entire original source admission helper unchanged",definition(old,"original")===definition(now,"original"));
 check("entire reader derivation unchanged",definition(old,"derived_reader")===definition(now,"derived_reader"));
 let stage=c.complete_old_check.raw;
 for(let i=0;i<c.check_edits.length;i++){
  const x=c.check_edits[i];
  check("check source edit "+i+" exact whole before and offset",same(U.identity(stage),x.stage_before)&&unique(stage,x.before)&&stage.indexOf(x.before)===x.offset);
  const next=stage.slice(0,x.offset)+x.after+stage.slice(x.offset+x.before.length);
  check("check source edit "+i+" current identity",same(U.identity(next),x.stage_after));
  check("check source edit "+i+" full global and positional inverse",unique(next,x.after)&&next.replace(x.after,x.before)===stage&&next.slice(0,x.offset)+x.before+next.slice(x.offset+x.after.length)===stage);
  stage=next;
 }
 check("complete current checker equals all three exact edits",stage===c.complete_new_check.raw&&c.check_edits.length===3);
 const ctrl=definition(stage,"check_original_loader_routes");
 check("source controls iterate exact two actual signatures",has(ctrl,'(("arguments", "load", "capture"), ("objects", "module", "object_capture"))')&&has(ctrl,'return (path, name, raw) if kind == "arguments" else (path, raw, name)'));
 check("both positive routes compile actual complete bridge with original hooks",has(ctrl,"received = receive(*request(bridge_path, bridge_raw))")&&has(ctrl,"marshal.dumps(received._original.load.__code__) == marshal.dumps(direct.load.__code__)"));
 check("both passthrough routes compare complete run code",has(ctrl,"not isinstance(other, route.ReceivingBridge)")&&has(ctrl,"marshal.dumps(other.run.__code__) == marshal.dumps(observer.run.__code__)"));
 for(const label of ["decoded-text","mutable-bytearray","swapped-source-and-name","truncated-source","same-length-changed-source","CRLF-translated-source"])check("finite refusal source present "+label,has(ctrl,'("'+label+'"'));
 check("wrong catalogue keeps full expected row but changes one digest character",has(ctrl,'wrong = dict(expected)')&&has(ctrl,'wrong["sha256"] = ("0" if expected["sha256"][0] != "0" else "1") + expected["sha256"][1:]'));
 check("wrong catalogue checked as separate exact refusal",has(ctrl,'case="wrong-catalogue-whole-digest"')&&has(ctrl,'str(error) == "public dtype route: only the exact original bridge dependency is routed"'));
 check("unrelated pickle is rejected before selecting observer",has(ctrl,'route.route_observer(legacy, "pickle", SourceCatalogue(), legacy, [])')&&has(ctrl,'str(error) == "public dtype route: one exact original observer hook"'));
 check("controls assert complete files and zero native calls afterward",has(ctrl,"bridge_path.read_bytes() == bridge_raw and other_path.read_bytes() == other_raw and calls == []"));
 check("control fake load_dtype deliberately refuses any native owner creation",has(ctrl,'raise AssertionError("source routing controls must not load a native dtype owner")'));
 check("declared controls source counts are two positive, two passthrough, fifteen negative",has(ctrl,"complete_positive_routes=2, complete_non_bridge_routes=2, complete_negative_routes=15,"));
 check("current checker invokes controls and stores complete result",has(stage,'routing_controls = check_original_loader_routes(route, legacy, contract["original_files"])')&&has(stage,"complete_original_loader_routing_controls=routing_controls,"));
 check("original isolated CPython3.12 source boundary retained",has(stage,"sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode")&&has(stage,'sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)'));
 check("real original stderr identifies object-call third-argument string hashing",has(c.actual_stderr.raw,'bridge = module(ROOT / bridge_path, sources[bridge_path], "hia_dtype_object_bridge")')&&has(c.actual_stderr.raw,"TypeError: Strings must be encoded before hashing"));
 return {
  schema:"heptatorch.public-dtype-frontend.two-hook.finite-independent-source-peer.v1",
  status:"PASS_FINITE_TWO_ORIGINAL_HOOK_SOURCE_INTERFACES_ONLY",
  check_count:checks.length,complete_checks:checks,complete_source_bindings:bound,
  original_argument_loader_body:argument,original_object_loader_body:object,
  reviewed_route_body:route,
  reasoning:{
   actual_failure:"The unchanged object observer supplies bytes second and the module name third. The old uniform adapter treated its third argument as raw bytes and reached hashlib.sha256 with a string.",
   exact_correction:"Select raw/name by the fixed original hook while forwarding all three original positional arguments unchanged. On the bridge path only, require exact bytes/string types, full physical raw bytes and the independent catalogue identity before compiling; re-read the same complete raw bytes afterward.",
   preserved_behavior:"All other complete route code, the whole ReceivingBridge class and the original observer sources remain byte-identical outside the declared route function replacement. No string encoding, newline normalization, original object or pickle rewrite is used.",
   control_scope:"The source checker will compile both actual original bridge hooks and verify two passthrough modules; its fourteen bridge negative routes and one unrelated-kind rejection are present. This peer did not execute those CPython controls."
  },
  CPython_executed_here:false,native_executed_here:false,Torch_executed_here:false,
  original_observer_run_executed_here:false,
  whole_original_archives_read_here:false,
  production_modified_here:false,qualification:"SOURCE_INTERFACES_ONLY"
 };
}