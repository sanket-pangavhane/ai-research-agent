import { apiClient } from "./client";

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

export const authApi = {
  register: (email: string, password: string, full_name?: string) =>
    apiClient
      .post<TokenPair>("/api/auth/register", { email, password, full_name })
      .then((r) => r.data),

  login: (email: string, password: string) =>
    apiClient
      .post<TokenPair>("/api/auth/login", { email, password })
      .then((r) => r.data),

  logout: () => apiClient.post("/api/auth/logout").then((r) => r.data),

  me: () => apiClient.get<UserResponse>("/api/auth/me").then((r) => r.data),
};
