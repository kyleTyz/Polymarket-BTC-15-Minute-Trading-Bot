## 2026-09-06 - Single-pass signal fusion and constant hoisting
**Learning:** In `SignalFusionEngine.fuse_signals`, redundant list comprehensions and generator expressions over signals (`sum(s.confidence...)`, `sum(1 for s in ... if "BULLISH"...)`) along with creating `timedelta(minutes=5)` inside the hot path caused significant per-call CPU overhead (~203µs -> ~49µs).
**Action:** Consolidate signal filtering metadata (directional counts, total confidence, contributions) into a single iteration pass and hoist static `timedelta` objects to module-level constants.
