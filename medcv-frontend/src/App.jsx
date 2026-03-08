import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.jsx';
import { ThemeProvider } from './context/ThemeContext.jsx';
import Signup from './components/Signup.jsx';
import Login from './components/Login.jsx';
import Dashboard from './components/Dashboard.jsx';

// We've removed the floating toggle component from here!

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <Router>
          
          <Routes>
            {/* 🔗 PASS THE THEME STATE DIRECTLY to the dashboard */}
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />
            <Route path="*" element={<Navigate to="/login" />} />
          </Routes>
          
        </Router>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;