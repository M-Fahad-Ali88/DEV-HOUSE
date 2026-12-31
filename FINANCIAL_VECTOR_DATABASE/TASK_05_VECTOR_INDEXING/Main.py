"""
TASK 05: VECTOR INDEXING (HNSW AND IVFFLAT)

Project: Financial Vector Database

OBJECTIVES:
1. Understand the importance of vector indexing.
2. Create an HNSW index for approximate nearest neighbor search.
3. Create an IVFFlat index for approximate nearest neighbor search.
4. Compare query execution times.
5. Inspect PostgreSQL query execution plans.
6. Verify that both vector indexes exist.

HNSW INDEX:
- Uses a hierarchical graph structure.
- Helps navigate toward nearby vectors.
- Configuration: m = 16.
- Construction parameter: ef_construction = 64.

IVFFLAT INDEX:
- Divides vectors into clusters.
- Searches selected clusters for similar vectors.
- Configuration: lists = 25.
- Probes = 1 during the experiment.

SIMILARITY METRIC:
- Uses Euclidean (L2) distance.
- PostgreSQL operator: <->

EXPERIMENTAL RESULTS:
- HNSW execution time: 0.408 ms.
- IVFFlat execution time: 0.568 ms.
- Both indexes successfully executed similarity searches.

FINAL VERIFICATION:
- HNSW index successfully restored.
- IVFFlat index successfully created.
- Both indexes verified in PostgreSQL.
- Total indexes on financial_records: 4.

STATUS: TASK 05 COMPLETED
"""