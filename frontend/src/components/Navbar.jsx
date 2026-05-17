import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <nav className="navbar">
      <Link to="/" className="navbar-brand">
        🪝 <span>Hook</span>Spy
      </Link>

      <div className="navbar-actions">
        {user ? (
          <>
            <Link to="/simulator" className="btn btn-ghost btn-small">
              Simulator
            </Link>
            <span className="navbar-user">{user.username}</span>
            <button onClick={handleLogout} className="btn btn-small">
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn btn-ghost btn-small">
              Login
            </Link>
            <Link to="/signup" className="btn btn-primary btn-small">
              Sign Up
            </Link>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
