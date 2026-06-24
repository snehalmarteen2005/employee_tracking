import { api } from "./api";
import { AuthResponse } from "@/types";

export const AuthService = {
  async login(email: string, password: string): Promise<AuthResponse> {
    // Backend uses OAuth2PasswordRequestForm which expects form-urlencoded
    const formData = new URLSearchParams();
    formData.append("username", email);   // OAuth2 spec uses "username" field
    formData.append("password", password);

    const { data } = await api.post("/auth/login", formData.toString(), {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    // Store the token for subsequent API calls
    localStorage.setItem("access_token", data.access_token);

    return data;
  },

  logout() {
    localStorage.removeItem("access_token");
    window.location.href = "/login";
  },

  getToken(): string | null {
    return typeof window !== "undefined" ? localStorage.getItem("access_token") : null;
  },

  isAuthenticated(): boolean {
    return !!this.getToken();
  },
};
