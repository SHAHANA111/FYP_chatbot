import React from 'react';
import logo from "../assets/Gcuf_logo.jpg";
import { Link } from "react-router-dom";


export default function Navbar () {
  return (
    <>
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
    </>
  );
}

const styles = {
  navbar: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "",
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
    color: "blue",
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


// export default Navbar;
