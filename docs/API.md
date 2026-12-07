# 7teen ITC Follow-up Portal: OpenAPI Specification

> This specification is automatically generated from the FastAPI backend schema.
> Do not edit manually. Re-generate via `make api-spec`.

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "7teen ITC Follow-up Portal API",
    "version": "1.0.0"
  },
  "paths": {
    "/healthz": {
      "get": {
        "tags": [
          "Health"
        ],
        "summary": "Healthz",
        "operationId": "healthz_healthz_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HealthResponse"
                }
              }
            }
          }
        }
      }
    },
    "/readyz": {
      "get": {
        "tags": [
          "Health"
        ],
        "summary": "Readyz",
        "operationId": "readyz_readyz_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HealthResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/login": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Login",
        "operationId": "login_api_v1_auth_login_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/LoginRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/LoginResponse"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/refresh": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Refresh Token Endpoint",
        "operationId": "refresh_token_endpoint_api_v1_auth_refresh_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/RefreshRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/RefreshResponse"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/totp/setup": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Setup Totp",
        "operationId": "setup_totp_api_v1_auth_totp_setup_post",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TotpSetupResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/totp/verify": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Verify Totp Endpoint",
        "operationId": "verify_totp_endpoint_api_v1_auth_totp_verify_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/TotpVerifyRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "additionalProperties": {
                    "type": "boolean"
                  },
                  "type": "object",
                  "title": "Response Verify Totp Endpoint Api V1 Auth Totp Verify Post"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/forgot-password": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Forgot Password",
        "operationId": "forgot_password_api_v1_auth_forgot_password_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ForgotPasswordRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "additionalProperties": {
                    "type": "string"
                  },
                  "type": "object",
                  "title": "Response Forgot Password Api V1 Auth Forgot Password Post"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/reset-password": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Reset Password",
        "operationId": "reset_password_api_v1_auth_reset_password_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ResetPasswordRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "additionalProperties": {
                    "type": "string"
                  },
                  "type": "object",
                  "title": "Response Reset Password Api V1 Auth Reset Password Post"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/me": {
      "get": {
        "tags": [
          "me"
        ],
        "summary": "Get Current User Profile",
        "operationId": "get_current_user_profile_api_v1_me_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "additionalProperties": true,
                  "type": "object",
                  "title": "Response Get Current User Profile Api V1 Me Get"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/companies": {
      "get": {
        "tags": [
          "companies"
        ],
        "summary": "List User Companies",
        "description": "List all companies the authenticated user belongs to (Case A04).",
        "operationId": "list_user_companies_api_v1_companies_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "items": {
                    "$ref": "#/components/schemas/CompanyMembershipOut"
                  },
                  "type": "array",
                  "title": "Response List User Companies Api V1 Companies Get"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/companies/{company_id}/switch": {
      "post": {
        "tags": [
          "companies"
        ],
        "summary": "Switch Active Company",
        "description": "Switch the user's active company and receive an updated JWT token (Case A04).",
        "operationId": "switch_active_company_api_v1_companies__company_id__switch_post",
        "parameters": [
          {
            "name": "company_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Company Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SwitchCompanyResponse"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/company": {
      "get": {
        "tags": [
          "companies"
        ],
        "summary": "Get Active Company",
        "description": "Retrieve details and configuration of the active tenant.",
        "operationId": "get_active_company_api_v1_company_get",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CompanyDetailsOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "patch": {
        "tags": [
          "companies"
        ],
        "summary": "Update Active Company",
        "description": "Update company settings with optimistic locking via If-Match header (Case A16).\nEmits an immutable audit log entry.",
        "operationId": "update_active_company_api_v1_company_patch",
        "parameters": [
          {
            "name": "If-Match",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "If-Match"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/UpdateCompanyRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CompanyDetailsOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/invites": {
      "post": {
        "tags": [
          "invites"
        ],
        "summary": "Create Invite",
        "description": "Issue a new single-use 7-day invite to join the active tenant (Case A03).\nIf the invited user already exists, they are directly added to the company.",
        "operationId": "create_invite_api_v1_invites_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/CreateInviteRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/InviteOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/invites/{token}/accept": {
      "post": {
        "tags": [
          "invites"
        ],
        "summary": "Accept Invite",
        "description": "Accept an invite using the raw secret token (Case A03).\nRejects expired or already accepted invites.",
        "operationId": "accept_invite_api_v1_invites__token__accept_post",
        "parameters": [
          {
            "name": "token",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "title": "Token"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/AcceptInviteRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "additionalProperties": true,
                  "title": "Response Accept Invite Api V1 Invites  Token  Accept Post"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/team": {
      "get": {
        "tags": [
          "team"
        ],
        "summary": "List Team Members",
        "description": "List all team members of the active company.",
        "operationId": "list_team_members_api_v1_team_get",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/TeamMemberOut"
                  },
                  "title": "Response List Team Members Api V1 Team Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/team/{user_id}": {
      "get": {
        "tags": [
          "team"
        ],
        "summary": "Get Team Member",
        "description": "Retrieve details for a specific team member.",
        "operationId": "get_team_member_api_v1_team__user_id__get",
        "parameters": [
          {
            "name": "user_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "User Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TeamMemberOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "patch": {
        "tags": [
          "team"
        ],
        "summary": "Update Member Role",
        "description": "Update role for a team member. Audited mutation.",
        "operationId": "update_member_role_api_v1_team__user_id__patch",
        "parameters": [
          {
            "name": "user_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "User Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/UpdateMemberRoleRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TeamMemberOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "delete": {
        "tags": [
          "team"
        ],
        "summary": "Remove Team Member",
        "description": "Remove team member from company.\nCase A05: Blocks removal if member owns active cases or tasks unless reassigned.",
        "operationId": "remove_team_member_api_v1_team__user_id__delete",
        "parameters": [
          {
            "name": "user_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "User Id"
            }
          },
          {
            "name": "reassign_to",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string",
                  "format": "uuid"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Reassign To"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/RemoveMemberResponse"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/platform/tenants": {
      "get": {
        "tags": [
          "platform"
        ],
        "summary": "List Tenants",
        "description": "List all tenant companies across the system.",
        "operationId": "list_tenants_api_v1_platform_tenants_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "items": {
                    "$ref": "#/components/schemas/TenantOut"
                  },
                  "type": "array",
                  "title": "Response List Tenants Api V1 Platform Tenants Get"
                }
              }
            }
          }
        }
      },
      "post": {
        "tags": [
          "platform"
        ],
        "summary": "Create Tenant",
        "description": "Create a new tenant company with default settings and admin membership.",
        "operationId": "create_tenant_api_v1_platform_tenants_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/CreateTenantRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TenantOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/platform/tenants/{company_id}": {
      "get": {
        "tags": [
          "platform"
        ],
        "summary": "Get Tenant",
        "description": "Retrieve details for a specific tenant.",
        "operationId": "get_tenant_api_v1_platform_tenants__company_id__get",
        "parameters": [
          {
            "name": "company_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Company Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TenantOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/platform/tenants/{company_id}/impersonate": {
      "post": {
        "tags": [
          "platform"
        ],
        "summary": "Impersonate Tenant",
        "description": "Start time-boxed, audited impersonation of a tenant (Case A08).\nReturns an impersonation JWT with read-only viewer role by default and banner metadata.",
        "operationId": "impersonate_tenant_api_v1_platform_tenants__company_id__impersonate_post",
        "parameters": [
          {
            "name": "company_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Company Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ImpersonateTenantRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ImpersonateTenantResponse"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/audit": {
      "get": {
        "tags": [
          "audit"
        ],
        "summary": "List Audit Logs",
        "description": "Retrieve immutable audit logs scoped to active tenant (accessible by admin and viewer).",
        "operationId": "list_audit_logs_api_v1_audit_get",
        "parameters": [
          {
            "name": "limit",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 200,
              "minimum": 1,
              "default": 50,
              "title": "Limit"
            }
          },
          {
            "name": "entity_type",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Entity Type"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/AuditLogOut"
                  },
                  "title": "Response List Audit Logs Api V1 Audit Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors": {
      "get": {
        "tags": [
          "vendors"
        ],
        "summary": "List Vendors",
        "description": "List vendors for the current company.",
        "operationId": "list_vendors_api_v1_vendors_get",
        "parameters": [
          {
            "name": "q",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Search by name, GSTIN, or PAN",
              "title": "Q"
            },
            "description": "Search by name, GSTIN, or PAN"
          },
          {
            "name": "status",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by status",
              "title": "Status"
            },
            "description": "Filter by status"
          },
          {
            "name": "filing_frequency",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by filing frequency",
              "title": "Filing Frequency"
            },
            "description": "Filter by filing frequency"
          },
          {
            "name": "is_sensitive",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "boolean"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by sensitive flag",
              "title": "Is Sensitive"
            },
            "description": "Filter by sensitive flag"
          },
          {
            "name": "pan",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by PAN group",
              "title": "Pan"
            },
            "description": "Filter by PAN group"
          },
          {
            "name": "page",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 1,
              "default": 1,
              "title": "Page"
            }
          },
          {
            "name": "page_size",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 200,
              "minimum": 1,
              "default": 50,
              "title": "Page Size"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/VendorOut"
                  },
                  "title": "Response List Vendors Api V1 Vendors Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Create Vendor",
        "description": "Create a new vendor in the active company.",
        "operationId": "create_vendor_api_v1_vendors_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorCreate"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorDetailOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/{vendor_id}": {
      "get": {
        "tags": [
          "vendors"
        ],
        "summary": "Get Vendor",
        "description": "Get single vendor with full details and contacts.",
        "operationId": "get_vendor_api_v1_vendors__vendor_id__get",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorDetailOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "patch": {
        "tags": [
          "vendors"
        ],
        "summary": "Update Vendor",
        "description": "Update vendor attributes.",
        "operationId": "update_vendor_api_v1_vendors__vendor_id__patch",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorUpdate"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorDetailOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/{vendor_id}/status": {
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Update Vendor Status",
        "description": "Change vendor status with audit log.",
        "operationId": "update_vendor_status_api_v1_vendors__vendor_id__status_post",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorStatusUpdate"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorDetailOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/{vendor_id}/contacts": {
      "get": {
        "tags": [
          "vendors"
        ],
        "summary": "List Vendor Contacts",
        "description": "List contacts for a vendor with consents.",
        "operationId": "list_vendor_contacts_api_v1_vendors__vendor_id__contacts_get",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/VendorContactOut"
                  },
                  "title": "Response List Vendor Contacts Api V1 Vendors  Vendor Id  Contacts Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Create Vendor Contact",
        "description": "Add a contact to a vendor with validation and consent.",
        "operationId": "create_vendor_contact_api_v1_vendors__vendor_id__contacts_post",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorContactCreate"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorContactOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/{vendor_id}/contacts/{contact_id}": {
      "patch": {
        "tags": [
          "vendors"
        ],
        "summary": "Update Vendor Contact",
        "description": "Update a contact.\nF33: If phone is updated, previous consents are revoked, requiring fresh consent.",
        "operationId": "update_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__patch",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "contact_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Contact Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorContactUpdate"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorContactOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "delete": {
        "tags": [
          "vendors"
        ],
        "summary": "Delete Vendor Contact",
        "description": "Delete a contact.",
        "operationId": "delete_vendor_contact_api_v1_vendors__vendor_id__contacts__contact_id__delete",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "contact_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Contact Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "204": {
            "description": "Successful Response"
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/{vendor_id}/contacts/{contact_id}/consents": {
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Update Contact Consent",
        "description": "Update consent per channel (F03, F33).\nHonour opt-out immediately and permanently.",
        "operationId": "update_contact_consent_api_v1_vendors__vendor_id__contacts__contact_id__consents_post",
        "parameters": [
          {
            "name": "vendor_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Vendor Id"
            }
          },
          {
            "name": "contact_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Contact Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ConsentUpdateIn"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ContactConsentOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/import/preview": {
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Preview Vendor Import",
        "description": "Parse uploaded CSV or Excel file, validate rows, detect duplicates, and return preview.",
        "operationId": "preview_vendor_import_api_v1_vendors_import_preview_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "multipart/form-data": {
              "schema": {
                "$ref": "#/components/schemas/Body_preview_vendor_import_api_v1_vendors_import_preview_post"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorImportPreviewOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/import/commit": {
      "post": {
        "tags": [
          "vendors"
        ],
        "summary": "Commit Vendor Import",
        "description": "Commit valid rows from a previewed import session.",
        "operationId": "commit_vendor_import_api_v1_vendors_import_commit_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/VendorImportCommitIn"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VendorImportCommitOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/vendors/import/{import_id}/errors": {
      "get": {
        "tags": [
          "vendors"
        ],
        "summary": "Download Import Errors",
        "description": "Download CSV error report for a previewed import.",
        "operationId": "download_import_errors_api_v1_vendors_import__import_id__errors_get",
        "parameters": [
          {
            "name": "import_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "title": "Import Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads": {
      "post": {
        "tags": [
          "uploads"
        ],
        "summary": "Create Upload",
        "description": "Upload a books or GSTR-2B file.\nEnforces:\n- U08: Rejection of macro files (.xlsm), encrypted files, size limits.\n- U01: SHA256 duplicate rejection (same file, kind, period for company).\n- U02: Versioning for corrected files of the same period (supersedes old).",
        "operationId": "create_upload_api_v1_uploads_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "multipart/form-data": {
              "schema": {
                "$ref": "#/components/schemas/Body_create_upload_api_v1_uploads_post"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UploadOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "get": {
        "tags": [
          "uploads"
        ],
        "summary": "List Uploads",
        "description": "List uploads for current company with versions and status.",
        "operationId": "list_uploads_api_v1_uploads_get",
        "parameters": [
          {
            "name": "kind",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by 'books' or 'gstr2b'",
              "title": "Kind"
            },
            "description": "Filter by 'books' or 'gstr2b'"
          },
          {
            "name": "period",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Filter by period 'YYYY-MM-01'",
              "title": "Period"
            },
            "description": "Filter by period 'YYYY-MM-01'"
          },
          {
            "name": "page",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 1,
              "default": 1,
              "title": "Page"
            }
          },
          {
            "name": "page_size",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 200,
              "minimum": 1,
              "default": 50,
              "title": "Page Size"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/UploadOut"
                  },
                  "title": "Response List Uploads Api V1 Uploads Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads/{upload_id}": {
      "get": {
        "tags": [
          "uploads"
        ],
        "summary": "Get Upload",
        "description": "Get single upload detail.",
        "operationId": "get_upload_api_v1_uploads__upload_id__get",
        "parameters": [
          {
            "name": "upload_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Upload Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UploadOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads/{upload_id}/preview": {
      "get": {
        "tags": [
          "uploads"
        ],
        "summary": "Preview Upload",
        "description": "Parse uploaded file and generate validation preview (first 20 rows, errors, period match).",
        "operationId": "preview_upload_api_v1_uploads__upload_id__preview_get",
        "parameters": [
          {
            "name": "upload_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Upload Id"
            }
          },
          {
            "name": "sheet_name",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "description": "Target Excel sheet",
              "title": "Sheet Name"
            },
            "description": "Target Excel sheet"
          },
          {
            "name": "aggregate_vouchers",
            "in": "query",
            "required": false,
            "schema": {
              "type": "boolean",
              "description": "Aggregate lines by voucher (U10)",
              "default": true,
              "title": "Aggregate Vouchers"
            },
            "description": "Aggregate lines by voucher (U10)"
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UploadPreviewOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads/{upload_id}/parse": {
      "post": {
        "tags": [
          "uploads"
        ],
        "summary": "Parse And Commit Upload",
        "description": "Parse upload and commit rows to books_invoices or gstr2b_invoices.\nU14: Atomic commit. If parser fails, upload is marked failed and no partial rows persist.",
        "operationId": "parse_and_commit_upload_api_v1_uploads__upload_id__parse_post",
        "parameters": [
          {
            "name": "upload_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Upload Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/UploadParseCommitIn",
                "default": {
                  "aggregate_vouchers": true
                }
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UploadParseCommitOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads/{upload_id}/errors": {
      "get": {
        "tags": [
          "uploads"
        ],
        "summary": "Download Upload Errors",
        "description": "Download error CSV with U15 injection protection.",
        "operationId": "download_upload_errors_api_v1_uploads__upload_id__errors_get",
        "parameters": [
          {
            "name": "upload_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Upload Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/uploads/presets": {
      "get": {
        "tags": [
          "uploads"
        ],
        "summary": "List Presets",
        "description": "List column mapping presets.",
        "operationId": "list_presets_api_v1_uploads_presets_get",
        "parameters": [
          {
            "name": "kind",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Kind"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/MappingPresetOut"
                  },
                  "title": "Response List Presets Api V1 Uploads Presets Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "post": {
        "tags": [
          "uploads"
        ],
        "summary": "Create Preset",
        "description": "Save column mapping preset.",
        "operationId": "create_preset_api_v1_uploads_presets_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/MappingPresetCreate"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/MappingPresetOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/runs": {
      "post": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Create Recon Run",
        "description": "Launch a reconciliation run (or dry-run preview if dry_run=true per R40).",
        "operationId": "create_recon_run_api_v1_recon_runs_post",
        "parameters": [
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ReconRunCreateIn"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconRunOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "List Recon Runs",
        "operationId": "list_recon_runs_api_v1_recon_runs_get",
        "parameters": [
          {
            "name": "period",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string",
                  "format": "date"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Period"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/ReconRunOut"
                  },
                  "title": "Response List Recon Runs Api V1 Recon Runs Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/runs/{run_id}": {
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Get Recon Run",
        "operationId": "get_recon_run_api_v1_recon_runs__run_id__get",
        "parameters": [
          {
            "name": "run_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Run Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconRunOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/runs/{run_id}/diff": {
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Get Recon Run Diff",
        "description": "R34: Version diff between this run and the immediately preceding run for the same period.",
        "operationId": "get_recon_run_diff_api_v1_recon_runs__run_id__diff_get",
        "parameters": [
          {
            "name": "run_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Run Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconDiffOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/runs/{run_id}/results": {
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "List Recon Results",
        "description": "Server-side paginated & filtered reconciliation results (R36).",
        "operationId": "list_recon_results_api_v1_recon_runs__run_id__results_get",
        "parameters": [
          {
            "name": "run_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Run Id"
            }
          },
          {
            "name": "category",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Category"
            }
          },
          {
            "name": "vendor",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Vendor"
            }
          },
          {
            "name": "q",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Q"
            }
          },
          {
            "name": "reason",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Reason"
            }
          },
          {
            "name": "review_status",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Review Status"
            }
          },
          {
            "name": "group_by_vendor",
            "in": "query",
            "required": false,
            "schema": {
              "type": "boolean",
              "default": false,
              "title": "Group By Vendor"
            }
          },
          {
            "name": "page",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 1,
              "default": 1,
              "title": "Page"
            }
          },
          {
            "name": "page_size",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 200,
              "minimum": 1,
              "default": 50,
              "title": "Page Size"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconResultsPageOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/review": {
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Get Review Queue",
        "description": "Returns probable/mismatch pairs needing review (or from specified run).",
        "operationId": "get_review_queue_api_v1_recon_review_get",
        "parameters": [
          {
            "name": "run_id",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string",
                  "format": "uuid"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Run Id"
            }
          },
          {
            "name": "include_decided",
            "in": "query",
            "required": false,
            "schema": {
              "type": "boolean",
              "default": false,
              "title": "Include Decided"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "type": "array",
                  "items": {
                    "$ref": "#/components/schemas/ReconResultOut"
                  },
                  "title": "Response Get Review Queue Api V1 Recon Review Get"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/results/{result_id}/decision": {
      "post": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Submit Recon Decision",
        "description": "R33: Persist human decision (match, not_match, duplicate, cancelled) with audit log.",
        "operationId": "submit_recon_decision_api_v1_recon_results__result_id__decision_post",
        "parameters": [
          {
            "name": "result_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Result Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/ReconDecisionIn"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconDecisionOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/results/{result_id}/undo": {
      "post": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Undo Recon Decision",
        "description": "Undo a previously submitted review decision and revert status to pending.",
        "operationId": "undo_recon_decision_api_v1_recon_results__result_id__undo_post",
        "parameters": [
          {
            "name": "result_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Result Id"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ReconDecisionOut"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/recon/runs/{run_id}/export": {
      "get": {
        "tags": [
          "reconciliation"
        ],
        "summary": "Export Recon Results Xlsx",
        "description": "Export reconciliation results as .xlsx with U15 formula injection protection.",
        "operationId": "export_recon_results_xlsx_api_v1_recon_runs__run_id__export_get",
        "parameters": [
          {
            "name": "run_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Run Id"
            }
          },
          {
            "name": "category",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Category"
            }
          },
          {
            "name": "X-Company-Id",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Company-Id"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    }
  },
  "components": {
    "schemas": {
      "AcceptInviteRequest": {
        "properties": {
          "name": {
            "type": "string",
            "title": "Name"
          },
          "password": {
            "type": "string",
            "minLength": 8,
            "title": "Password"
          }
        },
        "type": "object",
        "required": [
          "name",
          "password"
        ],
        "title": "AcceptInviteRequest"
      },
      "AuditLogOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "actor_type": {
            "type": "string",
            "title": "Actor Type"
          },
          "actor_id": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Actor Id"
          },
          "action": {
            "type": "string",
            "title": "Action"
          },
          "entity_type": {
            "type": "string",
            "title": "Entity Type"
          },
          "entity_id": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Entity Id"
          },
          "before": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Before"
          },
          "after": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "After"
          },
          "ip": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Ip"
          },
          "user_agent": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "User Agent"
          },
          "request_id": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Request Id"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "actor_type",
          "action",
          "entity_type",
          "created_at"
        ],
        "title": "AuditLogOut"
      },
      "Body_create_upload_api_v1_uploads_post": {
        "properties": {
          "kind": {
            "type": "string",
            "title": "Kind",
            "description": "'books' or 'gstr2b'"
          },
          "period": {
            "type": "string",
            "title": "Period",
            "description": "First of month date, e.g. '2024-05-01'"
          },
          "file": {
            "type": "string",
            "contentMediaType": "application/octet-stream",
            "title": "File"
          }
        },
        "type": "object",
        "required": [
          "kind",
          "period",
          "file"
        ],
        "title": "Body_create_upload_api_v1_uploads_post"
      },
      "Body_preview_vendor_import_api_v1_vendors_import_preview_post": {
        "properties": {
          "file": {
            "type": "string",
            "contentMediaType": "application/octet-stream",
            "title": "File"
          }
        },
        "type": "object",
        "required": [
          "file"
        ],
        "title": "Body_preview_vendor_import_api_v1_vendors_import_preview_post"
      },
      "CompanyDetailsOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "legal_name": {
            "type": "string",
            "title": "Legal Name"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "fy_start_month": {
            "type": "integer",
            "title": "Fy Start Month"
          },
          "timezone": {
            "type": "string",
            "title": "Timezone"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "version": {
            "type": "integer",
            "title": "Version"
          },
          "settings": {
            "additionalProperties": true,
            "type": "object",
            "title": "Settings"
          },
          "feature_flags": {
            "additionalProperties": true,
            "type": "object",
            "title": "Feature Flags"
          }
        },
        "type": "object",
        "required": [
          "id",
          "name",
          "legal_name",
          "gstin",
          "pan",
          "fy_start_month",
          "timezone",
          "status",
          "version",
          "settings",
          "feature_flags"
        ],
        "title": "CompanyDetailsOut"
      },
      "CompanyMembershipOut": {
        "properties": {
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "legal_name": {
            "type": "string",
            "title": "Legal Name"
          },
          "role": {
            "type": "string",
            "title": "Role"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          }
        },
        "type": "object",
        "required": [
          "company_id",
          "name",
          "legal_name",
          "role",
          "status",
          "gstin"
        ],
        "title": "CompanyMembershipOut"
      },
      "ConsentUpdateIn": {
        "properties": {
          "channel": {
            "type": "string",
            "pattern": "^(whatsapp|email|voice|sms)$",
            "title": "Channel"
          },
          "status": {
            "type": "string",
            "pattern": "^(granted|revoked|unknown)$",
            "title": "Status"
          },
          "source": {
            "type": "string",
            "pattern": "^(import|vendor_reply|staff_entry|link_page)$",
            "title": "Source"
          },
          "evidence_ref": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Evidence Ref"
          }
        },
        "type": "object",
        "required": [
          "channel",
          "status",
          "source"
        ],
        "title": "ConsentUpdateIn"
      },
      "ContactConsentOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "channel": {
            "type": "string",
            "title": "Channel"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "source": {
            "type": "string",
            "title": "Source"
          },
          "granted_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Granted At"
          },
          "revoked_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Revoked At"
          },
          "evidence_ref": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Evidence Ref"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "channel",
          "status",
          "source",
          "created_at"
        ],
        "title": "ContactConsentOut"
      },
      "CreateInviteRequest": {
        "properties": {
          "email": {
            "type": "string",
            "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$",
            "title": "Email"
          },
          "role": {
            "type": "string",
            "pattern": "^(admin|accounts|purchase|viewer)$",
            "title": "Role"
          }
        },
        "type": "object",
        "required": [
          "email",
          "role"
        ],
        "title": "CreateInviteRequest"
      },
      "CreateTenantRequest": {
        "properties": {
          "name": {
            "type": "string",
            "title": "Name"
          },
          "legal_name": {
            "type": "string",
            "title": "Legal Name"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "plan_code": {
            "type": "string",
            "title": "Plan Code",
            "default": "growth"
          },
          "admin_email": {
            "type": "string",
            "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$",
            "title": "Admin Email"
          },
          "admin_name": {
            "type": "string",
            "title": "Admin Name"
          }
        },
        "type": "object",
        "required": [
          "name",
          "legal_name",
          "gstin",
          "pan",
          "admin_email",
          "admin_name"
        ],
        "title": "CreateTenantRequest"
      },
      "ForgotPasswordRequest": {
        "properties": {
          "email": {
            "type": "string",
            "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$",
            "title": "Email"
          }
        },
        "type": "object",
        "required": [
          "email"
        ],
        "title": "ForgotPasswordRequest"
      },
      "HTTPValidationError": {
        "properties": {
          "detail": {
            "items": {
              "$ref": "#/components/schemas/ValidationError"
            },
            "type": "array",
            "title": "Detail"
          }
        },
        "type": "object",
        "title": "HTTPValidationError"
      },
      "HealthResponse": {
        "properties": {
          "status": {
            "type": "string",
            "title": "Status"
          },
          "timestamp": {
            "type": "string",
            "title": "Timestamp"
          },
          "env": {
            "type": "string",
            "title": "Env"
          }
        },
        "type": "object",
        "required": [
          "status",
          "timestamp",
          "env"
        ],
        "title": "HealthResponse"
      },
      "ImpersonateTenantRequest": {
        "properties": {
          "reason": {
            "type": "string",
            "minLength": 10,
            "title": "Reason",
            "description": "Audit reason for impersonation"
          },
          "duration_minutes": {
            "type": "integer",
            "maximum": 240.0,
            "minimum": 5.0,
            "title": "Duration Minutes",
            "default": 60
          }
        },
        "type": "object",
        "required": [
          "reason"
        ],
        "title": "ImpersonateTenantRequest"
      },
      "ImpersonateTenantResponse": {
        "properties": {
          "impersonation_token": {
            "type": "string",
            "title": "Impersonation Token"
          },
          "expires_at": {
            "type": "string",
            "format": "date-time",
            "title": "Expires At"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "reason": {
            "type": "string",
            "title": "Reason"
          },
          "banner_message": {
            "type": "string",
            "title": "Banner Message"
          }
        },
        "type": "object",
        "required": [
          "impersonation_token",
          "expires_at",
          "company_id",
          "reason",
          "banner_message"
        ],
        "title": "ImpersonateTenantResponse"
      },
      "ImportRowErrorOut": {
        "properties": {
          "row_number": {
            "type": "integer",
            "title": "Row Number"
          },
          "column": {
            "type": "string",
            "title": "Column"
          },
          "message": {
            "type": "string",
            "title": "Message"
          },
          "raw_value": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Raw Value"
          }
        },
        "type": "object",
        "required": [
          "row_number",
          "column",
          "message"
        ],
        "title": "ImportRowErrorOut"
      },
      "InviteOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "email": {
            "type": "string",
            "title": "Email"
          },
          "role": {
            "type": "string",
            "title": "Role"
          },
          "expires_at": {
            "type": "string",
            "format": "date-time",
            "title": "Expires At"
          },
          "accepted_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Accepted At"
          },
          "invited_by": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Invited By"
          }
        },
        "type": "object",
        "required": [
          "id",
          "email",
          "role",
          "expires_at"
        ],
        "title": "InviteOut"
      },
      "LoginRequest": {
        "properties": {
          "email": {
            "type": "string",
            "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$",
            "title": "Email"
          },
          "password": {
            "type": "string",
            "title": "Password"
          },
          "totp_code": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Totp Code"
          }
        },
        "type": "object",
        "required": [
          "email",
          "password"
        ],
        "title": "LoginRequest"
      },
      "LoginResponse": {
        "properties": {
          "access_token": {
            "type": "string",
            "title": "Access Token"
          },
          "refresh_token": {
            "type": "string",
            "title": "Refresh Token"
          },
          "token_type": {
            "type": "string",
            "title": "Token Type",
            "default": "bearer"
          },
          "expires_in": {
            "type": "integer",
            "title": "Expires In",
            "default": 43200
          },
          "user": {
            "$ref": "#/components/schemas/UserProfileOut"
          },
          "active_company": {
            "$ref": "#/components/schemas/CompanyMembershipOut"
          },
          "requires_totp": {
            "type": "boolean",
            "title": "Requires Totp",
            "default": false
          }
        },
        "type": "object",
        "required": [
          "access_token",
          "refresh_token",
          "user",
          "active_company"
        ],
        "title": "LoginResponse"
      },
      "MappingPresetCreate": {
        "properties": {
          "kind": {
            "type": "string",
            "pattern": "^(books|gstr2b)$",
            "title": "Kind"
          },
          "name": {
            "type": "string",
            "maxLength": 128,
            "minLength": 1,
            "title": "Name"
          },
          "mapping": {
            "additionalProperties": true,
            "type": "object",
            "title": "Mapping"
          },
          "header_signature": {
            "type": "string",
            "title": "Header Signature"
          }
        },
        "type": "object",
        "required": [
          "kind",
          "name",
          "mapping",
          "header_signature"
        ],
        "title": "MappingPresetCreate"
      },
      "MappingPresetOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "kind": {
            "type": "string",
            "title": "Kind"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "mapping": {
            "additionalProperties": true,
            "type": "object",
            "title": "Mapping"
          },
          "header_signature": {
            "type": "string",
            "title": "Header Signature"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "kind",
          "name",
          "mapping",
          "header_signature",
          "created_at"
        ],
        "title": "MappingPresetOut"
      },
      "ReconDecisionIn": {
        "properties": {
          "decision": {
            "type": "string",
            "enum": [
              "match",
              "not_match",
              "duplicate",
              "cancelled"
            ],
            "title": "Decision"
          },
          "reason": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Reason"
          }
        },
        "type": "object",
        "required": [
          "decision"
        ],
        "title": "ReconDecisionIn"
      },
      "ReconDecisionOut": {
        "properties": {
          "result_id": {
            "type": "string",
            "format": "uuid",
            "title": "Result Id"
          },
          "decision": {
            "type": "string",
            "title": "Decision"
          },
          "review_status": {
            "type": "string",
            "title": "Review Status"
          },
          "decision_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Decision Id"
          },
          "persisted": {
            "type": "boolean",
            "title": "Persisted",
            "default": true
          }
        },
        "type": "object",
        "required": [
          "result_id",
          "decision",
          "review_status"
        ],
        "title": "ReconDecisionOut"
      },
      "ReconDiffOut": {
        "properties": {
          "run_id": {
            "type": "string",
            "format": "uuid",
            "title": "Run Id"
          },
          "previous_run_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Previous Run Id"
          },
          "current_2b_version": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Current 2B Version"
          },
          "previous_2b_version": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Previous 2B Version"
          },
          "newly_matched": {
            "type": "integer",
            "title": "Newly Matched",
            "default": 0
          },
          "newly_missing_in_2b": {
            "type": "integer",
            "title": "Newly Missing In 2B",
            "default": 0
          },
          "resolved_count": {
            "type": "integer",
            "title": "Resolved Count",
            "default": 0
          },
          "changed_items": {
            "items": {
              "additionalProperties": true,
              "type": "object"
            },
            "type": "array",
            "title": "Changed Items"
          }
        },
        "type": "object",
        "required": [
          "run_id"
        ],
        "title": "ReconDiffOut"
      },
      "ReconInvoiceSnapshot": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "inv_no_raw": {
            "type": "string",
            "title": "Inv No Raw"
          },
          "inv_no_norm": {
            "type": "string",
            "title": "Inv No Norm"
          },
          "inv_date": {
            "type": "string",
            "format": "date",
            "title": "Inv Date"
          },
          "taxable": {
            "type": "string",
            "title": "Taxable"
          },
          "igst": {
            "type": "string",
            "title": "Igst"
          },
          "cgst": {
            "type": "string",
            "title": "Cgst"
          },
          "sgst": {
            "type": "string",
            "title": "Sgst"
          },
          "cess": {
            "type": "string",
            "title": "Cess"
          },
          "total": {
            "type": "string",
            "title": "Total"
          },
          "doc_type": {
            "type": "string",
            "title": "Doc Type"
          },
          "pos": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Pos"
          },
          "reverse_charge": {
            "type": "boolean",
            "title": "Reverse Charge",
            "default": false
          }
        },
        "type": "object",
        "required": [
          "id",
          "gstin",
          "pan",
          "inv_no_raw",
          "inv_no_norm",
          "inv_date",
          "taxable",
          "igst",
          "cgst",
          "sgst",
          "cess",
          "total",
          "doc_type"
        ],
        "title": "ReconInvoiceSnapshot"
      },
      "ReconResultOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "run_id": {
            "type": "string",
            "format": "uuid",
            "title": "Run Id"
          },
          "books_invoice_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Books Invoice Id"
          },
          "gstr2b_invoice_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Gstr2B Invoice Id"
          },
          "category": {
            "type": "string",
            "title": "Category"
          },
          "reasons": {
            "items": {
              "type": "string"
            },
            "type": "array",
            "title": "Reasons"
          },
          "score": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Score"
          },
          "pass_no": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Pass No"
          },
          "diff": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Diff"
          },
          "review_status": {
            "type": "string",
            "title": "Review Status",
            "default": "none"
          },
          "reviewed_by": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Reviewed By"
          },
          "reviewed_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Reviewed At"
          },
          "vendor_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Vendor Name"
          },
          "books_invoice": {
            "anyOf": [
              {
                "$ref": "#/components/schemas/ReconInvoiceSnapshot"
              },
              {
                "type": "null"
              }
            ]
          },
          "gstr2b_invoice": {
            "anyOf": [
              {
                "$ref": "#/components/schemas/ReconInvoiceSnapshot"
              },
              {
                "type": "null"
              }
            ]
          }
        },
        "type": "object",
        "required": [
          "id",
          "run_id",
          "category"
        ],
        "title": "ReconResultOut"
      },
      "ReconResultsPageOut": {
        "properties": {
          "items": {
            "items": {
              "$ref": "#/components/schemas/ReconResultOut"
            },
            "type": "array",
            "title": "Items"
          },
          "total": {
            "type": "integer",
            "title": "Total"
          },
          "page": {
            "type": "integer",
            "title": "Page"
          },
          "page_size": {
            "type": "integer",
            "title": "Page Size"
          },
          "total_pages": {
            "type": "integer",
            "title": "Total Pages"
          },
          "grouped_by_vendor": {
            "anyOf": [
              {
                "items": {
                  "$ref": "#/components/schemas/VendorGroupSummaryOut"
                },
                "type": "array"
              },
              {
                "type": "null"
              }
            ],
            "title": "Grouped By Vendor"
          }
        },
        "type": "object",
        "required": [
          "items",
          "total",
          "page",
          "page_size",
          "total_pages"
        ],
        "title": "ReconResultsPageOut"
      },
      "ReconRunCreateIn": {
        "properties": {
          "period": {
            "type": "string",
            "format": "date",
            "title": "Period"
          },
          "books_upload_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Books Upload Id"
          },
          "gstr2b_upload_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Gstr2B Upload Id"
          },
          "dry_run": {
            "type": "boolean",
            "title": "Dry Run",
            "default": false
          },
          "use_posting_date_fallback": {
            "type": "boolean",
            "title": "Use Posting Date Fallback",
            "default": false
          }
        },
        "type": "object",
        "required": [
          "period"
        ],
        "title": "ReconRunCreateIn"
      },
      "ReconRunOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "period": {
            "type": "string",
            "format": "date",
            "title": "Period"
          },
          "books_upload_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Books Upload Id"
          },
          "gstr2b_upload_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Gstr2B Upload Id"
          },
          "books_upload_version": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Books Upload Version"
          },
          "gstr2b_upload_version": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Gstr2B Upload Version"
          },
          "settings_snapshot": {
            "additionalProperties": true,
            "type": "object",
            "title": "Settings Snapshot"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "summary": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Summary"
          },
          "started_at": {
            "type": "string",
            "format": "date-time",
            "title": "Started At"
          },
          "finished_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Finished At"
          },
          "triggered_by": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Triggered By"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          },
          "dry_run": {
            "type": "boolean",
            "title": "Dry Run",
            "default": false
          },
          "dry_run_results": {
            "anyOf": [
              {
                "items": {
                  "$ref": "#/components/schemas/ReconResultOut"
                },
                "type": "array"
              },
              {
                "type": "null"
              }
            ],
            "title": "Dry Run Results"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "period",
          "status",
          "started_at",
          "created_at"
        ],
        "title": "ReconRunOut"
      },
      "RefreshRequest": {
        "properties": {
          "refresh_token": {
            "type": "string",
            "title": "Refresh Token"
          }
        },
        "type": "object",
        "required": [
          "refresh_token"
        ],
        "title": "RefreshRequest"
      },
      "RefreshResponse": {
        "properties": {
          "access_token": {
            "type": "string",
            "title": "Access Token"
          },
          "expires_in": {
            "type": "integer",
            "title": "Expires In",
            "default": 43200
          }
        },
        "type": "object",
        "required": [
          "access_token"
        ],
        "title": "RefreshResponse"
      },
      "RemoveMemberResponse": {
        "properties": {
          "success": {
            "type": "boolean",
            "title": "Success"
          },
          "reassigned": {
            "type": "boolean",
            "title": "Reassigned",
            "default": false
          },
          "message": {
            "type": "string",
            "title": "Message"
          }
        },
        "type": "object",
        "required": [
          "success",
          "message"
        ],
        "title": "RemoveMemberResponse"
      },
      "ResetPasswordRequest": {
        "properties": {
          "token": {
            "type": "string",
            "title": "Token"
          },
          "new_password": {
            "type": "string",
            "minLength": 8,
            "title": "New Password"
          }
        },
        "type": "object",
        "required": [
          "token",
          "new_password"
        ],
        "title": "ResetPasswordRequest"
      },
      "SwitchCompanyResponse": {
        "properties": {
          "access_token": {
            "type": "string",
            "title": "Access Token"
          },
          "active_company": {
            "$ref": "#/components/schemas/CompanyMembershipOut"
          }
        },
        "type": "object",
        "required": [
          "access_token",
          "active_company"
        ],
        "title": "SwitchCompanyResponse"
      },
      "TeamMemberOut": {
        "properties": {
          "user_id": {
            "type": "string",
            "format": "uuid",
            "title": "User Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "email": {
            "type": "string",
            "title": "Email"
          },
          "phone": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Phone"
          },
          "role": {
            "type": "string",
            "title": "Role"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          }
        },
        "type": "object",
        "required": [
          "user_id",
          "name",
          "email",
          "role",
          "status",
          "created_at"
        ],
        "title": "TeamMemberOut"
      },
      "TenantOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "legal_name": {
            "type": "string",
            "title": "Legal Name"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "version": {
            "type": "integer",
            "title": "Version"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "name",
          "legal_name",
          "gstin",
          "pan",
          "status",
          "version",
          "created_at"
        ],
        "title": "TenantOut"
      },
      "TotpSetupResponse": {
        "properties": {
          "secret": {
            "type": "string",
            "title": "Secret"
          },
          "otpauth_url": {
            "type": "string",
            "title": "Otpauth Url"
          }
        },
        "type": "object",
        "required": [
          "secret",
          "otpauth_url"
        ],
        "title": "TotpSetupResponse"
      },
      "TotpVerifyRequest": {
        "properties": {
          "code": {
            "type": "string",
            "maxLength": 6,
            "minLength": 6,
            "title": "Code"
          }
        },
        "type": "object",
        "required": [
          "code"
        ],
        "title": "TotpVerifyRequest"
      },
      "UpdateCompanyRequest": {
        "properties": {
          "name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Name"
          },
          "legal_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Legal Name"
          },
          "settings": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Settings"
          },
          "feature_flags": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Feature Flags"
          }
        },
        "type": "object",
        "title": "UpdateCompanyRequest"
      },
      "UpdateMemberRoleRequest": {
        "properties": {
          "role": {
            "type": "string",
            "pattern": "^(admin|accounts|purchase|viewer)$",
            "title": "Role"
          }
        },
        "type": "object",
        "required": [
          "role"
        ],
        "title": "UpdateMemberRoleRequest"
      },
      "UploadOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "kind": {
            "type": "string",
            "title": "Kind"
          },
          "period": {
            "type": "string",
            "format": "date",
            "title": "Period"
          },
          "source_format": {
            "type": "string",
            "title": "Source Format"
          },
          "file_path": {
            "type": "string",
            "title": "File Path"
          },
          "sha256": {
            "type": "string",
            "title": "Sha256"
          },
          "size_bytes": {
            "type": "integer",
            "title": "Size Bytes"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "version": {
            "type": "integer",
            "title": "Version"
          },
          "supersedes_upload_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Supersedes Upload Id"
          },
          "row_count": {
            "anyOf": [
              {
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "title": "Row Count"
          },
          "error_summary": {
            "anyOf": [
              {
                "additionalProperties": true,
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Error Summary"
          },
          "uploaded_by": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Uploaded By"
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          },
          "updated_at": {
            "type": "string",
            "format": "date-time",
            "title": "Updated At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "kind",
          "period",
          "source_format",
          "file_path",
          "sha256",
          "size_bytes",
          "status",
          "version",
          "created_at",
          "updated_at"
        ],
        "title": "UploadOut"
      },
      "UploadParseCommitIn": {
        "properties": {
          "sheet_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Sheet Name"
          },
          "custom_mapping": {
            "anyOf": [
              {
                "additionalProperties": {
                  "type": "integer"
                },
                "type": "object"
              },
              {
                "type": "null"
              }
            ],
            "title": "Custom Mapping"
          },
          "aggregate_vouchers": {
            "type": "boolean",
            "title": "Aggregate Vouchers",
            "default": true
          }
        },
        "type": "object",
        "title": "UploadParseCommitIn"
      },
      "UploadParseCommitOut": {
        "properties": {
          "upload_id": {
            "type": "string",
            "format": "uuid",
            "title": "Upload Id"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "row_count": {
            "type": "integer",
            "title": "Row Count"
          },
          "valid_count": {
            "type": "integer",
            "title": "Valid Count"
          },
          "error_count": {
            "type": "integer",
            "title": "Error Count"
          },
          "message": {
            "type": "string",
            "title": "Message"
          }
        },
        "type": "object",
        "required": [
          "upload_id",
          "status",
          "row_count",
          "valid_count",
          "error_count",
          "message"
        ],
        "title": "UploadParseCommitOut"
      },
      "UploadPreviewOut": {
        "properties": {
          "upload_id": {
            "type": "string",
            "format": "uuid",
            "title": "Upload Id"
          },
          "kind": {
            "type": "string",
            "title": "Kind"
          },
          "period": {
            "type": "string",
            "format": "date",
            "title": "Period"
          },
          "detected_period": {
            "anyOf": [
              {
                "type": "string",
                "format": "date"
              },
              {
                "type": "null"
              }
            ],
            "title": "Detected Period"
          },
          "period_matches": {
            "type": "boolean",
            "title": "Period Matches"
          },
          "period_mismatch_message": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Period Mismatch Message"
          },
          "total_rows": {
            "type": "integer",
            "title": "Total Rows"
          },
          "valid_rows_count": {
            "type": "integer",
            "title": "Valid Rows Count"
          },
          "error_rows_count": {
            "type": "integer",
            "title": "Error Rows Count"
          },
          "missing_gstin_count": {
            "type": "integer",
            "title": "Missing Gstin Count",
            "default": 0
          },
          "voucher_aggregated_count": {
            "type": "integer",
            "title": "Voucher Aggregated Count",
            "default": 0
          },
          "available_sheets": {
            "items": {
              "type": "string"
            },
            "type": "array",
            "title": "Available Sheets",
            "default": []
          },
          "detected_sheet": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Detected Sheet"
          },
          "preview_rows": {
            "items": {
              "additionalProperties": true,
              "type": "object"
            },
            "type": "array",
            "title": "Preview Rows"
          },
          "errors": {
            "items": {
              "$ref": "#/components/schemas/UploadRowErrorOut"
            },
            "type": "array",
            "title": "Errors"
          }
        },
        "type": "object",
        "required": [
          "upload_id",
          "kind",
          "period",
          "period_matches",
          "total_rows",
          "valid_rows_count",
          "error_rows_count",
          "preview_rows",
          "errors"
        ],
        "title": "UploadPreviewOut"
      },
      "UploadRowErrorOut": {
        "properties": {
          "row_number": {
            "type": "integer",
            "title": "Row Number"
          },
          "column": {
            "type": "string",
            "title": "Column"
          },
          "message": {
            "type": "string",
            "title": "Message"
          },
          "raw_value": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Raw Value"
          }
        },
        "type": "object",
        "required": [
          "row_number",
          "column",
          "message"
        ],
        "title": "UploadRowErrorOut"
      },
      "UserProfileOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "email": {
            "type": "string",
            "title": "Email"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "phone": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Phone"
          },
          "language": {
            "type": "string",
            "title": "Language",
            "default": "en"
          },
          "avatar_url": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Avatar Url"
          },
          "role": {
            "type": "string",
            "title": "Role"
          },
          "is_platform_admin": {
            "type": "boolean",
            "title": "Is Platform Admin",
            "default": false
          },
          "is_impersonating": {
            "type": "boolean",
            "title": "Is Impersonating",
            "default": false
          },
          "impersonation_reason": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Impersonation Reason"
          }
        },
        "type": "object",
        "required": [
          "id",
          "email",
          "name",
          "role"
        ],
        "title": "UserProfileOut"
      },
      "ValidationError": {
        "properties": {
          "loc": {
            "items": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "integer"
                }
              ]
            },
            "type": "array",
            "title": "Location"
          },
          "msg": {
            "type": "string",
            "title": "Message"
          },
          "type": {
            "type": "string",
            "title": "Error Type"
          },
          "input": {
            "title": "Input"
          },
          "ctx": {
            "type": "object",
            "title": "Context"
          }
        },
        "type": "object",
        "required": [
          "loc",
          "msg",
          "type"
        ],
        "title": "ValidationError"
      },
      "VendorContactCreate": {
        "properties": {
          "kind": {
            "type": "string",
            "pattern": "^(whatsapp|phone|email)$",
            "title": "Kind"
          },
          "value": {
            "type": "string",
            "title": "Value"
          },
          "person_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Person Name"
          },
          "role": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Role"
          },
          "is_primary": {
            "type": "boolean",
            "title": "Is Primary",
            "default": false
          },
          "consent_source": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Consent Source",
            "default": "staff_entry"
          }
        },
        "type": "object",
        "required": [
          "kind",
          "value"
        ],
        "title": "VendorContactCreate"
      },
      "VendorContactOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "vendor_id": {
            "type": "string",
            "format": "uuid",
            "title": "Vendor Id"
          },
          "kind": {
            "type": "string",
            "title": "Kind"
          },
          "value": {
            "type": "string",
            "title": "Value"
          },
          "person_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Person Name"
          },
          "role": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Role"
          },
          "is_primary": {
            "type": "boolean",
            "title": "Is Primary"
          },
          "is_valid": {
            "type": "boolean",
            "title": "Is Valid"
          },
          "invalid_reason": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Invalid Reason"
          },
          "last_verified_at": {
            "anyOf": [
              {
                "type": "string",
                "format": "date-time"
              },
              {
                "type": "null"
              }
            ],
            "title": "Last Verified At"
          },
          "consents": {
            "items": {
              "$ref": "#/components/schemas/ContactConsentOut"
            },
            "type": "array",
            "title": "Consents",
            "default": []
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          },
          "updated_at": {
            "type": "string",
            "format": "date-time",
            "title": "Updated At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "vendor_id",
          "kind",
          "value",
          "is_primary",
          "is_valid",
          "created_at",
          "updated_at"
        ],
        "title": "VendorContactOut"
      },
      "VendorContactUpdate": {
        "properties": {
          "kind": {
            "anyOf": [
              {
                "type": "string",
                "pattern": "^(whatsapp|phone|email)$"
              },
              {
                "type": "null"
              }
            ],
            "title": "Kind"
          },
          "value": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Value"
          },
          "person_name": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Person Name"
          },
          "role": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Role"
          },
          "is_primary": {
            "anyOf": [
              {
                "type": "boolean"
              },
              {
                "type": "null"
              }
            ],
            "title": "Is Primary"
          },
          "is_valid": {
            "anyOf": [
              {
                "type": "boolean"
              },
              {
                "type": "null"
              }
            ],
            "title": "Is Valid"
          },
          "invalid_reason": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Invalid Reason"
          }
        },
        "type": "object",
        "title": "VendorContactUpdate"
      },
      "VendorCreate": {
        "properties": {
          "name": {
            "type": "string",
            "maxLength": 255,
            "minLength": 1,
            "title": "Name"
          },
          "gstin": {
            "type": "string",
            "maxLength": 15,
            "minLength": 15,
            "title": "Gstin"
          },
          "filing_frequency": {
            "type": "string",
            "title": "Filing Frequency",
            "default": "monthly"
          },
          "preferred_language": {
            "type": "string",
            "title": "Preferred Language",
            "default": "en"
          },
          "is_sensitive": {
            "type": "boolean",
            "title": "Is Sensitive",
            "default": false
          },
          "owner_user_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Owner User Id"
          },
          "notes": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Notes"
          },
          "primary_contact": {
            "anyOf": [
              {
                "$ref": "#/components/schemas/VendorContactCreate"
              },
              {
                "type": "null"
              }
            ]
          }
        },
        "type": "object",
        "required": [
          "name",
          "gstin"
        ],
        "title": "VendorCreate"
      },
      "VendorDetailOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "state_code": {
            "type": "string",
            "title": "State Code"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "filing_frequency": {
            "type": "string",
            "title": "Filing Frequency"
          },
          "preferred_language": {
            "type": "string",
            "title": "Preferred Language"
          },
          "is_sensitive": {
            "type": "boolean",
            "title": "Is Sensitive"
          },
          "owner_user_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Owner User Id"
          },
          "notes": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Notes"
          },
          "contact_status": {
            "type": "string",
            "title": "Contact Status",
            "default": "has_valid_contact"
          },
          "contacts": {
            "items": {
              "$ref": "#/components/schemas/VendorContactOut"
            },
            "type": "array",
            "title": "Contacts",
            "default": []
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          },
          "updated_at": {
            "type": "string",
            "format": "date-time",
            "title": "Updated At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "name",
          "gstin",
          "pan",
          "state_code",
          "status",
          "filing_frequency",
          "preferred_language",
          "is_sensitive",
          "created_at",
          "updated_at"
        ],
        "title": "VendorDetailOut"
      },
      "VendorGroupSummaryOut": {
        "properties": {
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "vendor_name": {
            "type": "string",
            "title": "Vendor Name"
          },
          "row_count": {
            "type": "integer",
            "title": "Row Count"
          },
          "total_taxable": {
            "type": "string",
            "title": "Total Taxable"
          },
          "total_itc": {
            "type": "string",
            "title": "Total Itc"
          },
          "total_amount": {
            "type": "string",
            "title": "Total Amount"
          }
        },
        "type": "object",
        "required": [
          "gstin",
          "pan",
          "vendor_name",
          "row_count",
          "total_taxable",
          "total_itc",
          "total_amount"
        ],
        "title": "VendorGroupSummaryOut"
      },
      "VendorImportCommitIn": {
        "properties": {
          "import_id": {
            "type": "string",
            "title": "Import Id"
          }
        },
        "type": "object",
        "required": [
          "import_id"
        ],
        "title": "VendorImportCommitIn"
      },
      "VendorImportCommitOut": {
        "properties": {
          "imported_count": {
            "type": "integer",
            "title": "Imported Count"
          },
          "skipped_count": {
            "type": "integer",
            "title": "Skipped Count"
          },
          "total_processed": {
            "type": "integer",
            "title": "Total Processed"
          },
          "message": {
            "type": "string",
            "title": "Message"
          }
        },
        "type": "object",
        "required": [
          "imported_count",
          "skipped_count",
          "total_processed",
          "message"
        ],
        "title": "VendorImportCommitOut"
      },
      "VendorImportPreviewOut": {
        "properties": {
          "import_id": {
            "type": "string",
            "title": "Import Id"
          },
          "total_rows": {
            "type": "integer",
            "title": "Total Rows"
          },
          "valid_rows_count": {
            "type": "integer",
            "title": "Valid Rows Count"
          },
          "error_rows_count": {
            "type": "integer",
            "title": "Error Rows Count"
          },
          "duplicate_rows_count": {
            "type": "integer",
            "title": "Duplicate Rows Count"
          },
          "pan_groups_count": {
            "type": "integer",
            "title": "Pan Groups Count"
          },
          "preview_rows": {
            "items": {
              "additionalProperties": true,
              "type": "object"
            },
            "type": "array",
            "title": "Preview Rows"
          },
          "errors": {
            "items": {
              "$ref": "#/components/schemas/ImportRowErrorOut"
            },
            "type": "array",
            "title": "Errors"
          }
        },
        "type": "object",
        "required": [
          "import_id",
          "total_rows",
          "valid_rows_count",
          "error_rows_count",
          "duplicate_rows_count",
          "pan_groups_count",
          "preview_rows",
          "errors"
        ],
        "title": "VendorImportPreviewOut"
      },
      "VendorOut": {
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "title": "Id"
          },
          "company_id": {
            "type": "string",
            "format": "uuid",
            "title": "Company Id"
          },
          "name": {
            "type": "string",
            "title": "Name"
          },
          "gstin": {
            "type": "string",
            "title": "Gstin"
          },
          "pan": {
            "type": "string",
            "title": "Pan"
          },
          "state_code": {
            "type": "string",
            "title": "State Code"
          },
          "status": {
            "type": "string",
            "title": "Status"
          },
          "filing_frequency": {
            "type": "string",
            "title": "Filing Frequency"
          },
          "preferred_language": {
            "type": "string",
            "title": "Preferred Language"
          },
          "is_sensitive": {
            "type": "boolean",
            "title": "Is Sensitive"
          },
          "owner_user_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Owner User Id"
          },
          "contact_status": {
            "type": "string",
            "title": "Contact Status",
            "default": "has_valid_contact"
          },
          "contacts_count": {
            "type": "integer",
            "title": "Contacts Count",
            "default": 0
          },
          "open_cases_count": {
            "type": "integer",
            "title": "Open Cases Count",
            "default": 0
          },
          "created_at": {
            "type": "string",
            "format": "date-time",
            "title": "Created At"
          },
          "updated_at": {
            "type": "string",
            "format": "date-time",
            "title": "Updated At"
          }
        },
        "type": "object",
        "required": [
          "id",
          "company_id",
          "name",
          "gstin",
          "pan",
          "state_code",
          "status",
          "filing_frequency",
          "preferred_language",
          "is_sensitive",
          "created_at",
          "updated_at"
        ],
        "title": "VendorOut"
      },
      "VendorStatusUpdate": {
        "properties": {
          "status": {
            "type": "string",
            "pattern": "^(active|composition|unregistered|gstin_inactive|blocked)$",
            "title": "Status"
          },
          "reason": {
            "type": "string",
            "maxLength": 255,
            "minLength": 3,
            "title": "Reason"
          }
        },
        "type": "object",
        "required": [
          "status",
          "reason"
        ],
        "title": "VendorStatusUpdate"
      },
      "VendorUpdate": {
        "properties": {
          "name": {
            "anyOf": [
              {
                "type": "string",
                "maxLength": 255,
                "minLength": 1
              },
              {
                "type": "null"
              }
            ],
            "title": "Name"
          },
          "filing_frequency": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Filing Frequency"
          },
          "preferred_language": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Preferred Language"
          },
          "is_sensitive": {
            "anyOf": [
              {
                "type": "boolean"
              },
              {
                "type": "null"
              }
            ],
            "title": "Is Sensitive"
          },
          "owner_user_id": {
            "anyOf": [
              {
                "type": "string",
                "format": "uuid"
              },
              {
                "type": "null"
              }
            ],
            "title": "Owner User Id"
          },
          "notes": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Notes"
          }
        },
        "type": "object",
        "title": "VendorUpdate"
      }
    }
  }
}
```
