-- 7teen ITC Follow-up Portal: Append-Only Privileges & Grants
-- Enforces immutability on audit_logs, proof_records, webhook_events, case_events, template_versions per Section 6.7.

-- 1. Create standard application service_role if not exists
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'service_role') THEN
        CREATE ROLE service_role LOGIN PASSWORD 'service_role_password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END
$$;

GRANT USAGE ON SCHEMA public TO service_role;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO service_role;

-- 2. Revoke UPDATE and DELETE from service_role on append-only tables
REVOKE UPDATE, DELETE ON audit_logs FROM service_role;
REVOKE UPDATE, DELETE ON proof_records FROM service_role;
REVOKE UPDATE, DELETE ON webhook_events FROM service_role;
REVOKE UPDATE, DELETE ON case_events FROM service_role;
REVOKE UPDATE, DELETE ON template_versions FROM service_role;
REVOKE UPDATE, DELETE ON usage_events FROM service_role;

-- 3. Trigger function that rejects any UPDATE or DELETE operation (second layer defense)
CREATE OR REPLACE FUNCTION prevent_modification_or_deletion()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Table % is strictly append-only. UPDATE and DELETE operations are forbidden.', TG_TABLE_NAME;
END;
$$ LANGUAGE plpgsql;

-- 4. Attach trigger to every append-only table
DO $$
DECLARE
    tbl text;
    append_only_tables text[] := ARRAY[
        'audit_logs',
        'proof_records',
        'webhook_events',
        'case_events',
        'template_versions',
        'usage_events'
    ];
BEGIN
    FOREACH tbl IN ARRAY append_only_tables LOOP
        IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = tbl) THEN
            EXECUTE format('DROP TRIGGER IF EXISTS trg_append_only_%I ON %I;', tbl, tbl);
            EXECUTE format('
                CREATE TRIGGER trg_append_only_%I
                BEFORE UPDATE OR DELETE ON %I
                FOR EACH ROW
                EXECUTE FUNCTION prevent_modification_or_deletion();
            ', tbl, tbl);
        END IF;
    END LOOP;
END $$;
