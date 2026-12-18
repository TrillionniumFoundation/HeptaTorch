"""Compose the retained nested reader and the fixed dense capability explicitly."""
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError("complete cache integration: "+message)

def make_context(Base,original_arguments,Dense,dense_paths,dense_bases,dense_deriver,dense_parser,dense_cache):
    class ColdDispatch:
        def __init__(self,capability):
            self.capability=capability
        def execute(self,raw,path,namespace,role=None,compile_defaults=False):
            path=Path(path);observed=self.capability.role(path)
            if observed in ("support-original","support-e891","support-factory","support-noalias",
                            "dense-partition","dense-parser"):
                return self.capability.execute(raw,path,namespace,observed,compile_defaults)
            need(role is None and namespace.get("__file__")==str(path),
                 "original cold load retains its original private module")
            event=dict(path=str(path),source=Dense.pin(raw),compile_filename=str(path),
                original_compile_defaults=bool(compile_defaults),execution_attempted=True,
                execution_returned_normally=False)
            self.capability.cold_passthrough.append(event)
            code=(compile(raw,str(path),"exec") if compile_defaults else
                  compile(raw,str(path),"exec",dont_inherit=True,optimize=0))
            exec(code,namespace)
            event["execution_returned_normally"]=True

    class DenseExecution(Dense.Capability):
        def execute_custody(self,raw,candidate,filename,namespace):
            path=self.paths["cold-custody"]
            need(raw==self.bases["cold-custody"] and candidate==self.candidates["cold-custody"],
                 "complete original and derived cold custody")
            need(namespace.get("__file__")==str(path) and namespace.get("__name__") not in (None,"__main__"),
                 "original private custody module")
            need(filename==str(path)+":explicit-immutable-pin-reuse-v1",
                 "unchanged prior custody compile filename")
            need("_explicit_dense_loader" not in namespace,"new explicit private capability")
            namespace["_explicit_dense_loader"]=ColdDispatch(self)
            self.counts["cold-custody"]+=1
            event=dict(role="cold-custody",path=str(path),original_source=Dense.pin(raw),
                executed_source=Dense.pin(candidate),compile_filename=filename,
                original_compile_defaults=False,execution_attempted=True,execution_returned_normally=False)
            self.events.append(event)
            exec(compile(candidate,filename,"exec",dont_inherit=True,optimize=0),namespace)
            event["execution_returned_normally"]=True

    class CompleteContext(Base):
        def __init__(self):
            super().__init__(*original_arguments)
            self.dense=DenseExecution(dense_paths,dense_bases,dense_deriver,dense_parser,dense_cache,
                                      fallback_execute=self.execute)
            self.dense.cold_passthrough=[]
            self.previous_shared_candidates={}
            self.previous_shared_proofs={}
            self.shared_loader_inverses={}
            for role in ("parent-custody","parent-common"):
                need(self.paths[role]==self.dense.paths[role] and self.bases[role]==self.dense.bases[role],
                     "same complete original shared loader role")
                self.previous_shared_candidates[role]=self.candidates[role]
                self.previous_shared_proofs[role]=self.proofs[role]
                old=self.candidates[role];new=self.dense.candidates[role]
                old_name=b"_explicit_nested_reader";new_name=b"_explicit_dense_loader"
                need(old.count(old_name)==new.count(new_name)==1
                     and old.replace(old_name,new_name)==new and new.replace(new_name,old_name)==old,
                     "entire retained nested loader inverse through one capability name")
                self.shared_loader_inverses[role]=dict(retained=Dense.pin(old),candidate=Dense.pin(new),
                    offset=old.index(old_name),before=old_name.decode(),after=new_name.decode(),
                    whole_original_nested_source_restored=True)
                self.candidates[role]=new
                self.proofs[role]=self.dense.proofs[role]

        def execute(self,raw,path,namespace,role=None,compile_defaults=False):
            path=Path(path);observed=self.role(path)
            if role is not None:need(role==observed,"fixed nested role remains exact")
            dense_role=self.dense.role(path)
            if dense_role is None:
                return super().execute(raw,path,namespace,role,compile_defaults)
            if observed is not None:
                need(observed in ("parent-custody","parent-common")
                     and raw==self.bases[observed] and namespace.get("__file__")==str(path),
                     "only the two declared nested loader replacements")
                self.counts[observed]+=1
                self.events.append(dict(role=observed,path=str(path),compile_filename=str(path),
                    original_compile_defaults=bool(compile_defaults)))
            return self.dense.execute(raw,path,namespace,dense_role,compile_defaults)

        def wrap_outputs(self,original):
            nested=super().wrap_outputs(original)
            return self.dense.wrap_outputs(nested)

        def report(self,require_complete=False):
            result=super().report(require_complete)
            required=tuple(self.dense.paths) if require_complete else ()
            result["complete_dense_source_execution"]=self.dense.report(required)
            result["retained_nested_shared_derivations"]=self.previous_shared_proofs
            result["complete_nested_shared_loader_inverses"]=self.shared_loader_inverses
            result["shared_loader_sources_explicitly_superseded"]=["parent-custody","parent-common"]
            result["same_original_disk_sources_retained"]=True
            result["complete_cold_original_passthrough"]=list(self.dense.cold_passthrough)
            return result

    return CompleteContext()

def make_adapter(Base,context,A,P,G):
    class CompleteAdapter(Base):
        def custody(self,raw):
            need(raw==context.dense.bases["cold-custody"],"entire original cold custody")
            candidate=context.dense.candidates["cold-custody"]
            proof=context.dense.proofs["cold-custody"]
            self.custody_proofs.append(proof)
            return candidate,proof

        def execute_custody(self,raw,candidate,filename,namespace):
            return context.dense.execute_custody(raw,candidate,filename,namespace)

        def derive_binding(self,raw):
            intermediate,prior=super().derive_binding(raw)
            before=b'    exec(compile(executed_custody, str(path) + ":explicit-immutable-pin-reuse-v1", "exec", dont_inherit=True, optimize=0), K.__dict__)\n'
            after=b'    _explicit_fixed_read_derivations.execute_custody(raw, executed_custody, str(path) + ":explicit-immutable-pin-reuse-v1", K.__dict__)\n'
            need(intermediate.count(before)==1,"one explicit original custody execution boundary")
            offset=intermediate.index(before)
            candidate=intermediate[:offset]+after+intermediate[offset+len(before):]
            restored=candidate[:offset]+before+candidate[offset+len(after):]
            need(restored==intermediate,"entire retained adapter source restored")
            old,new=G.source_functions(intermediate),G.source_functions(candidate)
            need(list(old)==list(new) and [n for n in old if old[n]!=new[n]]==["custody"],
                 "only the declared custody execution boundary changes")
            proof=dict(schema="heptatorch.noalias3485.complete-cache-binding-inverse.v1",
                status="PASS_EXPLICIT_COMPLETE_SOURCE_INVERSE_ONLY",basis=A.pin(raw),
                candidate=A.pin(candidate),retained_complete_adapter_derivation=prior,
                retained_intermediate=A.pin(intermediate),complete_intermediate_inverse=A.pin(restored),
                edits=[dict(offset=offset,before=before.decode(),after=after.decode())],
                changed_functions_from_intermediate=["custody"],
                original_files_modified=False,all_original_reader_predicates_retained=True,
                all_original_result_fields_retained=True,audit_hooks_removed=False,
                physical_reads_skipped=False,compiler_executed=False,native_executed=False,Torch_executed=False)
            return candidate,proof
    return CompleteAdapter(P,G)
