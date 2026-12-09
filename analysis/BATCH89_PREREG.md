# Batch 89: which trades we can really catch, what each rule is worth, and weekend gaps (pre-registered 9 Dec 2026)

Same simulator, account rules, costs, histories and seed as batch 88, honest crypto risk, on the batch 88 lead
**L = crypto x2 + guard + throttle + lock-in + Step 2 at 0.6**. The rules' trades are rebuilt in variants:
`all` (as before), `hold2` (trades held under 2 minutes removed: live, the demo mirror cannot catch them - 2 of 9
signals since 1 Dec were in and out between two checks), and one variant per rule with that rule removed
(`noql` quantlab, `nonb` noiseband, `noatr` atrband, `noexp` expiry). Plus **weekend core at half** (`L + weekend 0.5`:
the core's size x 0.5 on sessions that follow a weekend or holiday, because neither the guard nor the stops can act
while the market is shut), on `all` and on `hold2`.
Decisions fixed in advance (bar as in batches 86-88: half-edge expected $ per attempt higher in BOTH eras AND half-edge
funded % no more than 2 points lower in both):
- `hold2` is information: if L on `hold2` has half-edge expected $ <= 0 in either era, the rules' live value is
  flagged as unproven; otherwise the gap between `all` and `hold2` is what the uncatchable trades were worth.
- A rule is dropped from the prop bot only if L without it beats L on `all` by the bar.
- Weekend half is adopted only if `L + weekend 0.5` beats L by the bar (on `all`).
(This concerns the prop account only; Argon's pre-registered race rules are not touched.)
