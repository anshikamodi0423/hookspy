/**
 * Auth Context Hook — manages authentication state globally.
 *
 * WHY CONTEXT?
 * Multiple components need to know if the user is logged in:
 * - Navbar shows username or login button
 * - Dashboard redirects to login if not authenticated
 * - API calls need the token
 *
 * Without Context, we'd have to pass user/token props through every component.
 * Context makes it available everywhere with `useAuth()`.
 *
 * HOW IT WORKS:
 * 1. On app load, check if tokens exist in localStorage
 * 2. If they do, fetch the user profile (/api/auth/me)
 * 3. Provide login/signup/logout functions to all components
 */

import React, { createContext, useContext, useState, useEffect } from "react";
import api from "../utils/api";

// Create the context
const AuthContext = createContext(null);

// Provider component — wraps the entire app
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true); // True while checking initial auth

  // On mount: check if user is already logged in
  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (token) {
      // Try to fetch user profile
      api
        .get("/api/auth/me")
        .then((res) => setUser(res.data))
        .catch(() => {
          // Token invalid/expired — clean up
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email, password) => {
    const res = await api.post("/api/auth/login", { email, password });
    localStorage.setItem("access_token", res.data.access_token);
    localStorage.setItem("refresh_token", res.data.refresh_token);

    // Fetch user profile
    const userRes = await api.get("/api/auth/me");
    setUser(userRes.data);
    return userRes.data;
  };

  const signup = async (email, username, password) => {
    const res = await api.post("/api/auth/signup", {
      email,
      username,
      password,
    });
    localStorage.setItem("access_token", res.data.access_token);
    localStorage.setItem("refresh_token", res.data.refresh_token);

    // Fetch user profile
    const userRes = await api.get("/api/auth/me");
    setUser(userRes.data);
    return userRes.data;
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook — use this in any component
// Usage: const { user, login, logout } = useAuth();
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
