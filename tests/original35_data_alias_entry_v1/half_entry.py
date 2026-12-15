def wrap_entry(self,original_entry,alias):
    previous=self.previous;old_execute=previous.wrap_entry(original_entry);old=closure(old_execute)
    needed={'accepted_mul','accepted_neg','accepted_addsub','accepted_fe','accepted_div','cloned','self'}
    need(set(old)==needed and old['self'] is previous,'exact unchanged88 predecessor wrapper closure')
    entry=old['cloned'];old_reject=entry.__globals__['reject']
    need(entry.__code__ is original_entry.__code__ and all(old[k]==[] for k in needed if k.startswith('accepted_')),
         'full original239 entry code and fresh five predecessor logs')
    original_raw=Path(original_entry.__code__.co_filename).read_bytes()
    node=next(n for n in ast.parse(original_raw).body if isinstance(n,ast.FunctionDef) and n.name=='entry_controls')
    fragment=b''.join(original_raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    need(sha(fragment)==self.proof['original_entry_sha256'] and len(fragment)==7497,'exact frozen original239 recipe bytes')
    codes=[c for c in previous.wrap_entry.__code__.co_consts if isinstance(c,types.CodeType) and c.co_name=='reject']
    need(len(codes)==1 and old_reject.__code__ is codes[0] and closure(old_reject)['self'] is previous,
         'reuse exact previous arithmetic and rejection dispatcher')
    accepted=[];wire=entry.__globals__['WIRE']
    def reject(driver,label,body,expected,**kwargs):
        if label not in self.rows:return old_reject(driver,label,body,expected,**kwargs)
        need(not kwargs and expected==7 and len(accepted)<6 and label==self.labels[len(accepted)],
             'only the six predeclared exact original requests change outcome')
        row=self.rows[label]
        if row['spec']['kind']=='unary':status,records,details=self.unary(driver,label,body,row,wire)
        else:status,records,details=self.view(driver,label,body,row,wire)
        driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
            expected_status=0,record_count=len(records),predecessor_expected_status=7,
            successor_reference_index=row['index'],successor_reference_sha256=self.reference['report_sha256'],
            original_request_bytes=len(body),original_request_hex=body.hex(),semantic_successor_details=details))
        accepted.append(label);return status
    namespace=dict(entry.__globals__);namespace['reject']=reject
    cloned=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
                              original_entry.__defaults__,original_entry.__closure__)
    cloned.__kwdefaults__=original_entry.__kwdefaults__
    need(cloned.__code__ is original_entry.__code__,'whole original239 code object, no recipe rewritten')
    cloned,accepted_detach=self.typed_detach_successor.prepare_entry(cloned,wire)
    cloned,accepted_alias=alias.prepare_entry(cloned,wire)
    def execute(driver):
        return _alias_half_terminal(driver,cloned,previous,self,old['accepted_mul'],old['accepted_neg'],
            old['accepted_addsub'],old['accepted_fe'],old['accepted_div'],accepted,self.typed_detach_successor,accepted_detach,alias,accepted_alias)
    return execute
