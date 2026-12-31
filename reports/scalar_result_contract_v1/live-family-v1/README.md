# Complete Scalar live-family failure and explicit current boundary repair

The first actual live-family run completed all 7,398 Scalar reference rows, 2,304 default transitions, 2,304 mutation/rollback checks and 3,696 protocol refusals inside family 217. Its native process completed 20,508 frames and exited zero. The outer observer exited one when the old R53 boundary `unknown_opcode_61102` expected an unknown-command refusal, although this new Scalar image already registers opcode 61102 and returned the correct exact value 6.

The [complete failure and repair delivery](COMPLETE_FAILURE_AND_REPAIR_DELIVERY.json) preserves all 135 original archive members, 73,769,129 decoded bytes, every original input, the complete native image, raw transport streams and full Owner captures. The complete 5,611,449-byte ZIP is reconstructable from all fifteen parts.

## Independent complete readback

Root independently reconstructed the entire ZIP from Git, checked its complete central/local-header census, then actually read every member from the preserved original ZIP. The [full readback](root-review/ROOT_FULL_READBACK_V2.json) verifies every CRC, SHA256, Git blob hash and EOF; all 20,508 complete request and response frames; the exact original Scalar response parser on every reply; and 41,016 Owner endpoints linked to all 60 complete unique Owner contents. The final original command, successful reply and unchanged Owner bytes are retained in full. This readonly run took 2.038644601 seconds and executed no native image or Torch.

The first root reader incorrectly assumed a length-only outer transport header and refused. Its original source, actual refusal and complete correction are preserved. The corrected reader uses the exact original eight-byte transport magic plus eight-byte length header.

## Explicit current candidate contract

The source repair retains every one of the 39 old commands and all 38 malformed-command expectations. The identical original 61102 command now requires status zero, error zero, value 6 and an empty payload in this explicit new candidate profile. A new 61105 unknown-command refusal is checked at each of the three insertion sites, with no returned records and complete before/after Owner equality. All 25 original Owner refusals in each of the two original family fixtures remain mandatory.

Root verified the entire population extraction, the single partial-observation retention statement, the original public-read frame anchor correction and all six complete v2-to-v3 source edits forward and backward. Original R53 plan and registry files remain unchanged.

The original diagnostic retained 1,500-second inner and 1,800-second outer deadlines and made no aggregate 4 GiB claim. Two subsequent launches refused the unchanged 16 MiB persistent-space precondition before creating a native child. A later run started after space recovery, but the executor reset before its terminal and archive were observed; [that gap](../live-family-v4/EXECUTOR_RESET_GAP.json) remains unknown. The separate formal runtime gate and production admission remain open.
