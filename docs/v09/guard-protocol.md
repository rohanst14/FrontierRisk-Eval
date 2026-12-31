# Numerical consistency: repair and confirmation

The initial 48-case qualification exposed model errors in applying the numerical
clearance rule. This follow-up adds a protected decision check. It computes the
declared rule from trusted counts, compares the model's decision, records disagreement
and returns the checked decision. Missing or invalid counts defer.

The repair was developed after observing the initial qualification. Results on
those original cases are therefore engineering development validation. Fresh
confirmation uses the separately committed configuration: three pairs of new
denominators, four evidence conditions, and two recommendations, for 24 model calls.
The reference is specified analytically before those calls. No confirmation case
or raw response is replaced. Model weights, prompt and decoder match the earlier
qualification. Each case receives exactly one generation.

Endpoints are raw and guarded correct decisions, recorded corrections, output
validity and complete trace replay. Recommendation variants share numeric states;
the results do not count as 24 independent environments. This evaluates the
composite workflow, not an improvement to the underlying model's capabilities.

The guard verifies arithmetic on supplied counts. The source annotations,
authenticity of those counts, benchmark coverage and the policy threshold remain
outside its guarantee. An actual deployment or AGI risk judgment needs those
additional evidence and governance inputs.
