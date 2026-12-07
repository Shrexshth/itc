/**
 * Auto-generated OpenAPI TypeScript definitions.
 * Generated via 'npm run generate:api'.
 */

export interface paths {
    "/healthz": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Healthz */
        get: operations["healthz_healthz_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/readyz": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Readyz */
        get: operations["readyz_readyz_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/login": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Login */
        post: operations["login_api_v1_auth_login_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/refresh": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Refresh Token Endpoint */
        post: operations["refresh_token_endpoint_api_v1_auth_refresh_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/totp/setup": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Setup Totp */
        post: operations["setup_totp_api_v1_auth_totp_setup_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/totp/verify": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Verify Totp Endpoint */
        post: operations["verify_totp_endpoint_api_v1_auth_totp_verify_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/forgot-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Forgot Password */
        post: operations["forgot_password_api_v1_auth_forgot_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/reset-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Reset Password */
        post: operations["reset_password_api_v1_auth_reset_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/me": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Current User Profile */
        get: operations["get_current_user_profile_api_v1_me_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/companies": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List User Companies
         * @description List all companies the authenticated user belongs to (Case A04).
         */
        get: operations["list_user_companies_api_v1_companies_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/companies/{company_id}/switch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Switch Active Company
         * @description Switch the user's active company and receive an updated JWT token (Case A04).
         */
        post: operations["switch_active_company_api_v1_companies__company_id__switch_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/company": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Active Company
         * @description Retrieve details and configuration of the active tenant.
         */
        get: operations["get_active_company_api_v1_company_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Update Active Company
         * @description Update company settings with optimistic locking via If-Match header (Case A16).
         *     Emits an immutable audit log entry.
         */
        patch: operations["update_active_company_api_v1_company_patch"];
        trace?: never;
    };
    "/api/v1/invites": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Create Invite
         * @description Issue a new single-use 7-day invite to join the active tenant (Case A03).
         *     If the invited user already exists, they are directly added to the company.
         */
        post: operations["create_invite_api_v1_invites_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/invites/{token}/accept": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Accept Invite
         * @description Accept an invite using the raw secret token (Case A03).
         *     Rejects expired or already accepted invites.
         */
        post: operations["accept_invite_api_v1_invites__token__accept_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/team": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Team Members
         * @description List all team members of the active company.
         */
        get: operations["list_team_members_api_v1_team_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/team/{user_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Team Member
         * @description Retrieve details for a specific team member.
         */
        get: operations["get_team_member_api_v1_team__user_id__get"];
        put?: never;
        post?: never;
        /**
         * Remove Team Member
         * @description Remove team member from company.
         *     Case A05: Blocks removal if member owns active cases or tasks unless reassigned.
         */
        delete: operations["remove_team_member_api_v1_team__user_id__delete"];
        options?: never;
        head?: never;
        /**
         * Update Member Role
         * @description Update role for a team member. Audited mutation.
         */
        patch: operations["update_member_role_api_v1_team__user_id__patch"];
        trace?: never;
    };
    "/api/v1/platform/tenants": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Tenants
         * @description List all tenant companies across the system.
         */
        get: operations["list_tenants_api_v1_platform_tenants_get"];
        put?: never;
        /**
         * Create Tenant
         * @description Create a new tenant company with default settings and admin membership.
         */
        post: operations["create_tenant_api_v1_platform_tenants_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/platform/tenants/{company_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Tenant
         * @description Retrieve details for a specific tenant.
         */
        get: operations["get_tenant_api_v1_platform_tenants__company_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/platform/tenants/{company_id}/impersonate": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Impersonate Tenant
         * @description Start time-boxed, audited impersonation of a tenant (Case A08).
         *     Returns an impersonation JWT with read-only viewer role by default and banner metadata.
         */
        post: operations["impersonate_tenant_api_v1_platform_tenants__company_id__impersonate_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/audit": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Audit Logs
         * @description Retrieve immutable audit logs scoped to active tenant (accessible by admin and viewer).
         */
        get: operations["list_audit_logs_api_v1_audit_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Vendors
         * @description List vendors for the current company.
         */
        get: operations["list_vendors_api_v1_vendors_get"];
        put?: never;
        /**
         * Create Vendor
         * @description Create a new vendor in the active company.
         */
        post: operations["create_vendor_api_v1_vendors_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/{vendor_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Vendor
         * @description Get single vendor with full details and contacts.
         */
        get: operations["get_vendor_api_v1_vendors__vendor_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Update Vendor
         * @description Update vendor attributes.
         */
        patch: operations["update_vendor_api_v1_vendors__vendor_id__patch"];
        trace?: never;
    };
    "/api/v1/vendors/{vendor_id}/status": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Update Vendor Status
         * @description Change vendor status with audit log.
         */
        post: operations["update_vendor_status_api_v1_vendors__vendor_id__status_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/{vendor_id}/contacts": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Vendor Contacts
         * @description List contacts for a vendor with consents.
         */
        get: operations["list_vendor_contacts_api_v1_vendors__vendor_id__contacts_get"];
        put?: never;
        /**
         * Create Vendor Contact
         * @description Add a contact to a vendor with validation and consent.
         */
        post: operations["create_vendor_contact_api_v1_vendors__vendor_id__contacts_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/{vendor_id}/contacts/{contact_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete Vendor Contact
         * @description Delete a contact.
         */
        delete: operations["delete_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__delete"];
        options?: never;
        head?: never;
        /**
         * Update Vendor Contact
         * @description Update a contact.
         *     F33: If phone is updated, previous consents are revoked, requiring fresh consent.
         */
        patch: operations["update_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__patch"];
        trace?: never;
    };
    "/api/v1/vendors/{vendor_id}/contacts/{contact_id}/consents": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Update Contact Consent
         * @description Update consent per channel (F03, F33).
         *     Honour opt-out immediately and permanently.
         */
        post: operations["update_contact_consent_api_v1_vendors__vendor_id__contacts__contact_id__consents_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/import/preview": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Preview Vendor Import
         * @description Parse uploaded CSV or Excel file, validate rows, detect duplicates, and return preview.
         */
        post: operations["preview_vendor_import_api_v1_vendors_import_preview_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/import/commit": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Commit Vendor Import
         * @description Commit valid rows from a previewed import session.
         */
        post: operations["commit_vendor_import_api_v1_vendors_import_commit_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/vendors/import/{import_id}/errors": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Download Import Errors
         * @description Download CSV error report for a previewed import.
         */
        get: operations["download_import_errors_api_v1_vendors_import__import_id__errors_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Uploads
         * @description List uploads for current company with versions and status.
         */
        get: operations["list_uploads_api_v1_uploads_get"];
        put?: never;
        /**
         * Create Upload
         * @description Upload a books or GSTR-2B file.
         *     Enforces:
         *     - U08: Rejection of macro files (.xlsm), encrypted files, size limits.
         *     - U01: SHA256 duplicate rejection (same file, kind, period for company).
         *     - U02: Versioning for corrected files of the same period (supersedes old).
         */
        post: operations["create_upload_api_v1_uploads_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads/{upload_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Upload
         * @description Get single upload detail.
         */
        get: operations["get_upload_api_v1_uploads__upload_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads/{upload_id}/preview": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Preview Upload
         * @description Parse uploaded file and generate validation preview (first 20 rows, errors, period match).
         */
        get: operations["preview_upload_api_v1_uploads__upload_id__preview_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads/{upload_id}/parse": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Parse And Commit Upload
         * @description Parse upload and commit rows to books_invoices or gstr2b_invoices.
         *     U14: Atomic commit. If parser fails, upload is marked failed and no partial rows persist.
         */
        post: operations["parse_and_commit_upload_api_v1_uploads__upload_id__parse_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads/{upload_id}/errors": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Download Upload Errors
         * @description Download error CSV with U15 injection protection.
         */
        get: operations["download_upload_errors_api_v1_uploads__upload_id__errors_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/uploads/presets": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Presets
         * @description List column mapping presets.
         */
        get: operations["list_presets_api_v1_uploads_presets_get"];
        put?: never;
        /**
         * Create Preset
         * @description Save column mapping preset.
         */
        post: operations["create_preset_api_v1_uploads_presets_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/runs": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Recon Runs */
        get: operations["list_recon_runs_api_v1_recon_runs_get"];
        put?: never;
        /**
         * Create Recon Run
         * @description Launch a reconciliation run (or dry-run preview if dry_run=true per R40).
         */
        post: operations["create_recon_run_api_v1_recon_runs_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/runs/{run_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Recon Run */
        get: operations["get_recon_run_api_v1_recon_runs__run_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/runs/{run_id}/diff": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Recon Run Diff
         * @description R34: Version diff between this run and the immediately preceding run for the same period.
         */
        get: operations["get_recon_run_diff_api_v1_recon_runs__run_id__diff_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/runs/{run_id}/results": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List Recon Results
         * @description Server-side paginated & filtered reconciliation results (R36).
         */
        get: operations["list_recon_results_api_v1_recon_runs__run_id__results_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/review": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Review Queue
         * @description Returns probable/mismatch pairs needing review (or from specified run).
         */
        get: operations["get_review_queue_api_v1_recon_review_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/results/{result_id}/decision": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Submit Recon Decision
         * @description R33: Persist human decision (match, not_match, duplicate, cancelled) with audit log.
         */
        post: operations["submit_recon_decision_api_v1_recon_results__result_id__decision_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/results/{result_id}/undo": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Undo Recon Decision
         * @description Undo a previously submitted review decision and revert status to pending.
         */
        post: operations["undo_recon_decision_api_v1_recon_results__result_id__undo_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/recon/runs/{run_id}/export": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Export Recon Results Xlsx
         * @description Export reconciliation results as .xlsx with U15 formula injection protection.
         */
        get: operations["export_recon_results_xlsx_api_v1_recon_runs__run_id__export_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        /** AcceptInviteRequest */
        AcceptInviteRequest: {
            /** Name */
            name: string;
            /** Password */
            password: string;
        };
        /** AuditLogOut */
        AuditLogOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Actor Type */
            actor_type: string;
            /** Actor Id */
            actor_id?: string | null;
            /** Action */
            action: string;
            /** Entity Type */
            entity_type: string;
            /** Entity Id */
            entity_id?: string | null;
            /** Before */
            before?: {
                [key: string]: unknown;
            } | null;
            /** After */
            after?: {
                [key: string]: unknown;
            } | null;
            /** Ip */
            ip?: string | null;
            /** User Agent */
            user_agent?: string | null;
            /** Request Id */
            request_id?: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
        };
        /** Body_create_upload_api_v1_uploads_post */
        Body_create_upload_api_v1_uploads_post: {
            /**
             * Kind
             * @description 'books' or 'gstr2b'
             */
            kind: string;
            /**
             * Period
             * @description First of month date, e.g. '2024-05-01'
             */
            period: string;
            /** File */
            file: string;
        };
        /** Body_preview_vendor_import_api_v1_vendors_import_preview_post */
        Body_preview_vendor_import_api_v1_vendors_import_preview_post: {
            /** File */
            file: string;
        };
        /** CompanyDetailsOut */
        CompanyDetailsOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Name */
            name: string;
            /** Legal Name */
            legal_name: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** Fy Start Month */
            fy_start_month: number;
            /** Timezone */
            timezone: string;
            /** Status */
            status: string;
            /** Version */
            version: number;
            /** Settings */
            settings: {
                [key: string]: unknown;
            };
            /** Feature Flags */
            feature_flags: {
                [key: string]: unknown;
            };
        };
        /** CompanyMembershipOut */
        CompanyMembershipOut: {
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Name */
            name: string;
            /** Legal Name */
            legal_name: string;
            /** Role */
            role: string;
            /** Status */
            status: string;
            /** Gstin */
            gstin: string;
        };
        /** ConsentUpdateIn */
        ConsentUpdateIn: {
            /** Channel */
            channel: string;
            /** Status */
            status: string;
            /** Source */
            source: string;
            /** Evidence Ref */
            evidence_ref?: string | null;
        };
        /** ContactConsentOut */
        ContactConsentOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Channel */
            channel: string;
            /** Status */
            status: string;
            /** Source */
            source: string;
            /** Granted At */
            granted_at?: string | null;
            /** Revoked At */
            revoked_at?: string | null;
            /** Evidence Ref */
            evidence_ref?: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
        };
        /** CreateInviteRequest */
        CreateInviteRequest: {
            /** Email */
            email: string;
            /** Role */
            role: string;
        };
        /** CreateTenantRequest */
        CreateTenantRequest: {
            /** Name */
            name: string;
            /** Legal Name */
            legal_name: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /**
             * Plan Code
             * @default growth
             */
            plan_code: string;
            /** Admin Email */
            admin_email: string;
            /** Admin Name */
            admin_name: string;
        };
        /** ForgotPasswordRequest */
        ForgotPasswordRequest: {
            /** Email */
            email: string;
        };
        /** HTTPValidationError */
        HTTPValidationError: {
            /** Detail */
            detail?: components["schemas"]["ValidationError"][];
        };
        /** HealthResponse */
        HealthResponse: {
            /** Status */
            status: string;
            /** Timestamp */
            timestamp: string;
            /** Env */
            env: string;
        };
        /** ImpersonateTenantRequest */
        ImpersonateTenantRequest: {
            /**
             * Reason
             * @description Audit reason for impersonation
             */
            reason: string;
            /**
             * Duration Minutes
             * @default 60
             */
            duration_minutes: number;
        };
        /** ImpersonateTenantResponse */
        ImpersonateTenantResponse: {
            /** Impersonation Token */
            impersonation_token: string;
            /**
             * Expires At
             * Format: date-time
             */
            expires_at: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Reason */
            reason: string;
            /** Banner Message */
            banner_message: string;
        };
        /** ImportRowErrorOut */
        ImportRowErrorOut: {
            /** Row Number */
            row_number: number;
            /** Column */
            column: string;
            /** Message */
            message: string;
            /** Raw Value */
            raw_value?: string | null;
        };
        /** InviteOut */
        InviteOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Email */
            email: string;
            /** Role */
            role: string;
            /**
             * Expires At
             * Format: date-time
             */
            expires_at: string;
            /** Accepted At */
            accepted_at?: string | null;
            /** Invited By */
            invited_by?: string | null;
        };
        /** LoginRequest */
        LoginRequest: {
            /** Email */
            email: string;
            /** Password */
            password: string;
            /** Totp Code */
            totp_code?: string | null;
        };
        /** LoginResponse */
        LoginResponse: {
            /** Access Token */
            access_token: string;
            /** Refresh Token */
            refresh_token: string;
            /**
             * Token Type
             * @default bearer
             */
            token_type: string;
            /**
             * Expires In
             * @default 43200
             */
            expires_in: number;
            user: components["schemas"]["UserProfileOut"];
            active_company: components["schemas"]["CompanyMembershipOut"];
            /**
             * Requires Totp
             * @default false
             */
            requires_totp: boolean;
        };
        /** MappingPresetCreate */
        MappingPresetCreate: {
            /** Kind */
            kind: string;
            /** Name */
            name: string;
            /** Mapping */
            mapping: {
                [key: string]: unknown;
            };
            /** Header Signature */
            header_signature: string;
        };
        /** MappingPresetOut */
        MappingPresetOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Kind */
            kind: string;
            /** Name */
            name: string;
            /** Mapping */
            mapping: {
                [key: string]: unknown;
            };
            /** Header Signature */
            header_signature: string;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
        };
        /** ReconDecisionIn */
        ReconDecisionIn: {
            /**
             * Decision
             * @enum {string}
             */
            decision: "match" | "not_match" | "duplicate" | "cancelled";
            /** Reason */
            reason?: string | null;
        };
        /** ReconDecisionOut */
        ReconDecisionOut: {
            /**
             * Result Id
             * Format: uuid
             */
            result_id: string;
            /** Decision */
            decision: string;
            /** Review Status */
            review_status: string;
            /** Decision Id */
            decision_id?: string | null;
            /**
             * Persisted
             * @default true
             */
            persisted: boolean;
        };
        /** ReconDiffOut */
        ReconDiffOut: {
            /**
             * Run Id
             * Format: uuid
             */
            run_id: string;
            /** Previous Run Id */
            previous_run_id?: string | null;
            /** Current 2B Version */
            current_2b_version?: number | null;
            /** Previous 2B Version */
            previous_2b_version?: number | null;
            /**
             * Newly Matched
             * @default 0
             */
            newly_matched: number;
            /**
             * Newly Missing In 2B
             * @default 0
             */
            newly_missing_in_2b: number;
            /**
             * Resolved Count
             * @default 0
             */
            resolved_count: number;
            /** Changed Items */
            changed_items?: {
                [key: string]: unknown;
            }[];
        };
        /** ReconInvoiceSnapshot */
        ReconInvoiceSnapshot: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** Inv No Raw */
            inv_no_raw: string;
            /** Inv No Norm */
            inv_no_norm: string;
            /**
             * Inv Date
             * Format: date
             */
            inv_date: string;
            /** Taxable */
            taxable: string;
            /** Igst */
            igst: string;
            /** Cgst */
            cgst: string;
            /** Sgst */
            sgst: string;
            /** Cess */
            cess: string;
            /** Total */
            total: string;
            /** Doc Type */
            doc_type: string;
            /** Pos */
            pos?: string | null;
            /**
             * Reverse Charge
             * @default false
             */
            reverse_charge: boolean;
        };
        /** ReconResultOut */
        ReconResultOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Run Id
             * Format: uuid
             */
            run_id: string;
            /** Books Invoice Id */
            books_invoice_id?: string | null;
            /** Gstr2B Invoice Id */
            gstr2b_invoice_id?: string | null;
            /** Category */
            category: string;
            /** Reasons */
            reasons?: string[];
            /** Score */
            score?: string | null;
            /** Pass No */
            pass_no?: number | null;
            /** Diff */
            diff?: {
                [key: string]: unknown;
            } | null;
            /**
             * Review Status
             * @default none
             */
            review_status: string;
            /** Reviewed By */
            reviewed_by?: string | null;
            /** Reviewed At */
            reviewed_at?: string | null;
            /** Vendor Name */
            vendor_name?: string | null;
            books_invoice?: components["schemas"]["ReconInvoiceSnapshot"] | null;
            gstr2b_invoice?: components["schemas"]["ReconInvoiceSnapshot"] | null;
        };
        /** ReconResultsPageOut */
        ReconResultsPageOut: {
            /** Items */
            items: components["schemas"]["ReconResultOut"][];
            /** Total */
            total: number;
            /** Page */
            page: number;
            /** Page Size */
            page_size: number;
            /** Total Pages */
            total_pages: number;
            /** Grouped By Vendor */
            grouped_by_vendor?: components["schemas"]["VendorGroupSummaryOut"][] | null;
        };
        /** ReconRunCreateIn */
        ReconRunCreateIn: {
            /**
             * Period
             * Format: date
             */
            period: string;
            /** Books Upload Id */
            books_upload_id?: string | null;
            /** Gstr2B Upload Id */
            gstr2b_upload_id?: string | null;
            /**
             * Dry Run
             * @default false
             */
            dry_run: boolean;
            /**
             * Use Posting Date Fallback
             * @default false
             */
            use_posting_date_fallback: boolean;
        };
        /** ReconRunOut */
        ReconRunOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /**
             * Period
             * Format: date
             */
            period: string;
            /** Books Upload Id */
            books_upload_id?: string | null;
            /** Gstr2B Upload Id */
            gstr2b_upload_id?: string | null;
            /** Books Upload Version */
            books_upload_version?: number | null;
            /** Gstr2B Upload Version */
            gstr2b_upload_version?: number | null;
            /** Settings Snapshot */
            settings_snapshot?: {
                [key: string]: unknown;
            };
            /** Status */
            status: string;
            /** Summary */
            summary?: {
                [key: string]: unknown;
            } | null;
            /**
             * Started At
             * Format: date-time
             */
            started_at: string;
            /** Finished At */
            finished_at?: string | null;
            /** Triggered By */
            triggered_by?: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Dry Run
             * @default false
             */
            dry_run: boolean;
            /** Dry Run Results */
            dry_run_results?: components["schemas"]["ReconResultOut"][] | null;
        };
        /** RefreshRequest */
        RefreshRequest: {
            /** Refresh Token */
            refresh_token: string;
        };
        /** RefreshResponse */
        RefreshResponse: {
            /** Access Token */
            access_token: string;
            /**
             * Expires In
             * @default 43200
             */
            expires_in: number;
        };
        /** RemoveMemberResponse */
        RemoveMemberResponse: {
            /** Success */
            success: boolean;
            /**
             * Reassigned
             * @default false
             */
            reassigned: boolean;
            /** Message */
            message: string;
        };
        /** ResetPasswordRequest */
        ResetPasswordRequest: {
            /** Token */
            token: string;
            /** New Password */
            new_password: string;
        };
        /** SwitchCompanyResponse */
        SwitchCompanyResponse: {
            /** Access Token */
            access_token: string;
            active_company: components["schemas"]["CompanyMembershipOut"];
        };
        /** TeamMemberOut */
        TeamMemberOut: {
            /**
             * User Id
             * Format: uuid
             */
            user_id: string;
            /** Name */
            name: string;
            /** Email */
            email: string;
            /** Phone */
            phone?: string | null;
            /** Role */
            role: string;
            /** Status */
            status: string;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
        };
        /** TenantOut */
        TenantOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Name */
            name: string;
            /** Legal Name */
            legal_name: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** Status */
            status: string;
            /** Version */
            version: number;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
        };
        /** TotpSetupResponse */
        TotpSetupResponse: {
            /** Secret */
            secret: string;
            /** Otpauth Url */
            otpauth_url: string;
        };
        /** TotpVerifyRequest */
        TotpVerifyRequest: {
            /** Code */
            code: string;
        };
        /** UpdateCompanyRequest */
        UpdateCompanyRequest: {
            /** Name */
            name?: string | null;
            /** Legal Name */
            legal_name?: string | null;
            /** Settings */
            settings?: {
                [key: string]: unknown;
            } | null;
            /** Feature Flags */
            feature_flags?: {
                [key: string]: unknown;
            } | null;
        };
        /** UpdateMemberRoleRequest */
        UpdateMemberRoleRequest: {
            /** Role */
            role: string;
        };
        /** UploadOut */
        UploadOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Kind */
            kind: string;
            /**
             * Period
             * Format: date
             */
            period: string;
            /** Source Format */
            source_format: string;
            /** File Path */
            file_path: string;
            /** Sha256 */
            sha256: string;
            /** Size Bytes */
            size_bytes: number;
            /** Status */
            status: string;
            /** Version */
            version: number;
            /** Supersedes Upload Id */
            supersedes_upload_id?: string | null;
            /** Row Count */
            row_count?: number | null;
            /** Error Summary */
            error_summary?: {
                [key: string]: unknown;
            } | null;
            /** Uploaded By */
            uploaded_by?: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** UploadParseCommitIn */
        UploadParseCommitIn: {
            /** Sheet Name */
            sheet_name?: string | null;
            /** Custom Mapping */
            custom_mapping?: {
                [key: string]: number;
            } | null;
            /**
             * Aggregate Vouchers
             * @default true
             */
            aggregate_vouchers: boolean;
        };
        /** UploadParseCommitOut */
        UploadParseCommitOut: {
            /**
             * Upload Id
             * Format: uuid
             */
            upload_id: string;
            /** Status */
            status: string;
            /** Row Count */
            row_count: number;
            /** Valid Count */
            valid_count: number;
            /** Error Count */
            error_count: number;
            /** Message */
            message: string;
        };
        /** UploadPreviewOut */
        UploadPreviewOut: {
            /**
             * Upload Id
             * Format: uuid
             */
            upload_id: string;
            /** Kind */
            kind: string;
            /**
             * Period
             * Format: date
             */
            period: string;
            /** Detected Period */
            detected_period?: string | null;
            /** Period Matches */
            period_matches: boolean;
            /** Period Mismatch Message */
            period_mismatch_message?: string | null;
            /** Total Rows */
            total_rows: number;
            /** Valid Rows Count */
            valid_rows_count: number;
            /** Error Rows Count */
            error_rows_count: number;
            /**
             * Missing Gstin Count
             * @default 0
             */
            missing_gstin_count: number;
            /**
             * Voucher Aggregated Count
             * @default 0
             */
            voucher_aggregated_count: number;
            /**
             * Available Sheets
             * @default []
             */
            available_sheets: string[];
            /** Detected Sheet */
            detected_sheet?: string | null;
            /** Preview Rows */
            preview_rows: {
                [key: string]: unknown;
            }[];
            /** Errors */
            errors: components["schemas"]["UploadRowErrorOut"][];
        };
        /** UploadRowErrorOut */
        UploadRowErrorOut: {
            /** Row Number */
            row_number: number;
            /** Column */
            column: string;
            /** Message */
            message: string;
            /** Raw Value */
            raw_value?: string | null;
        };
        /** UserProfileOut */
        UserProfileOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /** Email */
            email: string;
            /** Name */
            name: string;
            /** Phone */
            phone?: string | null;
            /**
             * Language
             * @default en
             */
            language: string;
            /** Avatar Url */
            avatar_url?: string | null;
            /** Role */
            role: string;
            /**
             * Is Platform Admin
             * @default false
             */
            is_platform_admin: boolean;
            /**
             * Is Impersonating
             * @default false
             */
            is_impersonating: boolean;
            /** Impersonation Reason */
            impersonation_reason?: string | null;
        };
        /** ValidationError */
        ValidationError: {
            /** Location */
            loc: (string | number)[];
            /** Message */
            msg: string;
            /** Error Type */
            type: string;
            /** Input */
            input?: unknown;
            /** Context */
            ctx?: Record<string, never>;
        };
        /** VendorContactCreate */
        VendorContactCreate: {
            /** Kind */
            kind: string;
            /** Value */
            value: string;
            /** Person Name */
            person_name?: string | null;
            /** Role */
            role?: string | null;
            /**
             * Is Primary
             * @default false
             */
            is_primary: boolean;
            /**
             * Consent Source
             * @default staff_entry
             */
            consent_source: string | null;
        };
        /** VendorContactOut */
        VendorContactOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Vendor Id
             * Format: uuid
             */
            vendor_id: string;
            /** Kind */
            kind: string;
            /** Value */
            value: string;
            /** Person Name */
            person_name?: string | null;
            /** Role */
            role?: string | null;
            /** Is Primary */
            is_primary: boolean;
            /** Is Valid */
            is_valid: boolean;
            /** Invalid Reason */
            invalid_reason?: string | null;
            /** Last Verified At */
            last_verified_at?: string | null;
            /**
             * Consents
             * @default []
             */
            consents: components["schemas"]["ContactConsentOut"][];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** VendorContactUpdate */
        VendorContactUpdate: {
            /** Kind */
            kind?: string | null;
            /** Value */
            value?: string | null;
            /** Person Name */
            person_name?: string | null;
            /** Role */
            role?: string | null;
            /** Is Primary */
            is_primary?: boolean | null;
            /** Is Valid */
            is_valid?: boolean | null;
            /** Invalid Reason */
            invalid_reason?: string | null;
        };
        /** VendorCreate */
        VendorCreate: {
            /** Name */
            name: string;
            /** Gstin */
            gstin: string;
            /**
             * Filing Frequency
             * @default monthly
             */
            filing_frequency: string;
            /**
             * Preferred Language
             * @default en
             */
            preferred_language: string;
            /**
             * Is Sensitive
             * @default false
             */
            is_sensitive: boolean;
            /** Owner User Id */
            owner_user_id?: string | null;
            /** Notes */
            notes?: string | null;
            primary_contact?: components["schemas"]["VendorContactCreate"] | null;
        };
        /** VendorDetailOut */
        VendorDetailOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Name */
            name: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** State Code */
            state_code: string;
            /** Status */
            status: string;
            /** Filing Frequency */
            filing_frequency: string;
            /** Preferred Language */
            preferred_language: string;
            /** Is Sensitive */
            is_sensitive: boolean;
            /** Owner User Id */
            owner_user_id?: string | null;
            /** Notes */
            notes?: string | null;
            /**
             * Contact Status
             * @default has_valid_contact
             */
            contact_status: string;
            /**
             * Contacts
             * @default []
             */
            contacts: components["schemas"]["VendorContactOut"][];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** VendorGroupSummaryOut */
        VendorGroupSummaryOut: {
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** Vendor Name */
            vendor_name: string;
            /** Row Count */
            row_count: number;
            /** Total Taxable */
            total_taxable: string;
            /** Total Itc */
            total_itc: string;
            /** Total Amount */
            total_amount: string;
        };
        /** VendorImportCommitIn */
        VendorImportCommitIn: {
            /** Import Id */
            import_id: string;
        };
        /** VendorImportCommitOut */
        VendorImportCommitOut: {
            /** Imported Count */
            imported_count: number;
            /** Skipped Count */
            skipped_count: number;
            /** Total Processed */
            total_processed: number;
            /** Message */
            message: string;
        };
        /** VendorImportPreviewOut */
        VendorImportPreviewOut: {
            /** Import Id */
            import_id: string;
            /** Total Rows */
            total_rows: number;
            /** Valid Rows Count */
            valid_rows_count: number;
            /** Error Rows Count */
            error_rows_count: number;
            /** Duplicate Rows Count */
            duplicate_rows_count: number;
            /** Pan Groups Count */
            pan_groups_count: number;
            /** Preview Rows */
            preview_rows: {
                [key: string]: unknown;
            }[];
            /** Errors */
            errors: components["schemas"]["ImportRowErrorOut"][];
        };
        /** VendorOut */
        VendorOut: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Company Id
             * Format: uuid
             */
            company_id: string;
            /** Name */
            name: string;
            /** Gstin */
            gstin: string;
            /** Pan */
            pan: string;
            /** State Code */
            state_code: string;
            /** Status */
            status: string;
            /** Filing Frequency */
            filing_frequency: string;
            /** Preferred Language */
            preferred_language: string;
            /** Is Sensitive */
            is_sensitive: boolean;
            /** Owner User Id */
            owner_user_id?: string | null;
            /**
             * Contact Status
             * @default has_valid_contact
             */
            contact_status: string;
            /**
             * Contacts Count
             * @default 0
             */
            contacts_count: number;
            /**
             * Open Cases Count
             * @default 0
             */
            open_cases_count: number;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** VendorStatusUpdate */
        VendorStatusUpdate: {
            /** Status */
            status: string;
            /** Reason */
            reason: string;
        };
        /** VendorUpdate */
        VendorUpdate: {
            /** Name */
            name?: string | null;
            /** Filing Frequency */
            filing_frequency?: string | null;
            /** Preferred Language */
            preferred_language?: string | null;
            /** Is Sensitive */
            is_sensitive?: boolean | null;
            /** Owner User Id */
            owner_user_id?: string | null;
            /** Notes */
            notes?: string | null;
        };
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    healthz_healthz_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HealthResponse"];
                };
            };
        };
    };
    readyz_readyz_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HealthResponse"];
                };
            };
        };
    };
    login_api_v1_auth_login_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["LoginRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LoginResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    refresh_token_endpoint_api_v1_auth_refresh_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RefreshRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RefreshResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    setup_totp_api_v1_auth_totp_setup_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TotpSetupResponse"];
                };
            };
        };
    };
    verify_totp_endpoint_api_v1_auth_totp_verify_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TotpVerifyRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: boolean;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    forgot_password_api_v1_auth_forgot_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ForgotPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: string;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    reset_password_api_v1_auth_reset_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ResetPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: string;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_current_user_profile_api_v1_me_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    list_user_companies_api_v1_companies_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CompanyMembershipOut"][];
                };
            };
        };
    };
    switch_active_company_api_v1_companies__company_id__switch_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                company_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SwitchCompanyResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_active_company_api_v1_company_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CompanyDetailsOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_active_company_api_v1_company_patch: {
        parameters: {
            query?: never;
            header?: {
                "If-Match"?: string | null;
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCompanyRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CompanyDetailsOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_invite_api_v1_invites_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateInviteRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["InviteOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    accept_invite_api_v1_invites__token__accept_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                token: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AcceptInviteRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_team_members_api_v1_team_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeamMemberOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_team_member_api_v1_team__user_id__get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeamMemberOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    remove_team_member_api_v1_team__user_id__delete: {
        parameters: {
            query?: {
                reassign_to?: string | null;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RemoveMemberResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_member_role_api_v1_team__user_id__patch: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateMemberRoleRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeamMemberOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_tenants_api_v1_platform_tenants_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TenantOut"][];
                };
            };
        };
    };
    create_tenant_api_v1_platform_tenants_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateTenantRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TenantOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_tenant_api_v1_platform_tenants__company_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                company_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TenantOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    impersonate_tenant_api_v1_platform_tenants__company_id__impersonate_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                company_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ImpersonateTenantRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ImpersonateTenantResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_audit_logs_api_v1_audit_get: {
        parameters: {
            query?: {
                limit?: number;
                entity_type?: string | null;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AuditLogOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_vendors_api_v1_vendors_get: {
        parameters: {
            query?: {
                /** @description Search by name, GSTIN, or PAN */
                q?: string | null;
                /** @description Filter by status */
                status?: string | null;
                /** @description Filter by filing frequency */
                filing_frequency?: string | null;
                /** @description Filter by sensitive flag */
                is_sensitive?: boolean | null;
                /** @description Filter by PAN group */
                pan?: string | null;
                page?: number;
                page_size?: number;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_vendor_api_v1_vendors_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorCreate"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorDetailOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_vendor_api_v1_vendors__vendor_id__get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorDetailOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_vendor_api_v1_vendors__vendor_id__patch: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorDetailOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_vendor_status_api_v1_vendors__vendor_id__status_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorStatusUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorDetailOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_vendor_contacts_api_v1_vendors__vendor_id__contacts_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorContactOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_vendor_contact_api_v1_vendors__vendor_id__contacts_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorContactCreate"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorContactOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__delete: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
                contact_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__patch: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
                contact_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorContactUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorContactOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_contact_consent_api_v1_vendors__vendor_id__contacts__contact_id__consents_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                vendor_id: string;
                contact_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ConsentUpdateIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ContactConsentOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    preview_vendor_import_api_v1_vendors_import_preview_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "multipart/form-data": components["schemas"]["Body_preview_vendor_import_api_v1_vendors_import_preview_post"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorImportPreviewOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    commit_vendor_import_api_v1_vendors_import_commit_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["VendorImportCommitIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["VendorImportCommitOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    download_import_errors_api_v1_vendors_import__import_id__errors_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                import_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_uploads_api_v1_uploads_get: {
        parameters: {
            query?: {
                /** @description Filter by 'books' or 'gstr2b' */
                kind?: string | null;
                /** @description Filter by period 'YYYY-MM-01' */
                period?: string | null;
                page?: number;
                page_size?: number;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UploadOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_upload_api_v1_uploads_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "multipart/form-data": components["schemas"]["Body_create_upload_api_v1_uploads_post"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UploadOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_upload_api_v1_uploads__upload_id__get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                upload_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UploadOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    preview_upload_api_v1_uploads__upload_id__preview_get: {
        parameters: {
            query?: {
                /** @description Target Excel sheet */
                sheet_name?: string | null;
                /** @description Aggregate lines by voucher (U10) */
                aggregate_vouchers?: boolean;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                upload_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UploadPreviewOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    parse_and_commit_upload_api_v1_uploads__upload_id__parse_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                upload_id: string;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["UploadParseCommitIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UploadParseCommitOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    download_upload_errors_api_v1_uploads__upload_id__errors_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                upload_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_presets_api_v1_uploads_presets_get: {
        parameters: {
            query?: {
                kind?: string | null;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MappingPresetOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_preset_api_v1_uploads_presets_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["MappingPresetCreate"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MappingPresetOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_recon_runs_api_v1_recon_runs_get: {
        parameters: {
            query?: {
                period?: string | null;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconRunOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_recon_run_api_v1_recon_runs_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ReconRunCreateIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconRunOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_recon_run_api_v1_recon_runs__run_id__get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                run_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconRunOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_recon_run_diff_api_v1_recon_runs__run_id__diff_get: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                run_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconDiffOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_recon_results_api_v1_recon_runs__run_id__results_get: {
        parameters: {
            query?: {
                category?: string | null;
                vendor?: string | null;
                q?: string | null;
                reason?: string | null;
                review_status?: string | null;
                group_by_vendor?: boolean;
                page?: number;
                page_size?: number;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                run_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconResultsPageOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_review_queue_api_v1_recon_review_get: {
        parameters: {
            query?: {
                run_id?: string | null;
                include_decided?: boolean;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconResultOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    submit_recon_decision_api_v1_recon_results__result_id__decision_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                result_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ReconDecisionIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconDecisionOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    undo_recon_decision_api_v1_recon_results__result_id__undo_post: {
        parameters: {
            query?: never;
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                result_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ReconDecisionOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    export_recon_results_xlsx_api_v1_recon_runs__run_id__export_get: {
        parameters: {
            query?: {
                category?: string | null;
            };
            header?: {
                "X-Company-Id"?: string | null;
            };
            path: {
                run_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
}
