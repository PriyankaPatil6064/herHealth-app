import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Profile() {
  const { user, setUser } = useAuth();
  const [name, setName] = useState(user?.name || "");
  const [email, setEmail] = useState(user?.email || "");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    if (!user) {
      navigate("/login");
    }
  }, [user, navigate]);

  const handleUpdate = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem("token");
      if (!token) {
        navigate("/login");
        return;
      }

      const res = await fetch("http://127.0.0.1:8000/profile", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ name, email, password }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Update failed");

      // fetch profile again
      const refreshed = await fetch("http://127.0.0.1:8000/profile", {
        headers: { Authorization: `Bearer ${token}` },
      });
      const refreshedData = await refreshed.json();

      setUser(refreshedData.user);
      alert("Profile updated ✅");
      navigate("/");
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <div className="col-md-6 mx-auto mt-4">
      <h2>My Profile</h2>
      <form onSubmit={handleUpdate}>
        <input type="text" className="form-control mb-2" placeholder="Full Name"
          value={name} onChange={(e) => setName(e.target.value)} />
        <input type="email" className="form-control mb-2" placeholder="Email"
          value={email} onChange={(e) => setEmail(e.target.value)} />
        <input type="password" className="form-control mb-2" placeholder="New Password"
          value={password} onChange={(e) => setPassword(e.target.value)} />
        <button className="btn btn-primary w-100">Update Profile</button>
      </form>
    </div>
  );
}

export default Profile;
