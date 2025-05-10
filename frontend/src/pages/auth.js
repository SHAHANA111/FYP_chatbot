// src/api/auth.js
import axios from "axios";

const API = axios.create({
  baseURL: "http://localhost:5000", // Replace with your auth server's URL
});

export const registerUser = (userData) => API.post("/api/auth/register", userData);
export const loginUser = (credentials) => API.post("/api/auth/login", credentials);
