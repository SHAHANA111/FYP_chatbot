import React from 'react';
import { Routes, Route } from "react-router-dom"
import Chat from "./pages/Chat"
import Auth from "./pages/Auth"

function App() {
  return (
    <Routes>
      <Route path="/" element={<Chat />} />
      <Route path="/login" element={<Auth type="login" />} />
      <Route path="/register" element={<Auth type="register" />} />
    </Routes>

    
    // <>
    // <Chat />
    // </>
  )
}

export default App
