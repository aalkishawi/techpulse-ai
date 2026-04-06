"use client";

import { create } from "zustand";
import { axiosInstance, endpoints } from "@/lib/api";
import type { User, AuthTokens } from "@/types";

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  login: (email: string, password: string) => Promise<void>;
  register: (data: {
    full_name: string;
    email: string;
    password: string;
    workspace_name: string;
  }) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
  clearError: () => void;
}

export const useAuth = create<AuthState>((set, get) => ({
  user: null,
  token:
    typeof window !== "undefined"
      ? localStorage.getItem("techpulse_token")
      : null,
  isAuthenticated: false,
  isLoading: false,
  error: null,

  login: async (email: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axiosInstance.post<AuthTokens>(endpoints.auth.login, {
        email,
        password,
      });
      const { access_token } = response.data;
      localStorage.setItem("techpulse_token", access_token);
      set({ token: access_token, isAuthenticated: true });
      await get().loadUser();
    } catch (err: unknown) {
      const message =
        (err as { response?: { data?: { detail?: string } } })?.response?.data
          ?.detail || "Login failed. Please check your credentials.";
      set({ error: message, isLoading: false });
      throw err;
    }
  },

  register: async (data) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axiosInstance.post<AuthTokens>(
        endpoints.auth.register,
        data
      );
      const { access_token } = response.data;
      localStorage.setItem("techpulse_token", access_token);
      set({ token: access_token, isAuthenticated: true });
      await get().loadUser();
    } catch (err: unknown) {
      const message =
        (err as { response?: { data?: { detail?: string } } })?.response?.data
          ?.detail || "Registration failed. Please try again.";
      set({ error: message, isLoading: false });
      throw err;
    }
  },

  logout: () => {
    localStorage.removeItem("techpulse_token");
    localStorage.removeItem("techpulse_user");
    set({
      user: null,
      token: null,
      isAuthenticated: false,
      error: null,
    });
    window.location.href = "/login";
  },

  loadUser: async () => {
    set({ isLoading: true });
    try {
      const response = await axiosInstance.get<User>(endpoints.auth.me);
      const user = response.data;
      localStorage.setItem("techpulse_user", JSON.stringify(user));
      set({ user, isAuthenticated: true, isLoading: false });
    } catch {
      set({ isLoading: false, isAuthenticated: false });
    }
  },

  clearError: () => set({ error: null }),
}));
