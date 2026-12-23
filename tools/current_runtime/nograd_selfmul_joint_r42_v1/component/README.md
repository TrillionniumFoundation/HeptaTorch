# Native no-grad self-multiplication and retained-state query

This component applies two complete HIA function replacements over the exact 60-file source from `client_ack_joint_r42_v1` at commit `99c0d98aa1ff3086ea01ebbcb7dc1208f152c945`. The 13 Python client modules remain byte-identical. There are 3,966 functions, 42 source units, 32,305 external calls and 463 calls of remaining capacity. Every original owner position, all 934 earlier capacity moves and the subsequent scalar owner move remain fixed. All fourteen source and native limits remain unchanged.

## Reproduce the source transformation

Run `python3 -I -S -B apply.py --basis /absolute/exact60 --output /absolute/new-source60 --report /absolute/new-report.json --inputs-sha256 SHA256_OF_INPUTS_JSON --direction forward`. Use `--direction reverse` on the resulting exact60 directory and a new output/report pair. The report must remain outside the output source directory. The basis may contain exactly the sixty declared files; parent restore reports are verified and staged outside that directory by the outer runner.

The apply command verifies package membership, every input byte and SHA-256, the complete original ABI, all 3,966 function bodies, original declaration prefixes, the exact new import, owner order, the complete manifest inverse, all source limits and dependency DAG. It computes the entire inverse and compares all sixty files byte for byte. The public component has been physically applied in both directions and compared to the actual qualified cold source and the published ACK parent.

## Qualification and retained limitations

On the same 700e image and the final ACK client, the unmodified new no-grad20 and retained-state16 populations pass. The original154 population remains preserved as 150 PASS / 4 FAIL: four old no-grad-refusal assertions differ after this verified admission extension. Two complete derived16 programs replace only that exact admission block, retain every other assertion, and pass all32; their four changed scenarios match an independent actual PyTorch 2.15.0+cpu capture, including output stride, owner, version and raw values. The other original122 scenarios remain unchanged and pass. Original192 and original2130 plus14 protocol controls also pass on the same native and client.

A separate actual Torch20 capture matches all20 values, dtype, shape, mode, leaf state, version, offset and independent ownership checks. Four transpose output-stride differences remain OPEN; this component does not claim full layout parity or full PyTorch parity. All earlier failure images, original refusal failures, source/cold reports, original controls and full reference observations remain retained in the accompanying evidence handoff. This apply command is a source qualification; it does not execute a compiler or inherit any external native qualification.
