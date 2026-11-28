# Hospital-ADT-Analytics
An event-driven hospital analytics prototype that ingests synthetic admission, discharge and transfer events from NDJSON micro-batches, validates visit sequences, deduplicates event IDs and normalizes timestamps. SQL data marts calculate active ward census, length of stay and transfer counts, with audit logs and automated CI tests.
