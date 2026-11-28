# Data dictionary

Synthetic admit, discharge and transfer event ingestion from NDJSON micro-batches, visit sequence validation, event deduplication, UTC normalization, census and length-of-stay marts. This is a file-based event simulator, not a Kafka or HL7 v2 integration.

See `sql/schema.sql` for field names, constraints and keys; `sql/marts.sql` defines reporting metrics.

- `batches`: source SHA-256, filename, accepted and rejected counts.
- `raw_records`: original record content, keyed by batch and row position.
- `rejects`: rejected row position and validation error.
