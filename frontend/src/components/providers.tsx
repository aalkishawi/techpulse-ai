"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "sonner";
import { useState, type ReactNode } from "react";

function makeQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Data stays fresh for 60 seconds before a background re-fetch
        staleTime: 60 * 1_000,
        // Cache entries live for 5 minutes after all observers unmount
        gcTime: 5 * 60 * 1_000,
        // Retry failed queries up to 2 times with exponential backoff
        retry: 2,
        retryDelay: (attempt) => Math.min(1_000 * 2 ** attempt, 15_000),
        // Don't spam refetches when tabbing back in
        refetchOnWindowFocus: false,
        // Avoid refetching on every remount
        refetchOnMount: false,
        // Keep previous data while fetching new pages/filters for smoother UX
        placeholderData: (prev: unknown) => prev,
      },
      mutations: {
        // Retry mutations once on network error
        retry: 1,
      },
    },
  });
}

// Prevent re-creating the client on every render while still being SSR-safe
let browserQueryClient: QueryClient | undefined;

function getQueryClient(): QueryClient {
  if (typeof window === "undefined") {
    // Server: always create a new client (no shared state between requests)
    return makeQueryClient();
  }
  // Browser: reuse a singleton
  if (!browserQueryClient) {
    browserQueryClient = makeQueryClient();
  }
  return browserQueryClient;
}

export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(getQueryClient);

  return (
    <QueryClientProvider client={queryClient}>
      {children}
      <Toaster
        position="top-right"
        theme="dark"
        toastOptions={{
          style: {
            background: "#0F1D32",
            border: "1px solid #1E3A5F",
            color: "#E8EBF0",
          },
        }}
      />
    </QueryClientProvider>
  );
}
