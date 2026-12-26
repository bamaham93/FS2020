# Prop sync reference worksheet

The public portfolio route is `/resume/aviation/prop-sync/`. It links from the
aviation and systems experience pages and the Aviation navigation menu. This is a supplemental measurement
comparison and recording tool, not a maintenance instruction, diagnosis,
airworthiness determination, or approval for return to service. It does not
connect to equipment or store readings or aircraft identities.

Reference source: [RAM's manufacturer ICA index](https://www.ramaircraft.com/instructions-for-continued-airworthiness),
Drawing 2548 Revision C dated December 18, 2006, Figure 2 on page 10.
The public copy was checked against the original document provided by Jacob.
The individual installed configuration and current applicable instructions must
be confirmed independently; RAM refers MC-1 system work to McCauley
MPC-25/791005 unless otherwise addressed.

The original prototype is archived as text, not imported or executed. Its
undefined limits, incomplete checks and overly permissive power/ground
assumptions are not transferred to the reference tool.

Rules:
- Decimal arithmetic converts mΩ, Ω, kΩ, and MΩ into Ω, including interval
  edges. Supply voltage is a nominal reference rather than an invented range.
- Ground and open-circuit criteria are kept distinct from finite numeric
  resistance. Optional user-defined screening thresholds are clearly labeled
  and do not change source values; no default tolerance is inferred. OL is a
  meter indication and not numeric infinity or proof of isolation.
- The 54–64 Ω alternate interval applies to certain early-production 404 and
  421C governors. Each side requires explicit selection of the installed
  variant; unknowns are not classified. No auto-selection from a measurement.
- An indicator circuit not connected on the 1406-1 installation is marked
  not applicable. Phase readings compare individually with the documented
  span; an endpoint comparison is not evidence of a continuous full sweep.
- Unconfirmed installations and unverified source applicability do not receive
  a comparison. Invalid readings do not silently become zero or infinity.

Tests cover the actual Django route, source links, units, interval boundaries,
variant handling, user thresholds, nominal voltage, non-numeric readings,
blank data, unusual instrument indications, and navigation. No new dependencies.
