/**
 * RegSentry — API Client
 * Handles all communication with the FastAPI backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface ApiOptions {
  method?: string;
  body?: any;
  headers?: Record<string, string>;
  isFormData?: boolean;
}

class ApiClient {
  private getToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('regsentry_token');
  }

  private getHeaders(isFormData = false): Record<string, string> {
    const headers: Record<string, string> = {};
    const token = this.getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;
    if (!isFormData) headers['Content-Type'] = 'application/json';
    return headers;
  }

  async request<T = any>(endpoint: string, options: ApiOptions = {}): Promise<T> {
    const { method = 'GET', body, isFormData = false } = options;

    const config: RequestInit = {
      method,
      headers: this.getHeaders(isFormData),
    };

    if (body) {
      config.body = isFormData ? body : JSON.stringify(body);
    }

    const response = await fetch(`${API_BASE}${endpoint}`, config);

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    if (response.status === 204) return null as T;
    return response.json();
  }

  // Auth
  async signup(data: { company_name: string; email: string; password: string; full_name?: string }) {
    const result = await this.request('/api/auth/signup', { method: 'POST', body: data });
    if (result.access_token) {
      localStorage.setItem('regsentry_token', result.access_token);
      localStorage.setItem('regsentry_user', JSON.stringify(result.user));
    }
    return result;
  }

  async login(data: { email: string; password: string }) {
    const result = await this.request('/api/auth/login', { method: 'POST', body: data });
    if (result.access_token) {
      localStorage.setItem('regsentry_token', result.access_token);
      localStorage.setItem('regsentry_user', JSON.stringify(result.user));
    }
    return result;
  }

  async getMe() {
    return this.request('/api/auth/me');
  }

  logout() {
    localStorage.removeItem('regsentry_token');
    localStorage.removeItem('regsentry_user');
    window.location.href = '/login';
  }

  // Documents
  async uploadDocument(file: File, name?: string, description?: string) {
    const formData = new FormData();
    formData.append('file', file);
    if (name) formData.append('name', name);
    if (description) formData.append('description', description);
    return this.request('/api/documents/upload', { method: 'POST', body: formData, isFormData: true });
  }

  async getDocuments(archived = false) {
    return this.request(`/api/documents/?archived=${archived}`);
  }

  async getDocument(id: number) {
    return this.request(`/api/documents/${id}`);
  }

  async archiveDocument(id: number) {
    return this.request(`/api/documents/${id}/archive`, { method: 'PATCH' });
  }

  // Sources
  async getSources() {
    return this.request('/api/sources/');
  }

  async createSource(data: { name: string; url: string; document_id?: number; poll_interval_hours?: number }) {
    return this.request('/api/sources/', { method: 'POST', body: data });
  }

  async updateSource(id: number, data: any) {
    return this.request(`/api/sources/${id}`, { method: 'PATCH', body: data });
  }

  async deleteSource(id: number) {
    return this.request(`/api/sources/${id}`, { method: 'DELETE' });
  }

  // Recipients
  async getRecipients() {
    return this.request('/api/recipients/');
  }

  async createRecipient(data: { email: string; name?: string; document_ids?: number[] }) {
    return this.request('/api/recipients/', { method: 'POST', body: data });
  }

  async updateRecipient(id: number, data: any) {
    return this.request(`/api/recipients/${id}`, { method: 'PATCH', body: data });
  }

  async deleteRecipient(id: number) {
    return this.request(`/api/recipients/${id}`, { method: 'DELETE' });
  }

  // Changes
  async getChanges(documentId?: number, classification?: string) {
    let url = '/api/changes/?';
    if (documentId) url += `document_id=${documentId}&`;
    if (classification) url += `classification=${classification}&`;
    return this.request(url);
  }

  async getChange(id: number) {
    return this.request(`/api/changes/${id}`);
  }

  async markReviewed(id: number) {
    return this.request(`/api/changes/${id}/review`, { method: 'PATCH' });
  }

  // Audit
  async getAuditLogs(limit = 100, offset = 0, action?: string) {
    let url = `/api/audit/?limit=${limit}&offset=${offset}`;
    if (action) url += `&action=${action}`;
    return this.request(url);
  }

  // Subscription
  async getSubscriptionStatus() {
    return this.request('/api/subscription/status');
  }

  async upgradeSubscription() {
    return this.request('/api/subscription/upgrade', { method: 'POST' });
  }
}

export const api = new ApiClient();
