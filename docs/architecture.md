# Architecture and decisions

## Boundary

The frontend never calls RIPE directly. FastAPI owns validation, caching, provenance, retries, and the demo fallback. This keeps external-service behavior consistent and prevents client-side secrets.

## Proposed relational schema

`users` owns `sessions`, `watchlists`, and `investigations`. `prefixes` and `autonomous_systems` are shared reference entities. `bgp_events` stores immutable observations with `collector`, `peer_asn`, optional `origin_asn`, `as_path`, and provenance. `routing_observations` stores time-window summaries. `incidents` reference a prefix and retain evidence JSON plus status/severity. `incident_notes` are user-owned notes. `watchlist_items` connect a watchlist to either a prefix or ASN. `investigation_steps` and `evidence_records` preserve an auditable AI tool-calling trail.

Indexes: normalized prefix, ASN number, event timestamp, event prefix, incident status/severity, and per-user watchlist ownership. Foreign keys use restrictive deletes for shared routing facts and cascading deletes for user-owned records.

## Risks and controls

- RIPE service outage: bounded timeout, cached response, explicit demo fallback.
- RIS stream growth: filters, bounded queue, reconnect backoff, deduplication.
- False positives: evidence-first wording and persisted evidence for every incident.
- AI hallucination: backend-only tools, structured outputs, and citations to evidence records.
- Account security: Argon2 password hashing, HTTP-only session cookies, API authorization.
