# API notes

The initial API exposes `GET /health` and `GET /api/v1/meta`. All routing responses will carry a `source` field and a `retrieved_at` timestamp. Prefix and ASN paths will use normalized identifiers and return `404` for unknown live objects unless demo mode is explicitly enabled.
