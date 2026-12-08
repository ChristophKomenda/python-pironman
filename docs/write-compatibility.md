# Write Planning Compatibility

Compare saved write planning reports without contacting
physical devices.

## Usage

Run the write compatibility command with a baseline JSON
report, candidate JSON report and a new output filename.

Example command:

    pironman-write-compatibility baseline.json candidate.json \
        --output comparison.json

The tool validates the complete endpoint inventory,
hardware model, planning profile, risk classification,
recovery status and report counters.

## Outcomes

- unchanged
- improved
- regression
- candidate-blocked
- changed-requires-review
- recovery-requires-review

Exit statuses:

- 0: unchanged or improved
- 1: candidate requires review
- 2: invalid or incompatible input

## Evidence boundaries

All comparisons describe read-only planning eligibility.

They do not prove successful live writes, restoration,
physical actuation or universal hardware compatibility.

Compare reports collected from the same authorized
device, test configuration and toolkit revision.

Version-one planning reports do not establish device
identity, SDK revision or report provenance. These
conditions must be established separately by the operator.

The tool accepts only complete schema-version-one reports
with zero physical writes.

Existing output reports are never overwritten.
