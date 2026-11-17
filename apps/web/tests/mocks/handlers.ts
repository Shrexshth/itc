/**
 * MSW HTTP Handlers for 7teen ITC Follow-up Portal.
 * Active strictly when NEXT_PUBLIC_MOCKS=1.
 */
import { http, HttpResponse } from "msw";
import {
  mockDashboardData,
  mockUploads,
  mockReconResults,
  mockCases,
  mockInboxThreads,
  mockVendors,
  mockProofRecords,
} from "./data";

export const handlers = [
  // Dashboard
  http.get("*/api/v1/dashboard", () => {
    return HttpResponse.json(mockDashboardData);
  }),

  // Uploads
  http.get("*/api/v1/uploads", () => {
    return HttpResponse.json({ items: mockUploads, total: mockUploads.length });
  }),

  // Reconciliation Results
  http.get("*/api/v1/recon/runs/:runId/results", () => {
    return HttpResponse.json(mockReconResults);
  }),

  // Follow-up Cases
  http.get("*/api/v1/cases", () => {
    return HttpResponse.json({ items: mockCases, total: mockCases.length });
  }),

  http.get("*/api/v1/cases/:id", ({ params }) => {
    const item = mockCases.find((c) => c.id === params.id) || mockCases[0];
    return HttpResponse.json(item);
  }),

  // Inbox
  http.get("*/api/v1/inbox", () => {
    return HttpResponse.json({ items: mockInboxThreads, total: mockInboxThreads.length });
  }),

  // Vendors
  http.get("*/api/v1/vendors", () => {
    return HttpResponse.json({ items: mockVendors, total: mockVendors.length });
  }),

  http.get("*/api/v1/vendors/:id", ({ params }) => {
    const item = mockVendors.find((v) => v.id === params.id) || mockVendors[0];
    return HttpResponse.json(item);
  }),

  // Proof Vault
  http.get("*/api/v1/proof", () => {
    return HttpResponse.json({ items: mockProofRecords, total: mockProofRecords.length });
  }),

  // Public vendor link
  http.get("*/api/v1/public/v/:token", () => {
    return HttpResponse.json({
      valid: true,
      companyName: "Acme Retail India Pvt Ltd",
      vendorName: "Shree Ganesh Logistics Solutions",
      invoices: [
        { invoiceNo: "SGL/2026/89", date: "2026-11-04", taxable: 500000, tax: 90000, total: 590000 },
        { invoiceNo: "SGL/2026/92", date: "2026-11-08", taxable: 800000, tax: 144000, total: 944000 },
        { invoiceNo: "SGL/2026/97", date: "2026-11-12", taxable: 480000, tax: 86000, total: 566000 },
      ],
      totalItc: 320000,
    });
  }),
];
