import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Signup() {
  const { setUser } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleSignup = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Signup failed");

      localStorage.setItem("token", data.access_token);
      setUser(data.user);

      navigate("/");
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <div className="col-md-6 mx-auto mt-4">
      <h2 className="mb-3">Signup</h2>
      <form onSubmit={handleSignup}>
        <input type="text" className="form-control mb-2" placeholder="Full Name"
          value={name} onChange={(e) => setName(e.target.value)} required />
        <input type="email" className="form-control mb-2" placeholder="Email"
          value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input type="password" className="form-control mb-2" placeholder="Password"
          value={password} onChange={(e) => setPassword(e.target.value)} required />
        <button className="btn btn-success w-100">Signup</button>
      </form>
    </div>
  );
}

export default Signup;
