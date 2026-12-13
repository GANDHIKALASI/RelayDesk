-- 0001_initial.down.sql
-- Rollback core Relaydesk P00 schema.

DROP TABLE IF EXISTS worker_heartbeats;
DROP INDEX IF EXISTS idx_jobs_status_lease;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS runs;
DROP TABLE IF EXISTS bots;
DROP TABLE IF EXISTS memberships;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS workspaces;

