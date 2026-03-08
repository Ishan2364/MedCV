import React, { useState } from 'react';
import { auth } from '../firebase';
import { signInWithEmailAndPassword } from 'firebase/auth';
import { useNavigate, Link } from 'react-router-dom';

// 🌟 Premium Vector Icons & Theme Context
import { useTheme } from '../context/ThemeContext';
import { 
  FaUserDoctor, 
  FaLock, 
  FaEye, 
  FaEyeSlash,
  FaSun,
  FaMoon
} from 'react-icons/fa6';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  
  const navigate = useNavigate();
  const { isDarkMode, toggleTheme } = useTheme();

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      await signInWithEmailAndPassword(auth, email, password);
      navigate('/dashboard'); 
    } catch (error) {
      console.error("Login Error:", error);
      alert("Invalid email or password. Please try again.");
    }
  };

  return (
    // Added position: relative so the toggle button floats relative to this container
    <div className="med-container" style={{ maxWidth: '450px', position: 'relative' }}>
      
      {/* 🌓 Floating Theme Toggle */}
      <button 
        className="theme-toggle-btn" 
        onClick={toggleTheme}
        style={{ position: 'fixed', top: '25px', right: '25px', zIndex: 1000 }}
      >
        {isDarkMode ? <FaSun size={18} /> : <FaMoon size={18} />} 
        {isDarkMode ? 'Light Mode' : 'Dark Mode'}
      </button>

      <div className="med-card">
        
        <h2 style={{ textAlign: 'center', color: 'var(--primary-teal)', fontSize: '2.2rem', marginBottom: '5px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px' }}>
          <FaUserDoctor /> MedCV
        </h2>
        <p style={{ textAlign: 'center', color: 'var(--text-muted)', marginBottom: '35px' }}>
          Secure Patient Portal
        </p>

        <form onSubmit={handleLogin}>
          <div className="med-section">
            <h3 className="med-section-header">
              <FaLock /> Account Access
            </h3>
            
            <label className="med-label">Email Address</label>
            <input type="email" placeholder="patient@email.com" required 
              className="med-input" onChange={(e) => setEmail(e.target.value)} />
              
            <label className="med-label">Password</label>
            <div className="password-wrapper">
              <input 
                type={showPassword ? "text" : "password"} 
                placeholder="••••••••" 
                required 
                className="med-input" 
                onChange={(e) => setPassword(e.target.value)} 
              />
              <button 
                type="button" 
                className="password-toggle-icon"
                onClick={() => setShowPassword(!showPassword)}
                title={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <FaEyeSlash size={20} /> : <FaEye size={20} />}
              </button>
            </div>
          </div>

          <button type="submit" className="med-btn-primary">
            Secure Login
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: '25px', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
          Don't have a patient record? <Link to="/signup" className="med-link">Register here</Link>
        </p>

      </div>
    </div>
  );
}