-- 0002_auth_workspaces_audit.down.sql
-- Rollback P01 auth, invitations, secret references, workspace files, events, and audit trail.

DROP INDEX IF EXISTS idx_audit_workspace_created;
DROP TABLE IF EXISTS audit_events;
DROP INDEX IF EXISTS idx_events_workspace_created;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS workspace_files;
DROP TABLE IF EXISTS secret_refs;
DROP INDEX IF EXISTS idx_invitations_workspace;
DROP TABLE IF EXISTS invitations;
DROP INDEX IF EXISTS idx_sessions_user_id;
DROP TABLE IF EXISTS sessions;

ALTER TABLE bots DROP COLUMN IF EXISTS created_by_user_id;
ALTER TABLE users DROP COLUMN IF EXISTS password_hash;

