def body_chain(C,K,out,factory):
    parser=K.load(out/'fe-producer/basis-factory-source.py','_entry3485_original_complete_function_parser')
    raw=[K.read(out/p,w,0o644)[0] for p,w in [
        ('factory-original/source-output/aggregate.hepta',C.FACTORY),('fe-output/source.hepta',C.FE),
        ('argument-output/aggregate.hepta',C.ARGUMENT),('source-output/aggregate.hepta',C.SOURCE)]]
    bodies=[parser.functions(b) for b in raw]
    K.need(list(bodies[0])==list(bodies[1])==list(bodies[2])==list(bodies[3]) and len(bodies[0])==3485,
           'all four complete ordered function inventories')
    changed_fe=[n for n in bodies[0] if bodies[0][n]!=bodies[1][n]]
    manifest=K.parse_json(K.read(out/'fe-producer/candidate.json')[0])
    K.need(set(changed_fe)=={r['function'] for r in manifest['patches']} and len(changed_fe)==8,
           'exact eight whole FE functions')
    K.need([n for n in bodies[1] if bodies[1][n]!=bodies[2][n]]==['command_argument'],
           'exact one original argument function')
    M=K.load(out/'entry-producer/source.py','_entry3485_complete_block_preserving_inverse')
    recovered,entry_inverse=M.inverse(raw[3])
    reproduced,entry_forward=M.transform(raw[2])
    K.need(recovered==raw[2] and reproduced==raw[3],'both complete original eight-header directions')
    changed_headers=[n for n in bodies[2] if bodies[2][n]!=bodies[3][n]]
    K.need(tuple(changed_headers)==M.CHANGED and len(changed_headers)==8,
           'exact eight new formal parameter headers')
    K.need(all(bodies[2][n].split(b'\n',1)[1]==bodies[3][n].split(b'\n',1)[1] for n in bodies[2]),
           'every complete block body, instruction and call remains byte-identical')
    for origin,destination,names in [(bodies[1],bodies[2],['command_argument']),
                                   (bodies[0],bodies[1],list(reversed(changed_fe)))]:
        for name in names:
            K.need(recovered.count(destination[name])==1,'unique whole reverse function')
            recovered=recovered.replace(destination[name],origin[name],1)
    K.need(recovered==raw[0],'entire repaired source inverses to all original factory bytes')
    inherited=factory['complete_factory']['inherited_all193_complete_bodies']
    K.need(len(inherited)==193,'all original Int64 admission callees')
    for row in inherited:
        n=row['name'];K.need(all(bodies[0][n]==b[n] for b in bodies[1:]) and
            K.same(parser.pin(bodies[3][n]),row['pin']),'each inherited complete body unchanged')
    provenance={n:dict(parser.pin(b),callees=sorted(set(x.decode() for x in
        re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',b))),
        factory_unchanged=bodies[0][n]==b) for n,b in bodies[3].items()}
    return dict(whole_final_to_factory_inverse=True,exact_FE_changed_functions=changed_fe,
        exact_argument_changed_functions=['command_argument'],exact_entry_header_changes=changed_headers,
        complete_entry_forward=entry_forward,complete_entry_inverse=entry_inverse,
        all3485_complete_block_bodies_unchanged_by_entry_layer=True,
        all193_original_bodies=inherited,all3485_complete_function_provenance=provenance)
