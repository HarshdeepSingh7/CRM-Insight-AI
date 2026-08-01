import React, { createContext, useContext, useState, useEffect } from "react";
import { api } from "../services/api";

type Optional<T> = T | null;

interface UserContext {
  id: number;
  uuid: string;
  email: string;
  full_name: string;
  phone_number: Optional<string>;
  role_id: number;
  role_name?: string;
  status: string;
}

interface AuthContextType {
  user: Optional<UserContext>;
  tenantId: string;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string, tenantId: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (roles: string[]) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [user, setUser] = useState<Optional<UserContext>>(null);
  const [tenantId, setTenantId] = useState(
    localStorage.getItem("crm_tenant_id") || "1"
  );
  const [isLoading, setIsLoading] = useState(true);

  const fetchProfile = async () => {
    try {
      const response = await api.get("/users/me");

      if (response.data?.success) {
        setUser(response.data.data);
      }
    } catch {
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (localStorage.getItem("access_token")) {
      fetchProfile();
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = async (
    email: string,
    password: string,
    targetTenantId: string
  ) => {
    setIsLoading(true);

    localStorage.setItem("crm_tenant_id", targetTenantId);
    setTenantId(targetTenantId);

    const params = new URLSearchParams();
    params.append("username", email);
    params.append("password", password);

    const response = await api.post("/auth/login", params, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    });

    if (response.data?.success) {
      const token = response.data.data.access_token;

      localStorage.setItem("access_token", token);

      await fetchProfile();
    }

    setIsLoading(false);
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch {}

    localStorage.removeItem("access_token");
    localStorage.removeItem("crm_tenant_id");

    setUser(null);
  };

  const hasRole = (roles: string[]) => {
    const roleName =
      user?.role_name ||
      (user?.role_id === 1
        ? "Administrator"
        : "Sales Representative");

    return roles.includes(roleName);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        tenantId,
        isAuthenticated: !!user,
        isLoading,
        login,
        logout,
        hasRole,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }

  return context;
};