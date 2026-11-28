# Hospital ADT Event Pipeline & Patient Flow Analytics

Original compact portfolio starter generated with AI assistance; not a copy of the reference repository. All input is fictional. Not intended for production or clinical decisions.

## Scope
Synthetic admit, discharge and transfer event ingestion from NDJSON micro-batches, visit sequence validation, event deduplication, UTC normalization, census and length-of-stay marts. This is a file-based event simulator, not a Kafka or HL7 v2 integration.

## Architecture
```mermaid
flowchart LR
 A[Source file] --> B[Raw records and SHA256 batch audit] --> C[Validation and row-level quarantine] --> D[SQLite warehouse] --> E[SQL marts and CSV exports]
```

## Quick start
Requires Python 3.10+; no external libraries or cloud credentials.
```bash
python pipeline.py --input data/events.ndjson
python -m unittest discover -s tests -v
```
The sample loads 4 records and quarantines 1 deliberately invalid record. Rerunning the identical file returns `already_loaded`. CSV views are exported to `output/marts/`. Inspect `batches`, `raw_records`, and `rejects` in the local SQLite database. Input changes create new batches; record IDs are used for idempotent updates. Raw records are retained for audit and must never contain real PHI in this demo.

## Engineering decisions
- Transactional batch writes and row savepoints isolate rejected records.
- Raw payloads remain available for troubleshooting; structured tables enforce constraints.
- Tests assert acceptance, quarantine, replay, and an analytical result.
- GitHub Actions runs the local integration tests.

## Next steps
Add scheduling with Airflow, a cloud warehouse, monitoring, role-based access, encryption, larger synthetic datasets and schema-contract checks before considering a production deployment.

## Further reading
Related external reference (separate implementation): https://github.com/rmstopczynski/healthcare-data-engineering-platform
