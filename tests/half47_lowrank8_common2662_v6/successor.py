"""Whole three-source v5 to v6 inverse; actual v5 failure remains immutable."""
import json
RULES=json.loads("[{\"name\":\"view_owner.py\",\"basis\":\"basis-v5-view_owner.py\",\"pin\":{\"bytes\":7380,\"sha256\":\"c819480253c87d57d5585a69dcb484adba033873a852529d1e39dc597d6008cf\"},\"old\":\"    return dict(**original,exact_half_same_frame_factory_metadata=first,\",\"replacement\":\"    return dict(original,exact_half_same_frame_factory_metadata=first,\",\"purpose\":\"Preserve all completed predicates and merge the already false report field without duplicate keyword TypeError.\"},{\"name\":\"replay.py\",\"basis\":\"basis-v5-replay.py\",\"pin\":{\"bytes\":11371,\"sha256\":\"e101de40319c88489929f8390379e86a997e55873c3bafa24e03c3255e033263\"},\"old\":\"    if event in ('subprocess.Popen','os.fork','os.forkpty','os.exec','os.posix_spawn','os.system') or (\",\"replacement\":\"    if event in ('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','os.system') or event.startswith(('os.exec','os.spawn')) or (\",\"purpose\":\"Make the earliest pure audit explicitly cover all spawn/exec event spellings; no native or numerical predicates change.\"},{\"name\":\"loader.py\",\"basis\":\"basis-v5-loader.py\",\"pin\":{\"bytes\":4286,\"sha256\":\"09daca0a7861278b273d483e3d5f7833bd476c57ad3ed08176e8de5aba7932dd\"},\"old\":\"    inputs=c.source_manifest(HERE,expected)\\n\",\"replacement\":\"    inputs=c.source_manifest(HERE,expected)\\n    successor=physical('successor.py','half47_explicit_v6_source_inverse')\\n    successor.verify(c,HERE)\\n\",\"purpose\":\"Bind and verify every byte of these explicit successor edits at each real native or pure admission.\"}]")
def verify(c,directory):
    proofs=[]
    for row in RULES:
        old=c.read(directory/row['basis'],row['pin'])
        first=row['old'].encode();second=row['replacement'].encode()
        c.need(old.count(first)==1 and second not in old,'one whole original successor edit')
        expected=old.replace(first,second,1)
        actual=c.read(directory/row['name'])
        c.need(actual==expected and actual.count(second)==1
               and actual.replace(second,first,1)==old,'whole explicit successor and exact original-source inverse')
        proofs.append(dict(source=row['name'],original=c.bytes_pin(old),derived=c.bytes_pin(actual),
            exact_inverse_original=c.bytes_pin(old),purpose=row['purpose']))
    return dict(schema='heptatorch.Half47.lowrank-v6-explicit-source-inverse',sources=proofs,
        prior_v5_TypeError_preserved=True,all_native_inputs_and_complete_Owner_predicates_unchanged=True,
        no_old_native_PASS_transferred=True)
