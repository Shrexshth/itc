/**
 * Authentication and Session Management Client per Sections 7.1, 7.2, and 8.0 of MASTER.md.
 */

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface UserProfile {
  id: string;
  email: string;
  name: string;
  phone?: string | null;
  language: string;
  role: string;
  is_platform_admin?: boolean;
  is_impersonating?: boolean;
  impersonation_reason?: string | null;
}

export interface ActiveCompany {
  company_id: string;
  name: string;
  legal_name: string;
  role: string;
  status: string;
  gstin: string;
}

export interface LoginResult {
  requires_totp: boolean;
  success: boolean;
  error?: string;
  retry_after?: number;
}

class AuthService {
  private tokenKey = "7teen_access_token";
  private refreshKey = "7teen_refresh_token";
  private userKey = "7teen_user";
  private companyKey = "7teen_active_company";

  getAccessToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(this.tokenKey);
  }

  getRefreshToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(this.refreshKey);
  }

  getActiveCompany(): ActiveCompany | null {
    if (typeof window === "undefined") return null;
    const val = localStorage.getItem(this.companyKey);
    return val ? JSON.parse(val) : null;
  }

  getUser(): UserProfile | null {
    if (typeof window === "undefined") return null;
    const val = localStorage.getItem(this.userKey);
    return val ? JSON.parse(val) : null;
  }

  getAuthHeaders(): Record<string, string> {
    const token = this.getAccessToken();
    const comp = this.getActiveCompany();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    if (comp) {
      headers["X-Company-Id"] = comp.company_id;
    }
    return headers;
  }

  async login(
    email: string,
    password: string,
    totpCode?: string
  ): Promise<LoginResult> {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email,
          password,
          totp_code: totpCode || null,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        const retryAfter = res.headers.get("Retry-After");
        return {
          success: false,
          requires_totp: false,
          error: data?.error?.message || "Login failed",
          retry_after: retryAfter ? parseInt(retryAfter, 10) : undefined,
        };
      }

      if (data.requires_totp) {
        return {
          success: false,
          requires_totp: true,
        };
      }

      // Save session
      localStorage.setItem(this.tokenKey, data.access_token);
      localStorage.setItem(this.refreshKey, data.refresh_token);
      localStorage.setItem(this.userKey, JSON.stringify(data.user));
      localStorage.setItem(
        this.companyKey,
        JSON.stringify(data.active_company)
      );

      return {
        success: true,
        requires_totp: false,
      };
    } catch (err: any) {
      return {
        success: false,
        requires_totp: false,
        error: err.message || "Network error. Please try again.",
      };
    }
  }

  async switchCompany(companyId: string): Promise<boolean> {
    const token = this.getAccessToken();
    if (!token) return false;

    try {
      const res = await fetch(
        `${API_BASE_URL}/api/v1/companies/${companyId}/switch`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!res.ok) return false;

      const data = await res.json();
      localStorage.setItem(this.tokenKey, data.access_token);
      localStorage.setItem(
        this.companyKey,
        JSON.stringify(data.active_company)
      );
      return true;
    } catch {
      return false;
    }
  }

  logout(): void {
    if (typeof window === "undefined") return;
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.refreshKey);
    localStorage.removeItem(this.userKey);
    localStorage.removeItem(this.companyKey);
    window.location.href = "/login";
  }
}

export const authService = new AuthService();
