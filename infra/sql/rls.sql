-- 7teen ITC Follow-up Portal: Row Level Security Configuration
-- Enforces tenant isolation (Section 6.7 of MASTER.md) across all tenant-scoped tables.

-- Function to safely extract session company_id as UUID
CREATE OR REPLACE FUNCTION current_company_id() RETURNS UUID AS $$
BEGIN
    RETURN NULLIF(current_setting('app.current_company_id', true), '')::UUID;
EXCEPTION
    WHEN OTHERS THEN
        RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE;

-- Macro / helper pattern for enabling and applying RLS policy
DO $$
DECLARE
    tbl text;
    direct_tenant_tables text[] := ARRAY[
        'companies',
        'memberships',
        'invites',
        'impersonation_sessions',
        'vendors',
        'uploads',
        'mapping_presets',
        'books_invoices',
        'gstr2b_invoices',
        'recon_runs',
        'recon_decisions',
        'cases',
        'campaigns',
        'tasks',
        'messages',
        'calls',
        'extractions',
        'templates',
        'holidays',
        'proof_records',
        'notification_rules',
        'notifications',
        'usage_events',
        'audit_logs'
    ];
BEGIN
    -- 1. Direct tenant tables with company_id column
    FOREACH tbl IN ARRAY direct_tenant_tables LOOP
        IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = tbl) THEN
            EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY;', tbl);
            EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY;', tbl);
            EXECUTE format('DROP POLICY IF EXISTS tenant_isolation_policy ON %I;', tbl);
            
            -- Special case for companies table: id is the company_id
            IF tbl = 'companies' THEN
                EXECUTE format('
                    CREATE POLICY tenant_isolation_policy ON %I
                    FOR ALL
                    USING (id = current_company_id())
                    WITH CHECK (id = current_company_id());
                ', tbl);
            ELSE
                EXECUTE format('
                    CREATE POLICY tenant_isolation_policy ON %I
                    FOR ALL
                    USING (company_id = current_company_id())
                    WITH CHECK (company_id = current_company_id());
                ', tbl);
            END IF;
        END IF;
    END LOOP;

    -- 2. Child tables without direct company_id column (isolated via parent join)
    -- vendor_contacts
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'vendor_contacts') THEN
        ALTER TABLE vendor_contacts ENABLE ROW LEVEL SECURITY;
        ALTER TABLE vendor_contacts FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON vendor_contacts;
        CREATE POLICY tenant_isolation_policy ON vendor_contacts
        FOR ALL
        USING (EXISTS (SELECT 1 FROM vendors v WHERE v.id = vendor_contacts.vendor_id AND v.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM vendors v WHERE v.id = vendor_contacts.vendor_id AND v.company_id = current_company_id()));
    END IF;

    -- contact_consents
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'contact_consents') THEN
        ALTER TABLE contact_consents ENABLE ROW LEVEL SECURITY;
        ALTER TABLE contact_consents FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON contact_consents;
        CREATE POLICY tenant_isolation_policy ON contact_consents
        FOR ALL
        USING (EXISTS (
            SELECT 1 FROM vendor_contacts vc
            JOIN vendors v ON v.id = vc.vendor_id
            WHERE vc.id = contact_consents.contact_id AND v.company_id = current_company_id()
        ))
        WITH CHECK (EXISTS (
            SELECT 1 FROM vendor_contacts vc
            JOIN vendors v ON v.id = vc.vendor_id
            WHERE vc.id = contact_consents.contact_id AND v.company_id = current_company_id()
        ));
    END IF;

    -- recon_results
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'recon_results') THEN
        ALTER TABLE recon_results ENABLE ROW LEVEL SECURITY;
        ALTER TABLE recon_results FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON recon_results;
        CREATE POLICY tenant_isolation_policy ON recon_results
        FOR ALL
        USING (EXISTS (SELECT 1 FROM recon_runs r WHERE r.id = recon_results.run_id AND r.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM recon_runs r WHERE r.id = recon_results.run_id AND r.company_id = current_company_id()));
    END IF;

    -- case_lines
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'case_lines') THEN
        ALTER TABLE case_lines ENABLE ROW LEVEL SECURITY;
        ALTER TABLE case_lines FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON case_lines;
        CREATE POLICY tenant_isolation_policy ON case_lines
        FOR ALL
        USING (EXISTS (SELECT 1 FROM cases c WHERE c.id = case_lines.case_id AND c.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM cases c WHERE c.id = case_lines.case_id AND c.company_id = current_company_id()));
    END IF;

    -- case_events
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'case_events') THEN
        ALTER TABLE case_events ENABLE ROW LEVEL SECURITY;
        ALTER TABLE case_events FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON case_events;
        CREATE POLICY tenant_isolation_policy ON case_events
        FOR ALL
        USING (EXISTS (SELECT 1 FROM cases c WHERE c.id = case_events.case_id AND c.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM cases c WHERE c.id = case_events.case_id AND c.company_id = current_company_id()));
    END IF;

    -- message_attachments
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'message_attachments') THEN
        ALTER TABLE message_attachments ENABLE ROW LEVEL SECURITY;
        ALTER TABLE message_attachments FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON message_attachments;
        CREATE POLICY tenant_isolation_policy ON message_attachments
        FOR ALL
        USING (EXISTS (SELECT 1 FROM messages m WHERE m.id = message_attachments.message_id AND m.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM messages m WHERE m.id = message_attachments.message_id AND m.company_id = current_company_id()));
    END IF;

    -- promises
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'promises') THEN
        ALTER TABLE promises ENABLE ROW LEVEL SECURITY;
        ALTER TABLE promises FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON promises;
        CREATE POLICY tenant_isolation_policy ON promises
        FOR ALL
        USING (EXISTS (SELECT 1 FROM cases c WHERE c.id = promises.case_id AND c.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM cases c WHERE c.id = promises.case_id AND c.company_id = current_company_id()));
    END IF;

    -- template_versions
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'template_versions') THEN
        ALTER TABLE template_versions ENABLE ROW LEVEL SECURITY;
        ALTER TABLE template_versions FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON template_versions;
        CREATE POLICY tenant_isolation_policy ON template_versions
        FOR ALL
        USING (EXISTS (SELECT 1 FROM templates t WHERE t.id = template_versions.template_id AND t.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM templates t WHERE t.id = template_versions.template_id AND t.company_id = current_company_id()));
    END IF;

    -- evidence_packs
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'evidence_packs') THEN
        ALTER TABLE evidence_packs ENABLE ROW LEVEL SECURITY;
        ALTER TABLE evidence_packs FORCE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_policy ON evidence_packs;
        CREATE POLICY tenant_isolation_policy ON evidence_packs
        FOR ALL
        USING (EXISTS (SELECT 1 FROM cases c WHERE c.id = evidence_packs.case_id AND c.company_id = current_company_id()))
        WITH CHECK (EXISTS (SELECT 1 FROM cases c WHERE c.id = evidence_packs.case_id AND c.company_id = current_company_id()));
    END IF;

END $$;
