// Base API service layer with fetch wrapper

const API_BASE = '/api';

interface ApiResponse<T> {
  data: T;
  error?: string;
  total?: number;
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
  body?: Record<string, unknown>;
  params?: Record<string, string | number>;
  headers?: Record<string, string>;
}

class ApiService {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE) {
    this.baseUrl = baseUrl;
  }

  private buildUrl(endpoint: string, params?: Record<string, string | number>): string {
    // Standardize path: remove duplicate /api prefixes and ensure /wazuh is present if missing
    let path = endpoint.startsWith('/api') ? endpoint.substring(4) : endpoint;
    if (!path.startsWith('/wazuh/')) {
        path = `/wazuh${path.startsWith('/') ? '' : '/'}${path}`;
    }
    
    // Always use relative /api path for Next.js internal proxy
    const url = new URL(`${this.baseUrl}${path}`, window.location.origin);
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        url.searchParams.append(key, String(value));
      });
    }
    return url.toString();
  }

  private async request<T>(endpoint: string, options: RequestOptions = {}): Promise<ApiResponse<T>> {
    const { method = 'GET', body, params, headers = {} } = options;
    
    const url = this.buildUrl(endpoint, params);
    
    const config: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...headers,
      },
    };

    if (body && ['POST', 'PUT', 'PATCH'].includes(method)) {
      config.body = JSON.stringify(body);
    }

    try {
      const response = await fetch(url, config);
      const data = await response.json();
      
      if (!response.ok) {
        return { data: null as unknown as T, error: data.message || 'Request failed' };
      }
      
      return { data, total: data.total || data.affected_items?.length };
    } catch (error) {
      return { 
        data: null as unknown as T, 
        error: error instanceof Error ? error.message : 'Network error' 
      };
    }
  }

  async get<T>(endpoint: string, params?: Record<string, string | number>): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'GET', params });
  }

  async post<T>(endpoint: string, body?: object): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'POST', body: body as Record<string, unknown> });
  }

  async put<T>(endpoint: string, body?: object): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'PUT', body: body as Record<string, unknown> });
  }

  async delete<T>(endpoint: string): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'DELETE' });
  }
}

export const api = new ApiService();
export type { ApiResponse, RequestOptions };
