import React, { useState } from "react";
import axios from "axios";

export default function Feedback() {
  const [form, setForm] = useState({ name: "", email: "", message: "", rating: 0 });
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleRating = (star) => {
    setForm({ ...form, rating: star });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post("http://localhost:5000/api/feedback", form);
      setSubmitted(true);
      setForm({ name: "", email: "", message: "", rating: 0 });
    } catch (err) {
      console.error("Feedback sending failed", err);
    }
  };

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>GCUF Chatbot 
        <br />
        Feedback</h2>
        <h2 style={styles.success}>We'd like to know your thoughts...</h2>
      {submitted && <p style={styles.success}>Thank you for your feedback!</p>}
      <form onSubmit={handleSubmit} style={styles.form}>
        <input type="text" name="name" placeholder="Your Name" value={form.name} onChange={handleChange} style={styles.input} required />
        <input type="email" name="email" placeholder="Your Email" value={form.email} onChange={handleChange} style={styles.input} required />
        <textarea name="message" placeholder="Your Feedback" value={form.message} onChange={handleChange} rows="4" style={styles.textarea} required />
        
        <div style={styles.rating}>
          {[1, 2, 3, 4, 5].map((star) => (
            <span key={star} onClick={() => handleRating(star)} style={{ ...styles.star, color: star <= form.rating ? "#facc15" : "#ccc" }}>
              ★
            </span>
          ))}
        </div>

        <button type="submit" style={styles.button}>Submit Feedback</button>
      </form>
    </div>
  );
}

const styles = {
  container: {
    maxWidth: "500px",
    margin: "2rem auto",
    padding: "2rem",
    background: "#fff",
    borderRadius: "12px",
    boxShadow: "0 6px 20px rgba(0,0,0,0.1)",
    fontFamily: "Segoe UI, sans-serif"
  },
  title: {
    fontSize: "1.8rem",
    marginBottom: "1rem",
    textAlign: "center"
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "1rem"
  },
  input: {
    padding: "0.8rem",
    fontSize: "1rem",
    border: "1px solid #ccc",
    borderRadius: "8px"
  },
  textarea: {
    padding: "0.8rem",
    fontSize: "1rem",
    border: "1px solid #ccc",
    borderRadius: "8px",
    resize: "vertical"
  },
  rating: {
    display: "flex",
    justifyContent: "center",
    fontSize: "2.5rem",
    cursor: "pointer"
  },
  star: {
    margin: "0 5px"
  },
  button: {
    padding: "0.8rem",
    backgroundColor: "#3B82F6",
    color: "#fff",
    fontWeight: "bold",
    fontSize: "1rem",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer"
  },
  success: {
    color: "green",
    textAlign: "center",
    marginBottom: "1rem"
  }
};
