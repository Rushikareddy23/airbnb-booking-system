import { useEffect } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { Layout } from "@/components/Layout";
import { HostDashboardPage } from "@/pages/HostDashboardPage";
import { ListingDetailPage } from "@/pages/ListingDetailPage";
import { LoginPage } from "@/pages/LoginPage";
import { SearchPage } from "@/pages/SearchPage";
import { TripsPage } from "@/pages/TripsPage";
import { useAuth } from "@/hooks/useAuth";

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, refetchOnWindowFocus: false } },
});

function Bootstrapper() {
  const { bootstrap } = useAuth();
  useEffect(() => { bootstrap(); }, [bootstrap]);
  return <Layout />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<Bootstrapper />}>
            <Route index element={<SearchPage />} />
            <Route path="listings/:id" element={<ListingDetailPage />} />
            <Route path="trips" element={<TripsPage />} />
            <Route path="host" element={<HostDashboardPage />} />
            <Route path="login" element={<LoginPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
