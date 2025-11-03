import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Navbar() {
  const { user, setUser } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem("token");
    setUser(null);
    navigate("/");
  };

  return (
    <nav className="navbar navbar-dark bg-dark px-3">
      <Link className="navbar-brand" to="/">HerHealth</Link>
      <div>
        {user ? (
          <>
            <span className="text-light me-3">Hi, {user.name}</span>
            <Link to="/profile" className="btn btn-primary me-2">Profile</Link>
            <button onClick={handleLogout} className="btn btn-danger">Logout</button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn btn-primary me-2">Login</Link>
            <Link to="/signup" className="btn btn-success">Signup</Link>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
