"""Derive the conservative failed-boundary/reentrancy client revision."""
import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def create(p,b):
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
OBSERVED='''    def _observed(self, operation, *args, **kwargs):
        owner = self._graph_owner()
        if owner is None:
            return operation(self, *args, **kwargs)
        with owner._gate:
            clean = getattr(self, "_graph_inspection_boundary_clean", False)
            token = getattr(self, "_graph_inspection_epoch", 0) + 1
            self._graph_inspection_epoch = token
            self._graph_inspection_boundary_clean = False
            try:
                inspection = False
                if operation is NativeSession.exchange and args:
                    body = args[0]
                    if isinstance(body, (bytes, bytearray, memoryview)):
                        body = bytes(body)
                        args = (body,) + args[1:]
                        inspection = _graph_inspection_preserves_owners(body)
                result = operation(self, *args, **kwargs)
            except BaseException:
                self._graph_inspection_boundary_clean = False
                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                if self.closed:
                    owner._clear_native_graph_owners()
                raise
            if self.closed:
                owner._clear_native_graph_owners()
            elif not owner._closing_graph:
                failures = getattr(self, "_graph_inspection_failures", 0)
                if not (inspection and clean and self._graph_inspection_epoch == token
                        and not owner._syncing_graph_owners):
                    try:
                        owner._sync_native_graph_owners()
                    except BaseException:
                        self._graph_inspection_boundary_clean = False
                        self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                        raise
                self._graph_inspection_boundary_clean = (
                    not self.closed and not owner._closing_graph and not owner._syncing_graph_owners
                    and getattr(self, "_graph_inspection_failures", 0) == failures)
            return result
'''
def main():
 original=(ROOT/'matching_tensor.py').read_bytes()
 assert pin(original)==dict(bytes=196346,sha256='48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8')
 source=original.decode();cl=next(n for n in ast.parse(source).body if isinstance(n,ast.ClassDef)and n.name=='_OwnedGraphNativeSession')
 methods={n.name:ast.get_source_segment(source,n)for n in cl.body if isinstance(n,ast.FunctionDef)}
 request=methods['request'];probe=methods['_graph_probe']
 failure='''                self._graph_inspection_boundary_clean = False
                self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1
                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
'''
 assert request.count('            except BaseException:\n')==1
 new_request=request.replace('            except BaseException:\n','            except BaseException:\n'+failure)
 start='''        self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1
        self._graph_inspection_boundary_clean = False
'''
 failed='''            self._graph_inspection_boundary_clean = False
            self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
'''
 assert probe.count('\n        try:\n')==1 and probe.count('\n        except BaseException:\n')==1 and probe.count('\n            finally:\n')==1
 new_probe=probe.replace('\n        try:\n','\n'+start+'        try:\n',1).replace('\n        except BaseException:\n','\n        except BaseException:\n'+failed,1)
 new_probe=new_probe.replace('\n            finally:\n','\n            finally:\n'+''.join('    '+line+'\n'for line in failed.splitlines()),1)
 new_probe=new_probe.replace('        return bool(rows[0].value)','        self._graph_inspection_boundary_clean = False\n        return bool(rows[0].value)')
 old=(ROOT/'BUILD_GRAPH_INSPECTION_CLIENT.py').read_bytes()
 assert pin(old)==dict(bytes=9296,sha256='633488de1c6bcafb3b3629597c2de64714a2f5160e7e54aad37e8356650ac4f4')
 text=old.decode();steps=[]
 def edit(a,b):
  nonlocal text
  assert text.count(a)==1
  before=text;at=text.index(a);text=text[:at]+b+text[at+len(a):]
  steps.append(dict(before=a,after=b,offset=at,whole_before=pin(before.encode()),whole_after=pin(text.encode())))
 assignment=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='NEW_OBSERVED')
 edit(ast.get_source_segment(text,assignment),'NEW_OBSERVED = '+repr(OBSERVED)+'\nOLD_REQUEST = '+repr(request)+'\nNEW_REQUEST = '+repr(new_request)+'\nOLD_PROBE = '+repr(probe)+'\nNEW_PROBE = '+repr(new_probe))
 edit('{"before": OLD_OBSERVED, "after": NEW_OBSERVED}]','{"before": OLD_OBSERVED, "after": NEW_OBSERVED},\n             {"before": OLD_REQUEST, "after": NEW_REQUEST},\n             {"before": OLD_PROBE, "after": NEW_PROBE}]')
 edit('assert changed_methods == ["_observed"]','assert changed_methods == ["_observed", "request", "_graph_probe"]')
 edit('sorted(set(old_methods) - {"_observed"})','sorted(set(old_methods) - set(changed_methods))')
 edit('create(ROOT / "matching_candidate" / name, raw)','create(ROOT / "matching_candidate_v2" / name, raw)')
 edit('create(ROOT / "MATCHING_CLIENT_CANDIDATE.json", json_bytes(manifest))','create(ROOT / "MATCHING_CLIENT_CANDIDATE.v2.json", json_bytes(manifest))')
 edit('create(ROOT / "WHOLE_TENSOR_INVERSE.json", json_bytes(inverse))','create(ROOT / "WHOLE_TENSOR_INVERSE.v2.json", json_bytes(inverse))')
 candidate=text.encode();ast.parse(candidate);compile(candidate,'BUILD_GRAPH_INSPECTION_CLIENT.v2.py','exec')
 x=candidate
 for e in reversed(steps):
  a,b=e['before'].encode(),e['after'].encode();at=e['offset'];assert pin(x)==e['whole_after']and x[at:at+len(b)]==b
  x=x[:at]+a+x[at+len(b):];assert pin(x)==e['whole_before']
 assert x==old
 inverse=dict(schema='r54.inspection.v2-builder.whole-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(candidate),whole_utf8=candidate.decode()),edits=steps,whole_forward_equal=True,whole_reverse_equal=True)
 create(ROOT/'BUILD_GRAPH_INSPECTION_CLIENT.v2.py',candidate);create(ROOT/'BUILD_V2_WHOLE_INVERSE.json',enc(inverse))
 print(json.dumps({'builder':pin(candidate),'inverse':pin(enc(inverse))},sort_keys=True))
if __name__=='__main__':main()
