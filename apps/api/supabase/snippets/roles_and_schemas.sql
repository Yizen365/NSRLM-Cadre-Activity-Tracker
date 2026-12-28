CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA extensions;


CREATE SCHEMA IF NOT EXISTS nsrlm;
COMMENT ON SCHEMA nsrlm IS 'NSRLM Cadre Activity Tracker. Not exposed through the Supabase Data API.';

REVOKE ALL ON SCHEMA nsrlm FROM PUBLIC;

-- Supabase API roles must never reach this schema, even if someone later adds
-- it to the exposed schemas by mistake.
DO $$
DECLARE
    r text;
BEGIN
    FOREACH r IN ARRAY ARRAY['anon', 'authenticated'] LOOP
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
            EXECUTE format('REVOKE ALL ON SCHEMA nsrlm FROM %I', r);
        END IF;
    END LOOP;
END
$$;

-- Functions are not executable by PUBLIC by default; 16_privileges.sql grants EXECUTE to the NSRLM roles explicitly.
ALTER DEFAULT PRIVILEGES IN SCHEMA nsrlm REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA nsrlm REVOKE ALL ON TABLES FROM PUBLIC;