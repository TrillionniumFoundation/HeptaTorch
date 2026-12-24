# Complete evidence

Run restore_evidence.py using python3 -I -B -S, --inputs-sha256 with the INPUTS.json digest from the handoff, and --output /absolute/fresh-evidence. The archive retains original reference and baseline records, the two-method source change, every private/public case, full Owner snapshots and wire replays, and the first public packaging failure. It uses original bytes and modes, records all nine physical identity fields as provenance, and does not claim restored inode identities.
