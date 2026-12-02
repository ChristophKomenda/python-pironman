# Device identity and capabilities

The library separates model identification from physical
device identity.

## Model identification

Model detection is extracted from the existing HACS
integration at source commit:

acf44681bbebd797c277ef8ceb47594134d0852a

Recognized models:

- Pironman 5
- Pironman 5 Mini
- Pironman 5 Max
- Pironman 5 Pro Max

Model recognition does not establish hardware compatibility.

## Persistent identity

The optional device_uid field is accepted when supplied by
the vendor API.

A model ID, hostname or IP address is not a persistent
hardware identifier.

No synthetic hardware identity is generated.

The library does not independently verify UID uniqueness
or persistence.

Upstream proposal:
<https://github.com/sunfounder/pironman5/pull/130>

## Capabilities

The supports method returns:

- True: explicitly supported
- False: absent from valid peripheral metadata
- None: unavailable or malformed peripheral metadata

Unknown capabilities must not automatically enable controls.

## Backward compatibility

The existing raw REST client remains unchanged.

Typed metadata is available through
async_get_device_metadata.
