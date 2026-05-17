/**
 * App.js — Main application component with routing.
 *
 * React Router determines which page to show based on the URL:
 *   /           → Landing page (if not logged in) or Dashboard
 *   /login      → Login page
 *   /signup     → Signup page
 *   /dashboard  → Main dashboard (requires auth)
 *   /simulator  → Webhook simulator tool
 */

import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./hooks/useAuth";
import Navbar from "./components/Navbar";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Dashboard from "./pages/Dashboard";
import Simulator from "./pages/Simulator";

function App() {
  const { user, loading } = useAuth();

  // Show nothing while checking auth status
  if (loading) {
    return (
      <div className="app-container">
        <Navbar />
        <div className="page-content" style={{ textAlign: "center", paddingTop: "100px" }}>
          Loading...
        </div>
      </div>
    );
  }

  return (
    <div className="app-container">
      <Navbar />
      <Routes>
        {/* Public routes */}
        <Route
          path="/"
          element={user ? <Navigate to="/dashboard" /> : <Landing />}
        />
        <Route
          path="/login"
          element={user ? <Navigate to="/dashboard" /> : <Login />}
        />
        <Route
          path="/signup"
          element={user ? <Navigate to="/dashboard" /> : <Signup />}
        />

        {/* Protected routes — redirect to login if not authenticated */}
        <Route
          path="/dashboard"
          element={user ? <Dashboard /> : <Navigate to="/login" />}
        />
        <Route
          path="/simulator"
          element={user ? <Simulator /> : <Navigate to="/login" />}
        />
      </Routes>
    </div>
  );
}

export default App;
