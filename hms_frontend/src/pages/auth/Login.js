import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { loginUser } from "../../services/auth";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    const nextErrors = {};
    if (!username.trim()) nextErrors.username = ["Username is required"];
    if (!password) nextErrors.password = ["Password is required"];
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length) return;

    setLoading(true);
    setGlobalError("");
    try {
      const response = await loginUser(username, password);
      login(response.data.data);
      navigate("/");
    } catch (error) {
      if (error.response?.data?.errors) {
        setErrors(error.response.data.errors);
      } else {
        setGlobalError(error.response?.data?.message || "Something went wrong");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={submit}>
      <h2>HMS Login</h2>
      {globalError && <p>{globalError}</p>}
      <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Username" />
      {errors.username && <small>{errors.username[0]}</small>}
      <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
      {errors.password && <small>{errors.password[0]}</small>}
      <button type="submit" disabled={loading}>{loading ? "Signing in..." : "Login"}</button>
    </form>
  );
}
