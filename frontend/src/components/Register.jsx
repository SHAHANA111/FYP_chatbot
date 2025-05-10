import { useState } from "react";
import { registerUser } from "../api/auth";
import Login from "./Login";

function Register() {
  const [formData, setFormData] = useState({ username: "", email: "", password: "" });
  const [message, setMessage] = useState("");
  const [showLogin, setShowLogin] = useState(false); // toggle between Register and Login

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await registerUser(formData);
      setMessage(res.data.message);
    } catch (err) {
      const error = err.response?.data?.error || err.response?.data?.message;
      if (error?.toLowerCase().includes("email")) {
        setMessage("User already exists");
      } else {
        setMessage("Registration failed");
      }
    }
  };

  if (showLogin) return <Login />;

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Register</h2>
      <form onSubmit={handleSubmit} style={styles.form}>
        <input
          type="text"
          name="username"
          placeholder="Username"
          onChange={handleChange}
          style={styles.input}
          required
        />
        <input
          type="email"
          name="email"
          placeholder="Email"
          onChange={handleChange}
          style={styles.input}
          required
        />
        <input
          type="password"
          name="password"
          placeholder="Password"
          onChange={handleChange}
          style={styles.input}
          required
        />
        <button type="submit" style={styles.button}>Register</button>
      </form>
      {message && <p style={styles.message}>{message}</p>}

      <button onClick={() => setShowLogin(true)} style={styles.linkButton}>
        Already have an account? Login
      </button>
    </div>
  );
}

const styles = {
  container: {
    maxWidth: "400px",
    margin: "3rem auto",
    padding: "2rem",
    backgroundColor: "#f9f9f9",
    borderRadius: "12px",
    boxShadow: "0 4px 12px rgba(0, 0, 0, 0.1)",
    fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
  },
  title: {
    fontSize: "1.5rem",
    marginBottom: "1rem",
    textAlign: "center",
    color: "#333",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "1rem",
  },
  input: {
    padding: "0.8rem",
    fontSize: "1rem",
    border: "1px solid #ccc",
    borderRadius: "8px",
    outline: "none",
  },
  button: {
    padding: "0.8rem",
    backgroundColor: "#10B981",
    color: "#fff",
    fontWeight: "bold",
    fontSize: "1rem",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    transition: "background 0.3s ease",
  },
  message: {
    marginTop: "1rem",
    color: "#dc2626",
    textAlign: "center",
    fontSize: "0.9rem",
  },
  linkButton: {
    marginTop: "1.2rem",
    background: "none",
    border: "none",
    color: "#2563eb",
    fontSize: "0.9rem",
    cursor: "pointer",
    textDecoration: "underline",
    textAlign: "center",
  },
};

export default Register;
