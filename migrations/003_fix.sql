CREATE TABLE IF NOT EXISTS checkpoints(run_id TEXT, shard TEXT, "offset" BIGINT, watermark TEXT, snapshot TEXT, PRIMARY KEY(run_id, shard));
CREATE TABLE IF NOT EXISTS watermarks(dataset_id UUID, column_name TEXT, value TEXT, PRIMARY KEY(dataset_id, column_name));
CREATE TABLE IF NOT EXISTS connection_credentials(connection_id UUID PRIMARY KEY, secret_ref TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lineage_edges(id UUID PRIMARY KEY DEFAULT gen_random_uuid(), src TEXT, dst TEXT, kind TEXT, run_id UUID, meta JSONB);
