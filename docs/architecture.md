# Architecture

## Source provenance

Initial design based on:

- Repository: ChristophKomenda/pironman5-homeassistant-container
- Commit: acf44681bbebd797c277ef8ceb47594134d0852a

## Separation of responsibilities

SunFounder REST API
    -> Python Pironman library
    -> Home Assistant HACS / Core integrations

## Initial API scope

- GET /api/v1.0/get-device-info
- GET /api/v1.0/get-data
- GET /api/v1.0/get-config
- GET /api/v1.0/get-ips

## Identity

Persistent device identity is pending upstream review.

The library must not invent a persistent hardware identifier
or require an API field that is not yet available.

## HTTP sessions

The library should accept an externally managed aiohttp
ClientSession and must not close sessions it does not own.

## Security

Local trusted-network communication only.
No cloud dependencies or automatic hardware modifications.
