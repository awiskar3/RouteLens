# API notes

The initial API exposes `GET /health`, `GET /api/v1/meta`, `GET /api/v1/prefixes/search?query=...`, and `GET /api/v1/rpki?prefix=...&asn=...`. Add `live=true` to make a bounded RIPEstat request; if live retrieval fails and demo mode is enabled, the response is explicitly labelled `demo`. RIPEstat documents that Routing Status accepts a prefix, IP, or ASN and returns current origins, first/last seen information, visibility, and related more/less-specific prefixes. RPKI validation returns `valid`, `invalid_asn`, `invalid_length`, or `unknown` for a prefix/ASN pair.
