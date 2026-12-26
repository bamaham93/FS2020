# Prop sync reference worksheet

Public route: `/resume/aviation/prop-sync/`, linked from Aviation navigation and
both experience pages. This supplemental portfolio worksheet compares recorded
readings; it does not provide maintenance instructions, diagnoses, or
serviceability/airworthiness findings. No readings or aircraft identities are saved.

Source: [RAM manufacturer ICA index](https://www.ramaircraft.com/instructions-for-continued-airworthiness),
Drawing 2548 Revision C, December 18, 2006, Figure 2 on page 10. The original
provided document was checked against the public copy. Applicability and current
manufacturer guidance remain the user's responsibility under FAR 43; no
acknowledgment checkbox is required. RAM also refers MC-1 system work to
McCauley MPC-25/791005 unless otherwise addressed.

The original 1083-byte prototype remains archived as text, never imported or
executed. No blog post is created or published with this feature.

Behavior:
- Both governor variants default to standard (28.8–35.2 Ω), with independent
  dropdowns for the alternate early 404/421C interval (54–64 Ω) or unknown.
  A reading within the other variant's interval produces a yellow mismatch
  flag and never changes the selected part automatically.
- Power-off resistance and power-on DC voltage appear in separate folder-tab
  sections. Decimal arithmetic converts mΩ, Ω, kΩ and MΩ exactly. The supply
  remains nominal 28 V DC, with no fabricated acceptance interval.
- The meter settings modal defaults to 0.5 Ω maximum ground screening and
  1 MΩ minimum open screening. These editable worksheet heuristics are not
  ICA limits, instrument specifications, or proof of isolation. Blank disables
  a finite threshold. Source criteria remain zero ohms and open circuit.
- Green indicates a numeric source match. Yellow covers finite screening
  matches, OL/overrange ambiguity, nominal-only references, variant mismatch,
  and values up to 5% outside numeric interval boundaries. That 5% warning
  band does not extend ICA limits. Red marks larger discrepancies or
  readings outside entered screening settings; colors do not predict function.
- The 1406-1 indicator entry is not applicable. Phase endpoints cannot establish
  a complete sweep; the separately recorded sweep observation remains visible.
- Input/change events trigger debounced, CSRF-protected JSON POSTs to the same
  Django view. The server retains the single Decimal comparison implementation.
  Prior requests are aborted and version-checked; stale results are cleared
  immediately. Invalid input and request failures cannot leave green results.
- The ordinary form POST and visible settings provide a JavaScript-off fallback.

Regression tests cover source intervals, unit precision, defaults, mismatch flags,
color boundaries, optional thresholds, nominal voltage, invalid inputs, phase
caveats, JSON responses and CSRF. Browser validation covers desktop/mobile live
entry, modal edits, recovery, clearing and the server-rendered fallback.
No project dependencies are added.
