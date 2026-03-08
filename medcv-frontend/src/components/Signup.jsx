import React, { useState } from 'react';
import { auth, db } from '../firebase';
import { createUserWithEmailAndPassword } from 'firebase/auth';
import { doc, setDoc } from 'firebase/firestore';
import { Link, useNavigate } from 'react-router-dom'; // 👈 Added useNavigate
import { useTheme } from '../context/ThemeContext';

// 🌟 Premium Vector Icons
import { 
  FaUserDoctor, FaLock, FaAddressCard, FaFileMedical, 
  FaTriangleExclamation, FaEye, FaEyeSlash, FaSun, FaMoon
} from 'react-icons/fa6';

export default function Signup() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  
  const [fullName, setFullName] = useState('');
  const [birthMonth, setBirthMonth] = useState('');
  const [birthDay, setBirthDay] = useState('');
  const [birthYear, setBirthYear] = useState('');
  
  const [biologicalSex, setBiologicalSex] = useState('');
  const [isDiabetic, setIsDiabetic] = useState(false);
  const [onBloodThinners, setOnBloodThinners] = useState(false);
  const [isImmunocompromised, setIsImmunocompromised] = useState(false);
  const [historyOfSkinCancer, setHistoryOfSkinCancer] = useState(false);
  const [allergies, setAllergies] = useState('');
  const [currentMedications, setCurrentMedications] = useState('');
  const [medicalBackground, setMedicalBackground] = useState('');

  const navigate = useNavigate(); // 👈 Initialize navigation
  const { isDarkMode, toggleTheme } = useTheme();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const dobString = `${birthYear}-${birthMonth.padStart(2, '0')}-${birthDay.padStart(2, '0')}`;
      const today = new Date();
      const birthDate = new Date(dobString);
      let calculatedAge = today.getFullYear() - birthDate.getFullYear();
      const monthDifference = today.getMonth() - birthDate.getMonth();
      if (monthDifference < 0 || (monthDifference === 0 && today.getDate() < birthDate.getDate())) {
          calculatedAge--;
      }

      const userCredential = await createUserWithEmailAndPassword(auth, email, password);
      const user = userCredential.user;

      const allergiesArray = allergies.split(',').map(item => item.trim()).filter(item => item !== '');
      const medsArray = currentMedications.split(',').map(item => item.trim()).filter(item => item !== '');

      // Save to Firestore
      await setDoc(doc(db, "patients", user.uid), {
        personal_info: {
          full_name: fullName,
          dob: dobString,
          age: calculatedAge,
          biological_sex: biologicalSex
        },
        clinical_profile: {
          is_diabetic: isDiabetic,
          on_blood_thinners: onBloodThinners,
          is_immunocompromised: isImmunocompromised,
          history_of_skin_cancer: historyOfSkinCancer,
          known_allergies: allergiesArray,
          current_medications: medsArray,
          general_background: medicalBackground
        },
        account_metadata: {
          created_at: new Date().toISOString(),
          last_consultation: null
        }
      });

      // 👈 Instantly route them to the dashboard upon success!
      navigate('/dashboard'); 
      
    } catch (error) {
      console.error("Error signing up:", error);
      alert(error.message);
    }
  };

  return (
    // Added position: relative to anchor the toggle button
    <div className="med-container" style={{ position: 'relative' }}>
      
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
          New Patient Intake & Medical History Form
        </p>

        <form onSubmit={handleSubmit}>
          
          <div className="med-section">
            <h3 className="med-section-header">
              <FaLock /> Account Setup
            </h3>
            <label className="med-label">Email Address</label>
            <input type="email" placeholder="e.g., patient.name@email.com" required 
              className="med-input" onChange={(e) => setEmail(e.target.value)} />
              
            <label className="med-label">Secure Password</label>
            <div className="password-wrapper">
              <input 
                type={showPassword ? "text" : "password"} 
                placeholder="At least 6 characters" required 
                className="med-input" onChange={(e) => setPassword(e.target.value)} 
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

          <div className="med-section">
            <h3 className="med-section-header">
              <FaAddressCard /> Personal Information
            </h3>
            <label className="med-label">Full Legal Name</label>
            <input type="text" placeholder="First Last" required 
              className="med-input" onChange={(e) => setFullName(e.target.value)} />
            
            <div style={{ display: 'flex', gap: '20px', flexWrap: 'wrap' }}>
              <div style={{ flex: '2 1 200px' }}>
                <label className="med-label">Date of Birth</label>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input type="number" placeholder="MM" min="1" max="12" required className="med-input" style={{ padding: '12px 10px', textAlign: 'center' }} onChange={(e) => setBirthMonth(e.target.value)} />
                  <input type="number" placeholder="DD" min="1" max="31" required className="med-input" style={{ padding: '12px 10px', textAlign: 'center' }} onChange={(e) => setBirthDay(e.target.value)} />
                  <input type="number" placeholder="YYYY" min="1900" max={new Date().getFullYear()} required className="med-input" style={{ padding: '12px 10px', textAlign: 'center' }} onChange={(e) => setBirthYear(e.target.value)} />
                </div>
              </div>
              <div style={{ flex: '1 1 120px' }}>
                <label className="med-label">Biological Sex</label>
                <select required className="med-input" onChange={(e) => setBiologicalSex(e.target.value)}>
                  <option value="">Select...</option>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>
            </div>
          </div>

          <div className="med-section">
            <h3 className="med-section-header">
              <FaFileMedical /> Descriptive Medical History
            </h3>
            <label className="med-label">Known Allergies</label>
            <input type="text" placeholder="e.g., Penicillin, Latex (Comma separated)" 
              className="med-input" onChange={(e) => setAllergies(e.target.value)} />

            <label className="med-label">Current Medications</label>
            <input type="text" placeholder="e.g., Metformin, Lisinopril (Comma separated)" 
              className="med-input" onChange={(e) => setCurrentMedications(e.target.value)} />

            <label className="med-label">Chronic Pre-existing conditions</label>
            <textarea placeholder="e.g., Type 2 Diabetes diagnosed 2018..." 
              className="med-input" style={{ height: '80px', resize: 'vertical' }}
              onChange={(e) => setMedicalBackground(e.target.value)} />
          </div>

          <div className="med-section">
            <h3 className="med-section-header" style={{ color: 'var(--danger-red)' }}>
              <FaTriangleExclamation /> Critical Clinical Risk Factors
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '-10px 0 15px 0' }}>
              Select all that apply. This data directly impacts clinical safety protocols.
            </p>
            <div className="med-checkbox-grid">
              <label className="med-checkbox-item">
                <input type="checkbox" onChange={(e) => setIsDiabetic(e.target.checked)} /> 
                <span>Patient is Diabetic</span>
              </label>
              <label className="med-checkbox-item">
                <input type="checkbox" onChange={(e) => setOnBloodThinners(e.target.checked)} /> 
                <span>On Blood Thinners</span>
              </label>
              <label className="med-checkbox-item">
                <input type="checkbox" onChange={(e) => setIsImmunocompromised(e.target.checked)} /> 
                <span>Immunocompromised</span>
              </label>
              <label className="med-checkbox-item">
                <input type="checkbox" onChange={(e) => setHistoryOfSkinCancer(e.target.checked)} /> 
                <span>History of Skin Cancer</span>
              </label>
            </div>
          </div>

          <button type="submit" className="med-btn-primary">
            Complete Registration & Create Profile
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: '25px', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
          Already have an account? <Link to="/login" className="med-link">Login here</Link>
        </p>
      </div>
    </div>
  );
}