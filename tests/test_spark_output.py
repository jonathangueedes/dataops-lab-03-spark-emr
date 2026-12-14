from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq


def test_spark_wrote_parquet_to_s3(spark_output_fs):
    files = spark_output_fs.glob("curated/wordcount/*.parquet")
    assert files, "Spark did not write Parquet output"

    tables = []
    for key in files:
        with spark_output_fs.open(key, "rb") as handle:
            tables.append(pq.read_table(handle))

    table = pa.concat_tables(tables)
    assert table.num_rows == 3
    assert set(table.column("word").to_pylist()) == {"hello", "world", "dataops"}
    counts = dict(zip(table.column("word").to_pylist(), table.column("count").to_pylist()))
    assert counts == {"hello": 2, "world": 2, "dataops": 1}
