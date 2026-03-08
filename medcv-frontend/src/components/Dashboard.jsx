import React, { useState, useEffect, useRef } from 'react';
import { auth, db } from '../firebase';
import { signOut } from 'firebase/auth';
import { doc, getDoc, collection, addDoc, getDocs, query, orderBy } from 'firebase/firestore';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { useTheme } from '../context/ThemeContext'; 
import { 
  FaUserDoctor, FaHouseMedical, FaClockRotateLeft, FaUserGear, 
  FaArrowRightFromBracket, FaCloudArrowUp, FaAddressCard, 
  FaFileImage, FaSpinner, FaCircleCheck, FaBrain, FaChevronDown, FaChevronUp,
  FaMoon, FaSun, FaCalendarDays, FaShieldVirus, FaNotesMedical
} from 'react-icons/fa6';

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState(() => sessionStorage.getItem('medcv_tab') || 'new_scan');
  const [analysisResult, setAnalysisResult] = useState(() => {
    const saved = sessionStorage.getItem('medcv_result');
    return saved ? JSON.parse(saved) : null;
  });

  const [userName, setUserName] = useState('Patient');
  const [userData, setUserData] = useState(null);
  
  // 🌟 NEW: State to hold past consultations
  const [consultationHistory, setConsultationHistory] = useState([]); 
  const [expandedHistoryId, setExpandedHistoryId] = useState(null); // Controls history accordions

  const navigate = useNavigate();
  const { isDarkMode, toggleTheme } = useTheme();

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showThinking, setShowThinking] = useState(false);
  
  const fileInputRef = useRef(null);

  useEffect(() => {
    sessionStorage.setItem('medcv_tab', activeTab);
    // Fetch history automatically when switching to the history tab
    if (activeTab === 'history') {
      fetchHistory();
    }
  }, [activeTab]);

  useEffect(() => {
    if (analysisResult) {
      sessionStorage.setItem('medcv_result', JSON.stringify(analysisResult));
    } else {
      sessionStorage.removeItem('medcv_result');
    }
  }, [analysisResult]);

  useEffect(() => {
    const fetchUserData = async () => {
      if (auth.currentUser) {
        const docRef = doc(db, "patients", auth.currentUser.uid);
        const docSnap = await getDoc(docRef);
        if (docSnap.exists()) {
          setUserData(docSnap.data());
          setUserName(docSnap.data().personal_info.full_name);
        }
      } else {
        navigate('/login');
      }
    };
    fetchUserData();
  }, [navigate]);

  // 🌟 NEW: Fetch past consultations from Firestore
  const fetchHistory = async () => {
    if (!auth.currentUser) return;
    try {
      const historyRef = collection(db, "patients", auth.currentUser.uid, "consultations");
      // Sort by newest first
      const q = query(historyRef, orderBy("timestamp", "desc")); 
      const querySnapshot = await getDocs(q);
      
      const historyData = [];
      querySnapshot.forEach((doc) => {
        historyData.push({ id: doc.id, ...doc.data() });
      });
      setConsultationHistory(historyData);
    } catch (error) {
      console.error("Error fetching history:", error);
    }
  };

  const handleLogout = async () => {
    try {
      sessionStorage.clear();
      await signOut(auth);
      navigate('/login');
    } catch (error) {
      console.error("Logout Error:", error);
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setAnalysisResult(null); 
      setShowThinking(false);
    }
  };

  const clearSelection = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setAnalysisResult(null);
    setShowThinking(false);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const startAnalysis = async () => {
    if (!selectedFile || !auth.currentUser) return;
    setIsAnalyzing(true);
    
    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("patient_id", auth.currentUser.uid);

    try {
      const response = await fetch("http://localhost:8000/api/analyze", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) throw new Error(`Server error: ${response.statusText}`);

      const data = await response.json();
      setAnalysisResult(data);

      // 🌟 NEW: Save the successful consultation to Firestore!
      const consultationRecord = {
        timestamp: new Date().toISOString(),
        report: data.report,
        cv_metrics: data.cv_metrics,
        triage: data.triage
      };
      await addDoc(collection(db, "patients", auth.currentUser.uid, "consultations"), consultationRecord);
      console.log("✅ Consultation saved to Firestore!");
      
    } catch (error) {
      console.error("Analysis Failed:", error);
      alert("Failed to connect to the MedCV AI Engine.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="dashboard-layout">
      {/* LEFT: Sidebar Navigation */}
      <div className="dashboard-sidebar">
        <div className="sidebar-brand">
          <FaUserDoctor /> MedCV
        </div>
        <button className={`sidebar-btn ${activeTab === 'new_scan' ? 'active' : ''}`} onClick={() => setActiveTab('new_scan')}>
          <FaHouseMedical size={20} /> New Diagnosis
        </button>
        <button className={`sidebar-btn ${activeTab === 'history' ? 'active' : ''}`} onClick={() => setActiveTab('history')}>
          <FaClockRotateLeft size={20} /> Consultation History
        </button>
        <button className={`sidebar-btn ${activeTab === 'settings' ? 'active' : ''}`} onClick={() => setActiveTab('settings')}>
          <FaUserGear size={20} /> Clinical Profile
        </button>
        <div style={{ flex: 1 }}></div>
        <button className="sidebar-btn" onClick={handleLogout} style={{ color: 'var(--danger-red)' }}>
          <FaArrowRightFromBracket size={20} /> Secure Logout
        </button>
      </div>

      {/* RIGHT: Main Workspace */}
      <div className="dashboard-content">
        <button className="theme-toggle-btn" onClick={toggleTheme}>
          {isDarkMode ? <FaSun size={18} /> : <FaMoon size={18} />} 
          {isDarkMode ? 'Light Mode' : 'Dark Mode'}
        </button>

        {/* TAB 1: New Scan */}
        {activeTab === 'new_scan' && (
          <div style={{ animation: 'fadeIn 0.3s ease' }}>
            {/* ... (Kept exactly the same as your previous working version) ... */}
            <h2 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>Welcome back, {userName}.</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem', marginBottom: '40px' }}>
              Upload an anomaly image to initialize the Agentic AI Pipeline.
            </p>

            <div className="med-card" style={{ padding: '0', overflow: 'hidden' }}>
              
              {!selectedFile && !analysisResult && (
                <div style={{ padding: '40px' }}>
                  <input type="file" accept="image/*" ref={fileInputRef} style={{ display: 'none' }} onChange={handleFileSelect} />
                  <div className="upload-zone" onClick={() => fileInputRef.current.click()}>
                    <FaCloudArrowUp size={60} style={{ color: 'var(--primary-teal)', marginBottom: '20px' }} />
                    <h3 style={{ fontSize: '1.5rem', marginBottom: '10px' }}>Click or Drag clinical imagery here</h3>
                    <p style={{ color: 'var(--text-muted)' }}>Supports JPG, PNG, and DICOM formats</p>
                  </div>
                </div>
              )}

              {selectedFile && !isAnalyzing && !analysisResult && (
                <div style={{ padding: '40px', textAlign: 'center' }}>
                  <img src={previewUrl} alt="Clinical Anomaly" style={{ maxHeight: '300px', borderRadius: '12px', marginBottom: '20px', boxShadow: 'var(--card-shadow)' }} />
                  <div style={{ display: 'flex', gap: '15px', justifyContent: 'center' }}>
                    <button onClick={clearSelection} style={{ padding: '15px 30px', borderRadius: '10px', border: '1px solid var(--border-color)', background: 'transparent', color: 'var(--text-main)', cursor: 'pointer', fontWeight: 'bold' }}>Cancel</button>
                    <button onClick={startAnalysis} className="med-btn-primary" style={{ width: 'auto', padding: '15px 40px', display: 'flex', alignItems: 'center', gap: '10px' }}><FaFileImage /> Initialize AI Engine</button>
                  </div>
                </div>
              )}

              {isAnalyzing && (
                <div style={{ padding: '80px 40px', textAlign: 'center' }}>
                  <FaSpinner className="spin-animation" size={50} style={{ color: 'var(--primary-teal)', marginBottom: '20px' }} />
                  <h3 style={{ fontSize: '1.5rem', marginBottom: '10px' }}>Agentic Pipeline Running...</h3>
                  <p style={{ color: 'var(--text-muted)' }}>Extracting CV metrics and querying specialist agents.</p>
                </div>
              )}

              {analysisResult && (
                <div style={{ animation: 'fadeIn 0.4s ease', padding: '40px', textAlign: 'left' }}>
                  
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--primary-teal)', marginBottom: '25px' }}>
                    <FaCircleCheck size={28} />
                    <h2 style={{ margin: 0 }}>Consultation Complete</h2>
                  </div>

                  <button className={`thinking-accordion-btn ${showThinking ? 'active' : ''}`} onClick={() => setShowThinking(!showThinking)}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <FaBrain size={24} style={{ color: 'var(--primary-blue)' }} /> 
                      <div style={{ display: 'flex', flexDirection: 'column', textAlign: 'left' }}>
                        <span>View AI Thinking Process & Metrics</span>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 'normal' }}>(CV Extractions & VLM Triage Logs)</span>
                      </div>
                    </div>
                    {showThinking ? <FaChevronUp size={20} /> : <FaChevronDown size={20} />}
                  </button>

                  {showThinking && (
                    <div className="thinking-content">
                      <h4 className="reasoning-sub-header">Biomarker Extraction (CV Analysis)</h4>
                      <div className="metric-grid">
                         {analysisResult.cv_metrics && Object.entries(analysisResult.cv_metrics).map(([key, val]) => (
                            key !== 'annotated_path' && (
                              <div key={key} className="metric-card">
                                <span className="metric-label">{key.replace(/_/g, ' ').toUpperCase()}</span>
                                <span className="metric-value">{val}</span>
                              </div>
                            )
                         ))}
                      </div>

                      <h4 className="reasoning-sub-header">Vision Language Model (VLM) Triage</h4>
                      <div className="triage-grid">
                         {analysisResult.triage && Object.entries(analysisResult.triage).map(([key, val]) => (
                            <div key={key} className="triage-item">
                              <span className="triage-title">{key.replace(/_/g, ' ').toUpperCase()}</span>
                              <span className="triage-value">{val?.toString()}</span>
                            </div>
                         ))}
                      </div>
                    </div>
                  )}

                  <div style={{ display: 'grid', gridTemplateColumns: 'minmax(300px, 1fr) 2fr', gap: '30px', marginTop: '30px' }}>
                    <div>
                      <h4 style={{ color: 'var(--text-muted)', marginBottom: '10px', textTransform: 'uppercase', letterSpacing: '1px', fontSize: '0.85rem' }}>
                        Annotated Scan
                      </h4>
                      <div style={{ background: 'var(--section-bg)', padding: '15px', borderRadius: '12px', border: '1px solid var(--border-color)', textAlign: 'center' }}>
                        <img 
                          src={`http://localhost:8000/${analysisResult.cv_metrics.annotated_path}?t=${Date.now()}`} 
                          alt="Annotated Clinical Analysis"
                          style={{ width: '100%', borderRadius: '8px', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                        />
                      </div>
                    </div>

                    <div>
                      <h4 style={{ color: 'var(--text-muted)', marginBottom: '10px', textTransform: 'uppercase', letterSpacing: '1px', fontSize: '0.85rem' }}>
                        Specialist AI Report
                      </h4>
                      <div className="markdown-container prose-styles" style={{ margin: 0 }}>
                        <ReactMarkdown>{analysisResult.report}</ReactMarkdown> 
                      </div>
                    </div>
                  </div>

                  <button onClick={clearSelection} className="med-btn-primary" style={{ marginTop: '30px' }}>
                    Start New Consultation
                  </button>
                  
                </div>
              )}
            </div>
          </div>
        )}

        {/* 🌟 TAB 2: CONSULTATION HISTORY (NOW FULLY FUNCTIONAL) */}
        {activeTab === 'history' && (
          <div style={{ animation: 'fadeIn 0.3s ease', maxWidth: '900px' }}>
            <h2 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>Consultation History</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem', marginBottom: '40px' }}>
              Review past AI reports and tracked structural wound metrics.
            </p>

            {consultationHistory.length === 0 ? (
              <div className="med-section" style={{ textAlign: 'center', padding: '60px 20px' }}>
                <FaClockRotateLeft size={50} style={{ color: 'var(--text-muted)', opacity: 0.5, marginBottom: '20px' }} />
                <h3 style={{ color: 'var(--text-muted)' }}>No previous consultations found.</h3>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                {consultationHistory.map((record) => {
                  const isExpanded = expandedHistoryId === record.id;
                  const dateObj = new Date(record.timestamp);
                  const formattedDate = dateObj.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
                  const formattedTime = dateObj.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

                  return (
                    <div key={record.id} style={{ background: 'var(--card-bg)', borderRadius: '12px', border: '1px solid var(--border-color)', overflow: 'hidden', boxShadow: '0 2px 8px rgba(0,0,0,0.02)' }}>
                      
                      {/* Accordion Header */}
                      <button 
                        onClick={() => setExpandedHistoryId(isExpanded ? null : record.id)}
                        style={{ width: '100%', padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'transparent', border: 'none', cursor: 'pointer', textAlign: 'left' }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                          <div style={{ background: 'rgba(13, 148, 136, 0.1)', color: 'var(--primary-teal)', padding: '12px', borderRadius: '8px' }}>
                            <FaCalendarDays size={20} />
                          </div>
                          <div>
                            <h3 style={{ color: 'var(--text-main)', fontSize: '1.1rem', margin: '0 0 5px 0' }}>
                              {record.triage?.primary_anomaly || 'Clinical Anomaly Scan'}
                            </h3>
                            <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                              {formattedDate} at {formattedTime} • Route: {record.triage?.recommended_specialist_routing?.replace('_agent', '').toUpperCase() || 'GENERAL'}
                            </span>
                          </div>
                        </div>
                        {isExpanded ? <FaChevronUp style={{ color: 'var(--text-muted)' }} /> : <FaChevronDown style={{ color: 'var(--text-muted)' }} />}
                      </button>

                      {/* Accordion Body (The Report) */}
                      {isExpanded && (
                        <div style={{ padding: '0 20px 20px 20px', borderTop: '1px solid var(--border-color)', marginTop: '10px', paddingTop: '20px' }}>
                          <div className="prose-styles">
                            <ReactMarkdown>{record.report}</ReactMarkdown>
                          </div>
                        </div>
                      )}

                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {/* 🌟 TAB 3: CLINICAL PROFILE (NOW FULLY HYDRATED) */}
        {activeTab === 'settings' && userData && (
          <div style={{ animation: 'fadeIn 0.3s ease', maxWidth: '800px' }}>
            <h2 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>Electronic Health Record</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem', marginBottom: '40px' }}>
              This data acts as the baseline for your Agentic AI consultations.
            </p>
            
            <div className="med-card">
              {/* Demographics */}
              <div className="med-section">
                <h3 className="med-section-header"><FaAddressCard /> Demographics</h3>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
                  <p><strong>Name:</strong> {userData.personal_info.full_name}</p>
                  <p><strong>DOB:</strong> {userData.personal_info.dob}</p>
                  <p><strong>Age:</strong> {userData.personal_info.age} years</p>
                  <p><strong>Sex:</strong> {userData.personal_info.biological_sex}</p>
                </div>
              </div>

              {/* Critical Risks */}
              <div className="med-section">
                <h3 className="med-section-header" style={{ color: 'var(--danger-red)' }}><FaShieldVirus /> Critical Risk Factors</h3>
                <div style={{ display: 'flex', gap: '15px', flexWrap: 'wrap' }}>
                  {userData.clinical_profile.is_diabetic && <span style={{ background: '#fef2f2', color: '#dc2626', padding: '6px 12px', borderRadius: '20px', fontWeight: 'bold', fontSize: '0.9rem' }}>Diabetic</span>}
                  {userData.clinical_profile.on_blood_thinners && <span style={{ background: '#fef2f2', color: '#dc2626', padding: '6px 12px', borderRadius: '20px', fontWeight: 'bold', fontSize: '0.9rem' }}>Blood Thinners</span>}
                  {userData.clinical_profile.is_immunocompromised && <span style={{ background: '#fef2f2', color: '#dc2626', padding: '6px 12px', borderRadius: '20px', fontWeight: 'bold', fontSize: '0.9rem' }}>Immunocompromised</span>}
                  {userData.clinical_profile.history_of_skin_cancer && <span style={{ background: '#fef2f2', color: '#dc2626', padding: '6px 12px', borderRadius: '20px', fontWeight: 'bold', fontSize: '0.9rem' }}>Skin Cancer History</span>}
                  
                  {!userData.clinical_profile.is_diabetic && !userData.clinical_profile.on_blood_thinners && !userData.clinical_profile.is_immunocompromised && !userData.clinical_profile.history_of_skin_cancer && (
                    <span style={{ color: 'var(--text-muted)' }}>No critical risk factors reported.</span>
                  )}
                </div>
              </div>

              {/* General History */}
              <div className="med-section" style={{ marginBottom: 0 }}>
                <h3 className="med-section-header"><FaNotesMedical /> Medical History</h3>
                <p style={{ marginBottom: '10px' }}><strong>Allergies:</strong> {userData.clinical_profile.known_allergies?.length > 0 ? userData.clinical_profile.known_allergies.join(", ") : "None reported"}</p>
                <p style={{ marginBottom: '10px' }}><strong>Medications:</strong> {userData.clinical_profile.current_medications?.length > 0 ? userData.clinical_profile.current_medications.join(", ") : "None reported"}</p>
                <p><strong>Background:</strong> {userData.clinical_profile.general_background || "None provided."}</p>
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}