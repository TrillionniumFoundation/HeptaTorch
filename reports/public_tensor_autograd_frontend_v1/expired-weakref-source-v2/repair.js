function buildMatmulExpiredWeakrefRepair(I,U){
 const checks=[],edits=[];
 function need(x,m){if(!x)throw Error(m);checks.push(m);}
 const files={...I.complete_before};
 function replace(path,before,after,label){const raw=files[path],offset=raw.indexOf(before);need(offset>=0&&raw.indexOf(before,offset+1)<0,"one exact "+label);const out=raw.slice(0,offset)+after+raw.slice(offset+before.length);need(out.slice(offset,offset+after.length)===after,"complete forward "+label);need(out.slice(0,offset)+before+out.slice(offset+after.length)===raw,"complete inverse "+label);edits.push({path,label,offset,before,after,input:U.identity(raw),output:U.identity(out)});files[path]=out;}
 const T="tools/public_tensor_autograd_frontend_v1/",A="tests/public_tensor_autograd_frontend_v1/";
 const runtime=T+"package/heptatorch/tensors.py",controls=A+"ownership_controls.py",pure=A+"readback.py",readme=T+"README.md";
 replace(runtime,
'            if reference is not None:\n                existing = reference()\n                _need(existing is not None and not existing._closed,\n                      "canonical native91 publication has one live wrapper")\n                self._require_tensor(existing)\n                if value._grad_acquires:\n                    self._balance_grad_acquire_locked(handle)\n                return existing\n',
'            if reference is not None:\n                try:\n                    existing = reference()\n                    _need(existing is not None and not existing._closed,\n                          "canonical native91 publication has one live wrapper")\n                    self._require_tensor(existing)\n                except BaseException as error:\n                    # The cached weakref may expire while native91 is in flight.\n                    # Only the selected getter acquired a new native reference.\n                    if value._grad_acquires:\n                        try:\n                            self._balance_grad_acquire_locked(handle)\n                        except BaseException as cleanup_error:\n                            error.add_note("cached native91 wrapper validation cleanup also failed: "\n                                           + repr(cleanup_error))\n                    raise\n                if value._grad_acquires:\n                    self._balance_grad_acquire_locked(handle)\n                return existing\n',"balance only selected acquisition on cached wrapper validation failure");
 const addition=
'    class ExpiredWeakrefFixture(ExchangeFixture):\n'+
'        def __init__(self, failure):\n'+
'            super().__init__(True, True, gradient_handle, failure)\n'+
'            self._closed, self._pending = False, []\n'+
'            self.expiry = weakref.finalize(self.gradient, api._queue_release,\n'+
'                                          weakref.ref(self), gradient_handle)\n'+
'\n'+
'        def _exchange_locked(self, commands):\n'+
'            records = super()._exchange_locked(commands)\n'+
'            if commands == [(91, root_handle)]:\n'+
'                # This explicit non-native fixture expires the wrapper after\n'+
'                # drain and during the getter exchange. The production GC\n'+
'                # callback queues the old reference; it performs no native I/O.\n'+
'                self.gradient = None\n'+
'                if (self._handles[gradient_handle]() is not None\n'+
'                        or self._pending != [gradient_handle] or self.expiry.alive):\n'+
'                    raise AssertionError("actual weakref expiry and production release queue")\n'+
'            return records\n'+
'\n'+
'    expired_cases = [\n'+
'        ("selected-expired-cached-weakref", None),\n'+
'        ("selected-expired-cached-weakref-balance-error",\n'+
'         OSError("labelled expired-wrapper balance failure")),\n'+
'    ]\n'+
'    primary_message = "HeptaTorch Tensor: canonical native91 publication has one live wrapper"\n'+
'    for name, failure in expired_cases:\n'+
'        fixture = ExpiredWeakrefFixture(failure)\n'+
'        error = None\n'+
'        try:\n'+
'            api.Runtime._grad(fixture, fixture.target)\n'+
'        except BaseException as actual:\n'+
'            error = actual\n'+
'        if type(error) is not RuntimeError or str(error) != primary_message or error is failure:\n'+
'            raise AssertionError("cached-wrapper validation remains the primary exception")\n'+
'        notes = [] if failure is None else [\n'+
'            "cached native91 wrapper validation cleanup also failed: " + repr(failure)]\n'+
'        if getattr(error, "__notes__", []) != notes:\n'+
'            raise AssertionError("entire cleanup exception note on the primary error")\n'+
'        wanted_errors = [] if failure is None else [dict(stage="gradient_acquire_balance",\n'+
'            type=type(failure).__name__, message=str(failure), handle=gradient_handle)]\n'+
'        if fixture._broken is not (failure is not None) or fixture._errors != wanted_errors:\n'+
'            raise AssertionError("uncertain release poisons Runtime and keeps its exact failure")\n'+
'        if (fixture.calls != [[91, root_handle], [41, gradient_handle]]\n'+
'                or fixture.order[:4] != ["check", "drain", "require", "exchange"]):\n'+
'            raise AssertionError("one selected acquire and exactly one balancing attempt")\n'+
'        if (fixture._handles != fixture.original_handles\n'+
'                or fixture._handles[gradient_handle]() is not None\n'+
'                or fixture._pending != [gradient_handle] or fixture.expiry.alive):\n'+
'            raise AssertionError("old wrapper release remains queued without unregistering it")\n'+
'        rows.append(dict(name=name, selected_getter=True, complete_commands=fixture.calls,\n'+
'            balance_only=True, dead_cached_weakref_verified=True,\n'+
'            queued_original_release_preserved=True, balance_attempt_count=1,\n'+
'            original_exception_preserved=True,\n'+
'            complete_primary_error=dict(type=type(error).__name__, message=str(error), notes=notes),\n'+
'            broken_runtime=fixture._broken, complete_errors=fixture._errors, passed=True))\n';
 replace(controls,'    return dict(schema="heptatorch.public.tensor-matmul.non-native-ownership-controls.v1",',addition+'    return dict(schema="heptatorch.public.tensor-matmul.non-native-ownership-controls.v1",',"two extra explicitly non-native real weakref expiry controls");
 replace(pure,'        "selected-release-wrong-value", "selected-release-wrong-payload"]','        "selected-release-wrong-value", "selected-release-wrong-payload",\n        "selected-expired-cached-weakref", "selected-expired-cached-weakref-balance-error"]',"all ten exact non-native case names");
 replace(pure,'"eight explicitly non-native getter fixtures are separate from all native evidence"','"ten explicitly non-native getter fixtures are separate from all native evidence"',"ten-case separate evidence census");
 replace(pure,'    for ordinal, row in enumerate(controls["complete_cases"]):','    for ordinal, row in enumerate(controls["complete_cases"][:8]):',"preserve entire first eight independent expected records");
 const extraPure=
'    for offset, row in enumerate(controls["complete_cases"][8:]):\n'+
'        failed = offset == 1\n'+
'        notes = ["cached native91 wrapper validation cleanup also failed: "\n'+
'                 "OSError(\'labelled expired-wrapper balance failure\')"] if failed else []\n'+
'        errors = [dict(stage="gradient_acquire_balance", type="OSError",\n'+
'            message="labelled expired-wrapper balance failure", handle=gh)] if failed else []\n'+
'        wanted = dict(name=control_names[8 + offset], selected_getter=True,\n'+
'            complete_commands=[[91, rh], [41, gh]], balance_only=True,\n'+
'            dead_cached_weakref_verified=True, queued_original_release_preserved=True,\n'+
'            balance_attempt_count=1, original_exception_preserved=True,\n'+
'            complete_primary_error=dict(type="RuntimeError",\n'+
'                message="HeptaTorch Tensor: canonical native91 publication has one live wrapper",\n'+
'                notes=notes), broken_runtime=failed, complete_errors=errors, passed=True)\n'+
'        c.need(row == wanted, "entire expired-weakref exception, queue and single-balance record")\n';
 replace(pure,'        c.need(row == wanted, "entire bounded non-native control result including exact exception and command")\n','        c.need(row == wanted, "entire bounded non-native control result including exact exception and command")\n'+extraPure,"independent exact two expired weakref outcomes");
 replace(readme,
'Eight additional checks run the actual Python _grad method with an explicitly\nnon-native exchange fixture. They cover canonical reuse, selected reuse, absent\nand first publications, NativeError, I/O failure, and malformed release values\nor payload. They create no Runtime, Session, Owner, HIA process or Torch tensor.\n',
'Ten additional checks run the actual Python _grad method with an explicitly\nnon-native exchange fixture. The original eight cover canonical reuse, selected\nreuse, absent and first publications, NativeError, I/O failure, and malformed\nrelease values or payload. Two further controls expire a real cached weakref\ninside the labelled exchange and call the production GC release-queue callback.\nThey require exactly one balancing attempt, retain the queued old reference,\nand preserve the validation exception if that balance also fails. An uncertain\nbalance poisons the Runtime and is never retried. These controls create no\nRuntime, Session, Owner, HIA process or Torch tensor.\n',"document exact extra control scope and exception policy");
 replace("assembly-generator.js","explicit_non_native_ownership_controls_per_side:8","explicit_non_native_ownership_controls_per_side:10","planned non-native census only");
 replace("assembly-generator.js",'identity:U.identity(files[helper]),cases:8,Runtime_or_Session_constructed:false','identity:U.identity(files[helper]),cases:10,Runtime_or_Session_constructed:false',"contract ten control cases only");
 replace("finite-source-review.js",'"eight real Python method checks explicitly separate non-native fixture evidence"','"ten planned Python method checks explicitly separate non-native fixture evidence"',"source reviewer description without execution claim");
 replace("finite-source-review.js",'"selected-release-wrong-value","selected-release-wrong-payload"])check(controls.includes','"selected-release-wrong-value","selected-release-wrong-payload","selected-expired-cached-weakref","selected-expired-cached-weakref-balance-error"])check(controls.includes',"both additional controls connected to complete pure reader");
 const runtimeEdit=edits.find(e=>e.path===runtime);
 need(edits.filter(e=>e.path===runtime).length===1,"one production runtime block only");
 function body(raw,name){const start=raw.indexOf("    def "+name+"("),end=raw.indexOf("\n    def ",start+10);need(start>=0,"method "+name);return raw.slice(start,end<0?raw.length:end);}
 for(const name of ["_balance_grad_acquire_locked","_exchange_locked","_drain_locked","_release_locked","close","_clear_grad"]){need(body(files[runtime],name)===body(I.complete_before[runtime],name),"original whole method unchanged "+name);}
 const grad=body(files[runtime],"_grad");
 need(grad.indexOf("except BaseException as error:")<grad.indexOf("if value._grad_acquires:",grad.indexOf("except BaseException as error:")),"cleanup conditional on selected provenance");
 need(grad.includes('error.add_note("cached native91 wrapper validation cleanup also failed: "')&&grad.includes("except BaseException as cleanup_error:"),"primary exception notes exact secondary failure");
 need(grad.includes("                    raise\n                if value._grad_acquires:"),"bare reraising original validation exception");
 need(files[controls].startsWith(I.complete_before[controls].slice(0,I.complete_before[controls].indexOf('    return dict(schema='))),"entire existing eight control implementation is unchanged");
 need(files[pure].includes('for ordinal, row in enumerate(controls["complete_cases"][:8]):')&&files[pure].includes('for offset, row in enumerate(controls["complete_cases"][8:]):'),"old eight and exact two independent output checks separate");
 for(const [path,raw]of Object.entries(files)){let forward=I.complete_before[path];for(const e of edits.filter(e=>e.path===path)){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"coordinate forward "+e.label);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}need(forward===raw,"entire forward "+path);for(const e of edits.filter(e=>e.path===path).reverse()){need(forward.slice(e.offset,e.offset+e.after.length)===e.after,"coordinate inverse "+e.label);forward=forward.slice(0,e.offset)+e.before+forward.slice(e.offset+e.after.length);}need(forward===I.complete_before[path],"entire inverse "+path);}
 return{schema:"heptatorch.public-tensor-matmul.expired-weakref-repair.v2",status:"PASS_COMPLETE_SOURCE_REPAIR_AND_REVERSE_ONLY",original_candidate_ready:I.original_candidate_ready,complete_files:files,complete_edits:edits,checks,check_count:checks.length,complete_Runtime_followup_edit:{label:runtimeEdit.label,offset:runtimeEdit.offset,before:runtimeEdit.before,after:runtimeEdit.after},controls_planned:10,original_controls_retained:8,additional_controls:2,native_fixture_cases_unchanged:32,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,actual_leak_observed:false,original_draft_preserved:true};
}