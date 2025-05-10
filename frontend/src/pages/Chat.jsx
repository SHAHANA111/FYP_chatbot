import React, { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import logo from "../assets/react.svg";
import "./Chat.css";

export default function Chat() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const navigate = useNavigate();

  const handleSend = async () => {
    if (!question.trim()) return;

    setMessages([...messages, { role: "user", content: question }]);
    setQuestion("");

    try {
      const res = await axios.post("http://127.0.0.1:8000/chat", { question });
      setMessages((prev) => [...prev, { role: "bot", content: res.data.answer }]);
    } catch (error) {
      console.error("Axios error:", error);
      alert("Network error. Check console for details.");
    }
  };

  return (
    <div>
      <nav style={styles.navbar}>
        <div style={styles.logoContainer}>
          <img src={logo} alt="GCUF Logo" style={styles.logo} onClick={() => navigate("/")} />
        </div>
        <div style={styles.links}>
          <Link to="/about" style={styles.link}>About Us</Link>
          <Link to="/feedback" style={styles.link}>Feedback</Link>
          <Link to="/login" style={styles.button}>Login</Link>
          <Link to="/register" style={styles.button}>Register</Link>
        </div>
      </nav>

      <div className="chat-container">
        <h1 className="chat-heading">🎓 GCUF Chatbot</h1>
        <div className="chat-messages">
          {messages.map((m, i) => (
            <div
              key={i}
              className={`chat-message ${m.role === "user" ? "user" : "bot"}`}
            >
              <strong>{m.role === "user" ? "You" : "Bot"}:</strong> {m.content}
            </div>
          ))}
        </div>
        <div className="chat-input">
          <input
            className="chat-textbox"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask your question..."
          />
          <button onClick={handleSend} className="chat-send-button">Send</button>
        </div>
      </div>
    </div>
  );
}

const styles = {
  navbar: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "#1E293B",
    padding: "0.8rem 2rem",
    boxShadow: "0 2px 10px rgba(0,0,0,0.1)",
  },
  logoContainer: {
    display: "flex",
    alignItems: "center",
    cursor: "pointer",
  },
  logo: {
    height: "40px",
  },
  links: {
    display: "flex",
    gap: "1.5rem",
    alignItems: "center",
  },
  link: {
    color: "#fff",
    textDecoration: "none",
    fontSize: "1rem",
  },
  button: {
    backgroundColor: "#10B981",
    color: "#fff",
    padding: "0.5rem 1rem",
    borderRadius: "8px",
    textDecoration: "none",
    fontWeight: "bold",
  },
};
