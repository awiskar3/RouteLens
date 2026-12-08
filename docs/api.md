# API notes

The initial API exposes `GET /health`, `GET /api/v1/meta`, and `GET /api/v1/prefixes/search?query=...`. Add `live=true` to make a bounded RIPEstat Routing Status request; if live retrieval fails and demo mode is enabled, the response is explicitly labelled `demo`. RIPEstat documents that Routing Status accepts a prefix, IP, or ASN and returns current origins, first/last seen information, visibility, and related more/less-specific prefixes.
