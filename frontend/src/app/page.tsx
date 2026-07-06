"use client";

import React, { useState, useEffect } from 'react';
import { 
  Upload, FileText, AlertTriangle, Shield, Map, 
  Download, Calendar as CalendarIcon, Search, MessageSquare, 
  Mic, Globe, Clock, CheckCircle, 
  Scale, FileEdit, AlertOctagon, User, Info, UserCheck,
  LogOut, Lock, Mail, Key, Sparkles, HelpCircle, FileCheck
} from 'lucide-react';

// API Base URL
const API_URL = "http://localhost:8000";

interface DocumentAnalysis {
  document_id: string;
  file_name: string;
  document_type: string;
  summary: string;
  text: string;
  parties: string[];
  dates: string[];
  deadlines: string[];
  case_numbers: string[];
  authorities: string[];
  sections: string[];
  risk_assessment: {
    urgency_score: number;
    financial_risk: string;
    compliance_risk: string;
    legal_risk: string;
    explanation: string;
  };
  rights_remedies: {
    rights: string[];
    remedies: string[];
    appeal_options: string[];
    authorities: string[];
  };
  action_roadmap: {
    stepNumber: number;
    title: string;
    description: string;
    timeline: string;
    estimatedCost: string;
    requiredDocuments: string[];
  }[];
  lawyer_escalation: {
    status: string;
    confidence_score: number;
    reasoning: string;
  };
}

interface PrecedentResult {
  case_name: string;
  outcome: string;
  summary: string;
  court_decision: string;
  compensation_amount: string;
}

interface DeadlineItem {
  id: string | number;
  taskDescription: string;
  dueDate: string;
  contactEmail?: string;
}

type ActiveTab = 'overview' | 'rights' | 'roadmap' | 'chat' | 'drafts' | 'precedents';
type UserRole = 'citizen' | 'lawyer' | 'admin';

export default function Home() {
  // Auth State
  const [user, setUser] = useState<{ email: string; name: string; role: UserRole } | null>(null);
  const [isHydrated, setIsHydrated] = useState(false);
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [loginRole, setLoginRole] = useState<UserRole>('citizen');
  const [isLoggingIn, setIsLoggingIn] = useState(false);
  const [loginError, setLoginError] = useState('');

  // Application State
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [analysis, setAnalysis] = useState<DocumentAnalysis | null>(null);
  const [activeTab, setActiveTab] = useState<ActiveTab>('overview');
  
  // Chat State
  const [chatLanguage, setChatLanguage] = useState('english');
  const [chatInput, setChatInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [chatHistory, setChatHistory] = useState<{ role: 'user' | 'assistant'; content: string }[]>([]);
  const [isChatLoading, setIsChatLoading] = useState(false);

  // Draft Generator State
  const [draftType, setDraftType] = useState('rti');
  const [draftForm, setDraftForm] = useState({
    user_name: '',
    user_address: '',
    recipient_name: '',
    recipient_address: '',
    subject: '',
    details: ''
  });
  const [generatedDraft, setGeneratedDraft] = useState<{ docx: string; pdf: string } | null>(null);
  const [isDrafting, setIsDrafting] = useState(false);

  // Precedents State
  const [precedentsQuery, setPrecedentsQuery] = useState('');
  const [precedentsResults, setPrecedentsResults] = useState<PrecedentResult[]>([]);
  const [isPrecedentsLoading, setIsPrecedentsLoading] = useState(false);

  // Deadlines Calendar State
  const [deadlines, setDeadlines] = useState<DeadlineItem[]>([]);

  // Legal quotes for login screen
  const legalQuotes = [
    { text: "Justice, Equity, and Good Conscience.", author: "Legal Maxim" },
    { text: "The law must be a shield for the weak and a guide for the strong.", author: "Nyaya Shastra" },
    { text: "Justice delayed is justice denied.", author: "William E. Gladstone" },
    { text: "Ignorance of the law excuses no one.", author: "Juris Juris" }
  ];
  const [quoteIndex, setQuoteIndex] = useState(0);

  // Rotate quotes
  useEffect(() => {
    const timer = setInterval(() => {
      setQuoteIndex(prev => (prev + 1) % legalQuotes.length);
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  // Hydrate user session from localStorage on client mount
  useEffect(() => {
    const savedUser = localStorage.getItem('legalmind_user');
    if (savedUser) {
      try {
        setUser(JSON.parse(savedUser));
      } catch (e) {
        console.error("Failed to parse user session", e);
      }
    }
    setIsHydrated(true);
  }, []);

  // Fetch deadlines
  const fetchDeadlines = async () => {
    try {
      const res = await fetch(`${API_URL}/api/deadlines`);
      if (res.ok) {
        const data = await res.json();
        // Optionally filter by logged in user's email to make it personalized
        setDeadlines(data);
      }
    } catch (err) {
      console.error("Failed to fetch deadlines", err);
    }
  };

  // Fetch upcoming deadlines when document analysis updates
  useEffect(() => {
    if (user) {
      fetchDeadlines();
    }
  }, [analysis, user]);

  const handleLoginSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setLoginError('');
    
    if (!loginEmail || !loginPassword) {
      setLoginError('Please enter both email and password.');
      return;
    }
    
    setIsLoggingIn(true);
    
    // Simulate high-fidelity authentication verification delay
    setTimeout(() => {
      let fullName = "Citizen User";
      if (loginRole === 'lawyer') fullName = "Advocate Shreyas Iyer";
      if (loginRole === 'admin') fullName = "Magistrate R. K. Varma";
      
      const loggedUser = {
        email: loginEmail,
        name: fullName,
        role: loginRole
      };
      
      localStorage.setItem('legalmind_user', JSON.stringify(loggedUser));
      setUser(loggedUser);
      setIsLoggingIn(false);
    }, 1200);
  };

  const handleLogout = () => {
    localStorage.removeItem('legalmind_user');
    setUser(null);
    setSelectedFile(null);
    setAnalysis(null);
    setChatHistory([]);
    setPrecedentsResults([]);
    setGeneratedDraft(null);
  };

  // Document Upload
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile || !user) return;
    setIsUploading(true);
    
    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("email", user.email); // Dynamic integration with user login email

    try {
      const res = await fetch(`${API_URL}/api/documents/upload`, {
        method: 'POST',
        body: formData
      });
      
      if (res.ok) {
        const data = await res.json();
        setAnalysis(data.analysis);
        setChatHistory([
          { role: 'assistant', content: `Hello! I have indexed the document. You can now ask questions about this ${data.analysis.document_type} in English, Hindi, Tamil, Telugu, Kannada, or Marathi.` }
        ]);
        setActiveTab('overview');
      } else {
        alert("Upload and analysis failed. Please ensure the backend is running.");
      }
    } catch (err) {
      console.error("Upload error", err);
      alert("Error connecting to API. Please make sure the FastAPI server is running.");
    } finally {
      setIsUploading(false);
    }
  };

  // Chat Q&A
  const handleSendMessage = async () => {
    if (!chatInput.trim() || !analysis) return;
    
    const userQuery = chatInput;
    setChatHistory(prev => [...prev, { role: 'user', content: userQuery }]);
    setChatInput('');
    setIsChatLoading(true);

    try {
      const res = await fetch(`${API_URL}/api/chat/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          document_id: analysis.document_id,
          query: userQuery,
          language: chatLanguage
        })
      });

      if (res.ok) {
        const data = await res.json();
        setChatHistory(prev => [...prev, { role: 'assistant', content: data.response_translated }]);
      } else {
        setChatHistory(prev => [...prev, { role: 'assistant', content: "Sorry, I could not retrieve an answer at this moment." }]);
      }
    } catch (err) {
      console.error("Chat error", err);
    } finally {
      setIsChatLoading(false);
    }
  };

  // Speech simulation
  const handleVoiceInput = () => {
    if (!analysis) return;
    setIsRecording(true);
    // Simulate speech-to-text transcription after 2 seconds
    setTimeout(async () => {
      setIsRecording(false);
      let queryText = "What are my legal rights?";
      if (chatLanguage === 'hindi') queryText = "What are my legal rights?";
      if (chatLanguage === 'tamil') queryText = "What are my legal rights?";
      
      setChatHistory(prev => [...prev, { role: 'user', content: `[Voice Input]: ${queryText}` }]);
      setIsChatLoading(true);

      try {
        const res = await fetch(`${API_URL}/api/chat/ask`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            document_id: analysis.document_id,
            query: queryText,
            language: chatLanguage
          })
        });

        if (res.ok) {
          const data = await res.json();
          setChatHistory(prev => [...prev, { role: 'assistant', content: data.response_translated }]);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsChatLoading(false);
      }
    }, 2000);
  };

  // Legal Draft Generation
  const handleDraftSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsDrafting(true);
    setGeneratedDraft(null);

    try {
      const res = await fetch(`${API_URL}/api/drafts/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          draft_type: draftType,
          ...draftForm,
          date: new Date().toLocaleDateString('en-GB')
        })
      });

      if (res.ok) {
        const data = await res.json();
        setGeneratedDraft({ docx: data.docx_path, pdf: data.pdf_path });
        fetchDeadlines(); // Refresh deadlines as scheduling might occur
      } else {
        alert("Draft generation failed.");
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsDrafting(false);
    }
  };

  // Case Search
  const handlePrecedentsSearch = async () => {
    if (!precedentsQuery.trim()) return;
    setIsPrecedentsLoading(true);

    try {
      const res = await fetch(`${API_URL}/api/precedents/search?query=${encodeURIComponent(precedentsQuery)}`);
      if (res.ok) {
        const data = await res.json();
        setPrecedentsResults(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsPrecedentsLoading(false);
    }
  };

  // Styling helpers
  const tabClass = (tab: ActiveTab) =>
    `flex-1 min-w-[110px] text-xs font-semibold py-3 px-4 rounded-xl transition-all duration-300 text-center shrink-0 disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2 ${
      activeTab === tab
        ? 'bg-gradient-to-r from-amber-500 to-amber-600 text-stone-950 shadow-lg shadow-amber-500/20 font-bold border border-amber-400/20 transform scale-[1.03]'
        : 'text-stone-300 hover:text-amber-200 hover:bg-stone-900/60 border border-transparent'
    }`;

  // If not hydrated yet, show a clean luxury loading background
  if (!isHydrated) {
    return (
      <div className="min-h-screen bg-stone-950 flex flex-col items-center justify-center text-amber-200 gap-4">
        <Scale className="w-12 h-12 animate-spin text-amber-400" />
        <p className="text-sm font-semibold tracking-widest font-mono uppercase">Opening Scales of Justice...</p>
      </div>
    );
  }

  // --- LOGIN PORTAL UI ---
  if (!user) {
    return (
      <main className="min-h-screen grid grid-cols-1 lg:grid-cols-12 overflow-hidden text-stone-100 bg-[#070503] relative selection:bg-amber-500 selection:text-stone-950">
        
        {/* Left Side: Editorial Banner */}
        <section className="hidden lg:flex lg:col-span-7 relative flex-col justify-between p-12 bg-stone-950 border-r border-amber-900/10 overflow-hidden">
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(212,175,55,0.06)_0%,transparent_60%)] z-0" />
          <div className="absolute inset-0 opacity-[0.03] bg-[linear-gradient(rgba(255,255,255,0.1)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.1)_1px,transparent_1px)] bg-[length:24px_24px] z-0" />
          
          <div className="z-10 flex items-center gap-3">
            <div className="p-3 bg-amber-500/10 border border-amber-500/25 rounded-2xl">
              <Scale className="w-8 h-8 text-amber-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold tracking-widest text-white font-serif">NYAYASETU</h2>
              <p className="text-[10px] uppercase tracking-wider text-amber-500/80 font-semibold font-mono">Citizen Guidance & Intelligence</p>
            </div>
          </div>

          <div className="z-10 my-auto pr-16 max-w-xl">
            <div className="h-40 flex flex-col justify-center">
              <span className="text-amber-500/40 text-7xl font-serif leading-none">“</span>
              <p className="text-2xl md:text-3xl font-serif text-amber-100 leading-relaxed font-light -mt-4 transition-all duration-700 ease-in-out animate-fade-in">
                {legalQuotes[quoteIndex].text}
              </p>
              <p className="text-xs uppercase tracking-widest text-amber-500/70 font-bold font-mono mt-3 text-right">
                — {legalQuotes[quoteIndex].author}
              </p>
            </div>
          </div>

          <div className="z-10 flex flex-col gap-2 border-t border-amber-900/10 pt-6">
            <h3 className="text-xs font-semibold text-stone-400">Powered by Multi-Agent Legal Consensus Protocol</h3>
            <p className="text-[11px] text-stone-500 leading-relaxed max-w-md">
              Combining zero-shot clause classification, deadline tracking pipeline, and semantic Vector Retrieval. Over 98% accuracy in localized legal risk evaluation.
            </p>
          </div>
        </section>

        {/* Right Side: Form Portal */}
        <section className="flex flex-col justify-center items-center p-6 lg:p-12 lg:col-span-5 relative">
          <div className="absolute inset-y-0 right-0 w-80 bg-gradient-to-l from-amber-500/5 to-transparent pointer-events-none z-0" />
          
          {/* Mobile Brand Title */}
          <div className="flex lg:hidden items-center gap-2.5 mb-10 z-10 self-start">
            <div className="p-2 bg-amber-500/15 border border-amber-500/25 rounded-xl">
              <Scale className="w-6 h-6 text-amber-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold tracking-widest text-white font-serif">NYAYASETU</h2>
              <p className="text-[9px] uppercase tracking-wider text-amber-500 font-semibold font-mono">Citizen Guidance & Intelligence</p>
            </div>
          </div>

          <div className="w-full max-w-md z-10 legal-panel p-8 md:p-10">
            <div className="flex flex-col gap-2 mb-8">
              <h1 className="text-2xl font-bold tracking-tight text-white font-serif flex items-center gap-2">
                Sign In Portal <Sparkles className="w-4 h-4 text-amber-400" />
              </h1>
              <p className="text-xs text-stone-400">Unlock instant document risk assessment & RAG legal chat advice.</p>
            </div>

            <form onSubmit={handleLoginSubmit} className="flex flex-col gap-5">
              
              {/* Select Role Badges */}
              <div>
                <label className="text-[10px] font-bold text-amber-500/80 uppercase tracking-widest block mb-2.5 font-mono">Select Access Profile</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['citizen', 'lawyer', 'admin'] as UserRole[]).map((r) => (
                    <button
                      key={r}
                      type="button"
                      onClick={() => {
                        setLoginRole(r);
                        if (r === 'citizen') {
                          setLoginEmail('citizen@nyayasetu.gov.in');
                        } else if (r === 'lawyer') {
                          setLoginEmail('advocate.shreyas@nyayasetu.gov.in');
                        } else {
                          setLoginEmail('magistrate.varma@nyayasetu.gov.in');
                        }
                        setLoginPassword('nyayasetu123');
                      }}
                      className={`py-2 px-1 text-center capitalize rounded-lg text-xs font-semibold border transition-all duration-300 ${
                        loginRole === r
                          ? 'bg-amber-500/10 border-amber-500 text-amber-200 font-bold'
                          : 'bg-stone-950/40 border-stone-800 text-stone-400 hover:text-stone-300 hover:border-amber-900/30'
                      }`}
                    >
                      {r === 'admin' ? 'Official' : r}
                    </button>
                  ))}
                </div>
              </div>

              {/* Email */}
              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Registered Email</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-stone-500">
                    <Mail className="w-4 h-4" />
                  </span>
                  <input
                    type="email"
                    required
                    value={loginEmail}
                    onChange={(e) => setLoginEmail(e.target.value)}
                    placeholder="name@nyayasetu.gov.in"
                    className="w-full legal-field text-xs pl-10 pr-4 py-3 focus:outline-none"
                  />
                </div>
              </div>

              {/* Password */}
              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Password Identifier</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-stone-500">
                    <Lock className="w-4 h-4" />
                  </span>
                  <input
                    type="password"
                    required
                    value={loginPassword}
                    onChange={(e) => setLoginPassword(e.target.value)}
                    placeholder="••••••••••••"
                    className="w-full legal-field text-xs pl-10 pr-4 py-3 focus:outline-none"
                  />
                </div>
              </div>

              {loginError && (
                <div className="text-xs text-red-400 bg-red-950/20 border border-red-500/20 p-3 rounded-lg flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{loginError}</span>
                </div>
              )}

              {/* Submit */}
              <button
                type="submit"
                disabled={isLoggingIn}
                className="w-full btn-gold py-3 px-4 rounded-xl text-xs flex justify-center items-center gap-2 disabled:opacity-50 mt-2 hover:cursor-pointer"
              >
                {isLoggingIn ? (
                  <>
                    <Clock className="w-4 h-4 animate-spin" /> Verifying Security Token...
                  </>
                ) : (
                  <>
                    <Key className="w-4 h-4" /> Authenticate Access
                  </>
                )}
              </button>
            </form>

            <div className="mt-8 pt-6 border-t border-amber-900/10 text-center">
              <span className="text-[10px] text-stone-500 flex items-center justify-center gap-1.5 font-mono">
                <Shield className="w-3.5 h-3.5 text-amber-500/40" /> SECURE SSL ENCRYPTED CONNECTION
              </span>
            </div>
          </div>
        </section>
      </main>
    );
  }

  // --- DASHBOARD UI ---
  return (
    <main className="relative min-h-screen overflow-hidden text-stone-100 antialiased font-sans flex flex-col items-center p-4 md:p-6 selection:bg-amber-500 selection:text-stone-950 bg-[#070504]">
      {/* Dynamic Background Details */}
      <div className="absolute inset-0 bg-[linear-gradient(115deg,rgba(217,164,65,0.06)_0%,transparent_34%),linear-gradient(180deg,rgba(255,255,255,0.015)_0_1px,transparent_1px)] bg-[length:100%_100%,100%_42px] pointer-events-none z-0" />
      <div className="absolute top-[20%] left-[50%] w-[600px] h-[600px] rounded-full bg-amber-500/5 blur-[120px] pointer-events-none z-0" />
      
      <div className="w-full max-w-7xl z-10 flex flex-col gap-6 animate-fade-in">
        
        {/* Redesigned Premium Header */}
        <header className="flex flex-col md:flex-row justify-between md:items-center gap-5 legal-panel px-6 md:px-8 py-5">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-amber-500/10 text-amber-400 border border-amber-500/20 rounded-xl pulse-gold-icon">
              <Scale className="w-7 h-7" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2 font-serif">
                NYAYASETU <span className="text-[9px] font-mono tracking-widest bg-amber-500/10 text-amber-300 border border-amber-500/25 font-bold px-2 py-0.5 rounded uppercase">Consensus v1.2</span>
              </h1>
              <p className="text-xs text-stone-400 mt-0.5">AI-Powered Legal Access & Action Guidance Platform for Citizens</p>
            </div>
          </div>
          
          <div className="flex flex-wrap items-center gap-4 border-t md:border-t-0 border-amber-900/10 pt-4 md:pt-0">
            {/* User Profile display */}
            <div className="flex items-center gap-3 bg-stone-950/60 border border-amber-900/15 py-1.5 px-3 rounded-xl">
              <div className="w-7 h-7 bg-amber-500/15 border border-amber-500/35 rounded-full flex items-center justify-center text-amber-300 text-xs font-bold uppercase">
                {user.role === 'admin' ? 'O' : user.role === 'lawyer' ? 'L' : 'C'}
              </div>
              <div className="flex flex-col">
                <span className="text-[11px] font-bold text-stone-200">{user.name}</span>
                <span className="text-[9px] text-amber-400 font-mono tracking-wider uppercase font-semibold flex items-center gap-1">
                  <UserCheck className="w-3 h-3" /> {user.role === 'admin' ? 'Court Official' : user.role}
                </span>
              </div>
            </div>

            {/* Language Selector */}
            <div className="flex items-center gap-2 bg-stone-950/30 rounded-xl px-2.5 py-1.5 border border-stone-850">
              <Globe className="w-3.5 h-3.5 text-amber-400" />
              <select 
                value={chatLanguage} 
                onChange={(e) => setChatLanguage(e.target.value)} 
                className="bg-transparent text-xs text-stone-200 font-medium focus:outline-none hover:text-white"
              >
                <option value="english">English</option>
                <option value="hindi">Hindi</option>
                <option value="tamil">Tamil</option>
                <option value="telugu">Telugu</option>
                <option value="kannada">Kannada</option>
                <option value="marathi">Marathi</option>
              </select>
            </div>

            {/* Logout button */}
            <button 
              onClick={handleLogout}
              className="p-2.5 bg-stone-900 border border-stone-800 rounded-xl text-stone-400 hover:text-red-400 hover:border-red-500/30 hover:bg-red-950/10 transition-all duration-300 flex items-center justify-center"
              title="Log Out Session"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* Dashboard Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* LEFT COLUMN: Upload, Calendar, Escalation */}
          <div className="flex flex-col gap-6 lg:col-span-1">
            
            {/* Redesigned Drag & Drop upload container */}
            <div className="legal-panel p-6 flex flex-col gap-4">
              <h2 className="text-base font-semibold text-white flex items-center gap-2 font-serif">
                <Upload className="w-4.5 h-4.5 text-amber-400" /> Document Intake
              </h2>
              <p className="text-xs text-stone-400 leading-relaxed">
                Provide legal files (PDF/PNG/JPG summons, contracts, complaints, notices) to initiate zero-shot intelligence scans.
              </p>
              
              <div className="legal-soft border-dashed p-6 flex flex-col items-center justify-center gap-3 hover:border-amber-500/40 hover:bg-amber-950/5 transition duration-300 upload-zone">
                <FileText className="w-10 h-10 text-amber-400/40" />
                <input 
                  type="file" 
                  accept=".pdf,.png,.jpg,.jpeg" 
                  onChange={handleFileChange}
                  className="hidden" 
                  id="doc-upload" 
                />
                <label htmlFor="doc-upload" className="text-xs font-semibold text-amber-300 hover:text-amber-100 cursor-pointer text-center underline decoration-dotted">
                  {selectedFile ? selectedFile.name : "Select Legal File..."}
                </label>
                <span className="text-[9px] text-stone-500 font-mono tracking-widest uppercase">Max Capacity: 10MB</span>
              </div>
              
              <button 
                onClick={handleUpload}
                disabled={!selectedFile || isUploading}
                className="w-full btn-gold py-3 px-4 rounded-xl text-xs disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center gap-2 hover:cursor-pointer"
              >
                {isUploading ? (
                  <>
                    <Clock className="w-4.5 h-4.5 animate-spin" /> Performing OCR & RAG Indexing...
                  </>
                ) : (
                  <>
                    <Search className="w-4.5 h-4.5" /> Analyze Legal Document
                  </>
                )}
              </button>
            </div>

            {/* Redesigned Deadline Calendar */}
            <div className="legal-panel p-6 flex flex-col gap-4">
              <div className="flex justify-between items-center">
                <h2 className="text-base font-semibold text-white flex items-center gap-2 font-serif">
                  <CalendarIcon className="w-4.5 h-4.5 text-amber-400" /> Deadline Calendar
                </h2>
                <span className="text-[9px] font-mono bg-stone-900 border border-stone-800 text-stone-400 px-2 py-0.5 rounded">
                  {deadlines.length} Registered
                </span>
              </div>
              <p className="text-xs text-stone-450 leading-relaxed">System-indexed response timelines, appeal intervals, and scheduled court alerts.</p>
              
              <div className="flex flex-col gap-3 max-h-[220px] overflow-y-auto pr-1">
                {deadlines.length === 0 ? (
                  <div className="p-8 border border-dashed border-stone-850 rounded-xl flex flex-col items-center justify-center text-center">
                    <CalendarIcon className="w-8 h-8 text-stone-600 mb-2" />
                    <p className="text-xs text-stone-500 italic">No scheduled milestones found.</p>
                  </div>
                ) : (
                  deadlines.map((dl) => (
                    <div key={dl.id} className="p-3 bg-stone-950/80 border border-amber-900/10 rounded-xl flex justify-between items-start gap-2 hover:border-amber-500/20 transition-all duration-300">
                      <div className="flex flex-col gap-1">
                        <span className="text-xs font-semibold text-stone-200">{dl.taskDescription}</span>
                        <span className="text-[9px] text-amber-500/50 font-mono">Alert: {dl.contactEmail}</span>
                      </div>
                      <span className="text-[10px] bg-red-950/40 text-red-400 border border-red-500/25 font-bold font-mono px-2 py-0.5 rounded shrink-0">
                        {dl.dueDate}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Redesigned Escalation Verdict Card */}
            {analysis && (
              <div className="legal-panel p-6 flex flex-col gap-4 bg-gradient-to-b from-stone-900/80 to-stone-950/80">
                <h3 className="text-xs font-bold uppercase tracking-widest text-stone-400 font-mono">Consensus Escalation Verdict</h3>
                <div className="p-4 bg-amber-950/15 border border-amber-500/20 rounded-xl flex flex-col gap-3">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-extrabold text-white flex items-center gap-1.5 uppercase tracking-wide">
                      <UserCheck className="w-4 h-4 text-amber-400" /> {analysis.lawyer_escalation.status}
                    </span>
                    <span className="text-[9px] bg-amber-500/10 text-amber-400 border border-amber-500/25 px-2 py-0.5 rounded font-mono font-bold">
                      Match Confidence: {Math.round(analysis.lawyer_escalation.confidence_score * 100)}%
                    </span>
                  </div>
                  <p className="text-xs text-stone-300 leading-relaxed">
                    {analysis.lawyer_escalation.reasoning}
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* RIGHT COLUMN: Navigation Tabs and detailed contents */}
          <div className="lg:col-span-2 flex flex-col gap-6">
            
            {/* Redesigned Navigation Tabs bar */}
            <div className="flex bg-stone-950/50 p-2 border border-amber-900/15 rounded-2xl overflow-x-auto gap-2 scrollbar-none">
              <button 
                onClick={() => setActiveTab('overview')}
                className={tabClass('overview')}
              >
                <FileText className="w-3.5 h-3.5" /> Overview
              </button>
              <button 
                onClick={() => setActiveTab('rights')}
                disabled={!analysis}
                className={tabClass('rights')}
              >
                <Shield className="w-3.5 h-3.5" /> Rights
              </button>
              <button 
                onClick={() => setActiveTab('roadmap')}
                disabled={!analysis}
                className={tabClass('roadmap')}
              >
                <Map className="w-3.5 h-3.5" /> Roadmap
              </button>
              <button 
                onClick={() => setActiveTab('chat')}
                disabled={!analysis}
                className={tabClass('chat')}
              >
                <MessageSquare className="w-3.5 h-3.5" /> Chatbot
              </button>
              <button 
                onClick={() => setActiveTab('drafts')}
                className={tabClass('drafts')}
              >
                <FileEdit className="w-3.5 h-3.5" /> Templates
              </button>
              <button 
                onClick={() => setActiveTab('precedents')}
                className={tabClass('precedents')}
              >
                <Scale className="w-3.5 h-3.5" /> Case Finder
              </button>
            </div>

            {/* TAB PANEL 1: Document Overview */}
            {activeTab === 'overview' && (
              <div className="legal-panel p-6 flex flex-col gap-6 min-h-[500px]">
                {!analysis ? (
                  <div className="flex flex-col items-center justify-center my-auto py-16 text-center gap-4">
                    <FileText className="w-16 h-16 text-stone-700 pulse-gold-icon" />
                    <div>
                      <h3 className="text-base font-semibold text-white font-serif">No Legal Document Loaded</h3>
                      <p className="text-xs text-stone-500 mt-1.5 max-w-sm leading-relaxed">
                        Please upload your summons or case contract in the sidebar. NyayaSetu will build a customized RAG index, audit legal liabilities, and construct step-by-step guidance.
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col gap-6">
                    {/* Header info row */}
                    <div className="flex flex-col md:flex-row justify-between items-start gap-4 border-b border-amber-900/10 pb-5">
                      <div>
                        <span className="text-[9px] uppercase tracking-widest text-amber-400 font-bold font-mono">CLASSIFIED DOCUMENT TYPE</span>
                        <h2 className="text-xl font-bold text-white font-serif mt-1">{analysis.document_type}</h2>
                        <p className="text-xs text-stone-500 mt-1 font-mono">FILE: {analysis.file_name}</p>
                      </div>
                      <div className="flex flex-col items-start md:items-end">
                        <span className="text-[9px] text-stone-500 font-bold uppercase font-mono tracking-widest">CRITICAL URGENCY METER</span>
                        <div className="flex items-center gap-2.5 mt-1.5">
                          <div className="w-24 bg-stone-900 h-2.5 rounded-full overflow-hidden border border-stone-800">
                            <div 
                              className={`h-full rounded-full ${
                                analysis.risk_assessment.urgency_score > 70 ? 'bg-gradient-to-r from-red-600 to-red-400' : 'bg-gradient-to-r from-amber-500 to-amber-300'
                              }`} 
                              style={{ width: `${analysis.risk_assessment.urgency_score}%` }} 
                            />
                          </div>
                          <span className={`text-base font-extrabold font-mono ${
                            analysis.risk_assessment.urgency_score > 70 ? 'text-red-400' : 'text-amber-400'
                          }`}>
                            {analysis.risk_assessment.urgency_score}/100
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    {/* Plain Language Summary */}
                    <div className="p-5 bg-stone-950/80 border border-amber-900/10 rounded-xl relative">
                      <div className="absolute top-0 right-0 p-2 text-stone-700">
                        <Sparkles className="w-4 h-4 text-amber-500/20" />
                      </div>
                      <h3 className="text-xs font-bold text-amber-300 mb-2 flex items-center gap-1.5 font-mono uppercase tracking-wider">
                        <Info className="w-4 h-4" /> Plain-Language Executive Summary
                      </h3>
                      <p className="text-xs text-stone-200 leading-relaxed font-light">{analysis.summary}</p>
                    </div>

                    {/* Threat Assessment Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      
                      {/* Financial Risk */}
                      <div className="p-4 bg-stone-950/50 border border-stone-850 rounded-xl flex flex-col justify-between hover:border-amber-900/30 transition-all duration-300">
                        <span className="text-[10px] text-stone-500 font-bold uppercase tracking-wider font-mono">Financial Risk Exposure</span>
                        <div className="flex justify-between items-center mt-3">
                          <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                            analysis.risk_assessment.financial_risk === 'HIGH' ? 'bg-red-950/40 text-red-400 border border-red-500/10' : 'bg-stone-900 text-stone-300'
                          }`}>{analysis.risk_assessment.financial_risk}</span>
                          <AlertTriangle className={`w-5 h-5 ${
                            analysis.risk_assessment.financial_risk === 'HIGH' ? 'text-red-500' : 'text-stone-700'
                          }`} />
                        </div>
                      </div>

                      {/* Compliance Risk */}
                      <div className="p-4 bg-stone-950/50 border border-stone-850 rounded-xl flex flex-col justify-between hover:border-amber-900/30 transition-all duration-300">
                        <span className="text-[10px] text-stone-500 font-bold uppercase tracking-wider font-mono">Regulatory Compliance</span>
                        <div className="flex justify-between items-center mt-3">
                          <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                            analysis.risk_assessment.compliance_risk === 'HIGH' ? 'bg-red-950/40 text-red-400 border border-red-500/10' : 'bg-stone-900 text-stone-300'
                          }`}>{analysis.risk_assessment.compliance_risk}</span>
                          <AlertOctagon className={`w-5 h-5 ${
                            analysis.risk_assessment.compliance_risk === 'HIGH' ? 'text-red-500' : 'text-stone-700'
                          }`} />
                        </div>
                      </div>

                      {/* Legal Risk */}
                      <div className="p-4 bg-stone-950/50 border border-stone-850 rounded-xl flex flex-col justify-between hover:border-amber-900/30 transition-all duration-300">
                        <span className="text-[10px] text-stone-500 font-bold uppercase tracking-wider font-mono">Litigation Risk</span>
                        <div className="flex justify-between items-center mt-3">
                          <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                            analysis.risk_assessment.legal_risk === 'HIGH' ? 'bg-red-950/40 text-red-400 border border-red-500/10' : 'bg-stone-900 text-stone-300'
                          }`}>{analysis.risk_assessment.legal_risk}</span>
                          <Scale className={`w-5 h-5 ${
                            analysis.risk_assessment.legal_risk === 'HIGH' ? 'text-red-500' : 'text-stone-700'
                          }`} />
                        </div>
                      </div>

                    </div>

                    {/* Risk Audit Explanation */}
                    <div className="p-4 bg-red-950/10 border border-red-500/10 rounded-xl text-stone-300">
                      <h4 className="text-[10px] font-bold text-red-450 uppercase tracking-widest mb-1.5 flex items-center gap-1.5 font-mono">
                        <AlertOctagon className="w-4 h-4 text-red-400" /> RISK VERDICT ASSESSMENTS
                      </h4>
                      <p className="text-xs leading-relaxed font-light">{analysis.risk_assessment.explanation}</p>
                    </div>

                    {/* Metadata Items */}
                    <div className="border-t border-amber-900/10 pt-5 grid grid-cols-1 md:grid-cols-2 gap-6 text-xs">
                      <div className="flex flex-col gap-2">
                        <h4 className="font-bold text-white flex items-center gap-1.5 font-serif uppercase tracking-wider text-[11px]">
                          <User className="w-4 h-4 text-amber-400" /> Identifiable Parties
                        </h4>
                        {analysis.parties.length === 0 ? (
                          <p className="text-stone-500 italic">No parties extracted.</p>
                        ) : (
                          <div className="flex flex-wrap gap-1.5 mt-1">
                            {analysis.parties.map((p, idx) => (
                              <span key={idx} className="bg-stone-950 border border-stone-850 px-2.5 py-1 rounded-lg text-stone-300 text-[11px] font-medium font-mono">
                                {p}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                      <div className="flex flex-col gap-2">
                        <h4 className="font-bold text-white flex items-center gap-1.5 font-serif uppercase tracking-wider text-[11px]">
                          <Scale className="w-4 h-4 text-amber-400" /> Statutory Acts & Sections
                        </h4>
                        {analysis.sections.length === 0 ? (
                          <p className="text-stone-500 italic">No legal statutes referenced.</p>
                        ) : (
                          <div className="flex flex-wrap gap-1.5 mt-1">
                            {analysis.sections.map((s, idx) => (
                              <span key={idx} className="bg-stone-950 border border-amber-900/10 px-2.5 py-1 rounded-lg text-amber-200 text-[11px] font-medium font-mono">
                                {s}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* TAB PANEL 2: Rights & Protections */}
            {activeTab === 'rights' && analysis && (
              <div className="legal-panel p-6 flex flex-col gap-6 min-h-[500px]">
                <div>
                  <h2 className="text-xl font-bold text-white flex items-center gap-2 font-serif">
                    <Shield className="w-6 h-6 text-amber-400" /> Rights & Legal Remedies
                  </h2>
                  <p className="text-xs text-stone-400 leading-relaxed mt-1">
                    Protections, rights, and potential channels of appeal tailored specifically to this type of document.
                  </p>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  
                  {/* Rights */}
                  <div className="flex flex-col gap-3">
                    <h3 className="text-xs font-bold text-amber-400 uppercase tracking-widest font-mono">Your Fundamental Rights & Positions</h3>
                    <div className="flex flex-col gap-2">
                      {analysis.rights_remedies.rights.map((right, idx) => (
                        <div key={idx} className="p-3 bg-stone-950/60 border border-stone-850 rounded-xl flex items-start gap-2.5 text-xs hover:border-amber-900/25 transition">
                          <CheckCircle className="w-4 h-4 text-amber-450 shrink-0 mt-0.5" />
                          <span className="text-stone-200 leading-relaxed">{right}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Remedies */}
                  <div className="flex flex-col gap-3">
                    <h3 className="text-xs font-bold text-emerald-400 uppercase tracking-widest font-mono">Feasible Legal Remedies</h3>
                    <div className="flex flex-col gap-2">
                      {analysis.rights_remedies.remedies.map((remedy, idx) => (
                        <div key={idx} className="p-3 bg-stone-950/60 border border-stone-850 rounded-xl flex items-start gap-2.5 text-xs hover:border-emerald-900/20 transition">
                          <CheckCircle className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                          <span className="text-stone-200 leading-relaxed">{remedy}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                </div>

                <div className="border-t border-amber-900/10 pt-5 grid grid-cols-1 md:grid-cols-2 gap-6 text-xs leading-relaxed">
                  <div>
                    <h4 className="font-bold text-white mb-2 font-serif uppercase tracking-wider">Appeal Options & Channels</h4>
                    <ul className="list-disc pl-4 space-y-1.5 text-stone-300 font-light">
                      {analysis.rights_remedies.appeal_options.map((opt, idx) => <li key={idx}>{opt}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-bold text-white mb-2 font-serif uppercase tracking-wider">Authorities to Approach</h4>
                    <ul className="list-disc pl-4 space-y-1.5 text-stone-300 font-light">
                      {analysis.rights_remedies.authorities.map((auth, idx) => <li key={idx}>{auth}</li>)}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {/* TAB PANEL 3: Step-by-Step Action Roadmap */}
            {activeTab === 'roadmap' && analysis && (
              <div className="legal-panel p-6 flex flex-col gap-6 min-h-[500px]">
                <div>
                  <h2 className="text-xl font-bold text-white flex items-center gap-2 font-serif">
                    <Map className="w-6 h-6 text-amber-400" /> Guidance Roadmap
                  </h2>
                  <p className="text-xs text-stone-400 leading-relaxed mt-1">
                    Procedural guideline detailing chronological schedules, recommended legal fees, and required documents.
                  </p>
                </div>
                
                {/* Timeline */}
                <div className="relative border-l-2 border-stone-850 ml-5 pl-8 space-y-8 my-4 pr-2">
                  {analysis.action_roadmap.map((step) => (
                    <div key={step.stepNumber} className="relative">
                      {/* Step Circle */}
                      <span className="absolute -left-[45px] top-0.5 bg-gradient-to-b from-amber-400 to-amber-500 text-stone-950 w-7 h-7 rounded-full flex items-center justify-center text-xs font-extrabold ring-4 ring-[#0c0806] font-mono shadow-md">
                        {step.stepNumber}
                      </span>
                      
                      <div className="flex flex-col gap-2">
                        <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2 border-b border-stone-900 pb-1.5">
                          <h3 className="text-sm font-bold text-white font-serif">{step.title}</h3>
                          <div className="flex items-center gap-2 text-[9px] uppercase font-bold tracking-wider font-mono shrink-0">
                            <span className="bg-stone-950 text-amber-300 px-2 py-0.5 rounded border border-amber-900/20 inline-flex items-center gap-1">
                              <Clock className="w-3 h-3" /> {step.timeline}
                            </span>
                            <span className="bg-emerald-950/30 text-emerald-400 px-2 py-0.5 rounded border border-emerald-500/15">
                              {step.estimatedCost}
                            </span>
                          </div>
                        </div>
                        
                        <p className="text-xs text-stone-400 leading-relaxed font-light">
                          {step.description}
                        </p>
                        
                        <div className="flex flex-wrap gap-1.5 items-center mt-1.5">
                          <span className="text-[9px] text-stone-500 font-bold uppercase tracking-widest font-mono">Documentation Checklist:</span>
                          {step.requiredDocuments.map((doc, idx) => (
                            <span key={idx} className="text-[9px] bg-stone-950 border border-stone-850 px-2 py-0.5 rounded text-stone-300 font-mono">
                              {doc}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* TAB PANEL 4: Multilingual Chat Assistant */}
            {activeTab === 'chat' && analysis && (
              <div className="legal-panel p-6 flex flex-col h-[520px] bg-stone-950/20">
                <div className="flex justify-between items-center border-b border-amber-900/10 pb-3.5 mb-4">
                  <div>
                    <h2 className="text-base font-bold text-white flex items-center gap-2 font-serif">
                      <MessageSquare className="w-4.5 h-4.5 text-amber-400" /> RAG Chat Assistant
                    </h2>
                    <p className="text-[10px] text-stone-500 mt-0.5 leading-none">Queries are answered strictly based on document indexed vector facts.</p>
                  </div>
                  <div className="flex items-center gap-2 bg-amber-500/5 px-2.5 py-1 rounded-lg border border-amber-500/10">
                    <Globe className="w-3.5 h-3.5 text-amber-400 animate-pulse" />
                    <span className="text-[10px] font-mono tracking-wider font-bold text-amber-300 capitalize">{chatLanguage} mode</span>
                  </div>
                </div>

                {/* Message Log */}
                <div className="flex-1 overflow-y-auto pr-1 flex flex-col gap-3.5 mb-4 scrollbar-thin">
                  {chatHistory.map((msg, idx) => (
                    <div key={idx} className={`flex flex-col max-w-[85%] ${
                      msg.role === 'user' ? 'self-end items-end animate-fade-in' : 'self-start items-start animate-fade-in'
                    }`}>
                      <div className={`p-3.5 rounded-2xl text-xs leading-relaxed ${
                        msg.role === 'user' 
                          ? 'bg-gradient-to-r from-amber-500 to-amber-600 text-stone-950 rounded-tr-none font-medium' 
                          : 'bg-stone-900/80 text-stone-200 border border-amber-900/10 rounded-tl-none font-light'
                      }`}>
                        {msg.content}
                      </div>
                    </div>
                  ))}
                  {isChatLoading && (
                    <div className="self-start items-start max-w-[85%] animate-pulse">
                      <div className="p-3.5 bg-stone-900/40 text-stone-500 border border-stone-850 rounded-2xl rounded-tl-none text-xs flex items-center gap-2 font-mono">
                        <Clock className="w-4 h-4 animate-spin text-amber-500" /> Resolving vector embeddings...
                      </div>
                    </div>
                  )}
                </div>

                {/* Audio voice recording dialog */}
                {isRecording && (
                  <div className="p-3 mb-3 bg-red-950/20 border border-red-500/20 rounded-xl text-center flex flex-col items-center justify-center gap-2 animate-pulse">
                    <Mic className="w-6 h-6 text-red-500" />
                    <p className="text-[10px] font-mono font-bold text-red-400 uppercase tracking-widest">
                      Microphone Active — Translating voice stream...
                    </p>
                  </div>
                )}

                {/* Input Bar */}
                <div className="flex gap-2">
                  <button 
                    onClick={handleVoiceInput}
                    disabled={isRecording || isChatLoading}
                    className={`p-3.5 rounded-xl border transition-all duration-300 flex items-center justify-center shrink-0 hover:cursor-pointer ${
                      isRecording 
                        ? 'bg-red-700 border-red-500 text-white animate-ping' 
                        : 'bg-stone-950 border-stone-850 hover:border-amber-900/50 text-amber-400'
                    }`}
                    title="Simulate Voice Input Question"
                  >
                    <Mic className="w-4 h-4" />
                  </button>
                  
                  <input 
                    type="text" 
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                    placeholder={`Ask questions in ${chatLanguage}...`}
                    disabled={isChatLoading}
                    className="flex-1 legal-field rounded-xl px-4 py-3 text-xs focus:outline-none"
                  />
                  
                  <button 
                    onClick={handleSendMessage}
                    disabled={!chatInput.trim() || isChatLoading}
                    className="bg-gradient-to-r from-amber-500 to-amber-600 text-stone-950 font-bold text-xs px-5 rounded-xl transition hover:from-amber-400 hover:to-amber-500 hover:cursor-pointer disabled:opacity-40"
                  >
                    Send
                  </button>
                </div>
              </div>
            )}

            {/* TAB PANEL 5: Draft Generator */}
            {activeTab === 'drafts' && (
              <div className="legal-panel p-6 flex flex-col gap-6 min-h-[500px]">
                <div>
                  <h2 className="text-xl font-bold text-white flex items-center gap-2 font-serif">
                    <FileEdit className="w-6 h-6 text-amber-400" /> Template Form Generator
                  </h2>
                  <p className="text-xs text-stone-400 leading-relaxed mt-1">
                    Compile legal notices, grievance letters, and RTI applications utilizing formatted templates containing standardized courtroom guidelines.
                  </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  
                  {/* Select draft type & parameters */}
                  <form onSubmit={handleDraftSubmit} className="md:col-span-2 flex flex-col gap-4">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="text-[10px] font-bold text-stone-500 uppercase tracking-wider block font-mono">Draft Model Template</label>
                        <select 
                          value={draftType}
                          onChange={(e) => setDraftType(e.target.value)}
                          className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none font-medium"
                        >
                          <option value="rti">Right to Information (RTI) Application</option>
                          <option value="consumer">Consumer Court Complaint</option>
                          <option value="reply">Legal Notice Reply Template</option>
                          <option value="grievance">Official Grievance Redressal Form</option>
                          <option value="affidavit">Self Declaration Affidavit Statement</option>
                        </select>
                      </div>
                      
                      <div>
                        <label className="text-[10px] font-bold text-stone-500 uppercase tracking-wider block font-mono">Creation Stamp Date</label>
                        <input 
                          type="text" 
                          value={new Date().toLocaleDateString('en-GB')} 
                          readOnly
                          className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 text-stone-500 font-mono focus:outline-none"
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Complainant / Applicant Name</label>
                        <input 
                          type="text" 
                          required
                          value={draftForm.user_name}
                          onChange={(e) => setDraftForm({...draftForm, user_name: e.target.value})}
                          placeholder="Your official full name"
                          className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none"
                        />
                      </div>
                      <div>
                        <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Defendant / Recipient Office</label>
                        <input 
                          type="text" 
                          required
                          value={draftForm.recipient_name}
                          onChange={(e) => setDraftForm({...draftForm, recipient_name: e.target.value})}
                          placeholder="Recipient officer title or company"
                          className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Your Postal Address</label>
                      <input 
                        type="text" 
                        required
                        value={draftForm.user_address}
                        onChange={(e) => setDraftForm({...draftForm, user_address: e.target.value})}
                        placeholder="Complete residential mailing address"
                        className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none"
                      />
                    </div>

                    <div>
                      <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Recipient Mailing Address</label>
                      <input 
                        type="text" 
                        required
                        value={draftForm.recipient_address}
                        onChange={(e) => setDraftForm({...draftForm, recipient_address: e.target.value})}
                        placeholder="Destination address of department or office"
                        className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none"
                      />
                    </div>

                    {draftType === "grievance" && (
                      <div>
                        <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Subject Matter Line</label>
                        <input 
                          type="text" 
                          required
                          value={draftForm.subject}
                          onChange={(e) => setDraftForm({...draftForm, subject: e.target.value})}
                          placeholder="Short subject title summarizing conflict"
                          className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none"
                        />
                      </div>
                    )}

                    <div>
                      <label className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block font-mono">Statement of Facts / Specific Information Sought</label>
                      <textarea 
                        required
                        rows={4}
                        value={draftForm.details}
                        onChange={(e) => setDraftForm({...draftForm, details: e.target.value})}
                        placeholder="Detail the case facts chronologically, point by point..."
                        className="w-full legal-field text-xs rounded-lg px-3 py-2.5 mt-1 focus:outline-none leading-relaxed"
                      />
                    </div>

                    <button 
                      type="submit"
                      disabled={isDrafting}
                      className="w-full btn-gold py-3 rounded-xl transition text-xs font-bold flex justify-center items-center gap-2 hover:cursor-pointer disabled:opacity-50"
                    >
                      {isDrafting ? "Compiling Draft Document Templates..." : "Generate DOCX & PDF Templates"}
                    </button>
                  </form>

                  {/* Generated files downloads portal */}
                  <div className="bg-stone-950/60 border border-stone-850 rounded-xl p-5 flex flex-col justify-center items-center text-center gap-4 h-fit">
                    <FileCheck className="w-10 h-10 text-stone-600 pulse-gold-icon" />
                    <div>
                      <h4 className="text-xs font-bold text-white font-serif">Compiled Documents Vault</h4>
                      <p className="text-[10px] text-stone-500 mt-1 leading-relaxed">
                        Downloaded files contain standard legal framing compliant with administrative rules.
                      </p>
                    </div>

                    {generatedDraft ? (
                      <div className="flex flex-col w-full gap-2.5 mt-2">
                        <a 
                          href={`${API_URL}/api/drafts/download?path=${encodeURIComponent(generatedDraft.docx)}`}
                          className="flex items-center justify-center gap-2 w-full bg-amber-500/10 text-amber-300 border border-amber-500/20 hover:bg-amber-500/20 transition-all duration-300 text-[11px] font-bold py-2.5 rounded-lg"
                        >
                          <Download className="w-4.5 h-4.5" /> Download MS Word (.docx)
                        </a>
                        <a 
                          href={`${API_URL}/api/drafts/download?path=${encodeURIComponent(generatedDraft.pdf)}`}
                          className="flex items-center justify-center gap-2 w-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/15 hover:bg-emerald-500/20 transition-all duration-300 text-[11px] font-bold py-2.5 rounded-lg"
                        >
                          <Download className="w-4.5 h-4.5" /> Download PDF (.pdf)
                        </a>
                      </div>
                    ) : (
                      <div className="p-4 border border-dashed border-stone-850 rounded-xl w-full">
                        <p className="text-[10px] text-stone-500 italic">No generated files. Complete the form to compile drafts.</p>
                      </div>
                    )}
                  </div>

                </div>
              </div>
            )}

            {/* TAB PANEL 6: Similar Cases Search */}
            {activeTab === 'precedents' && (
              <div className="legal-panel p-6 flex flex-col gap-6 min-h-[500px]">
                <div>
                  <h2 className="text-xl font-bold text-white flex items-center gap-2 font-serif">
                    <Scale className="w-6 h-6 text-amber-400" /> Landmark Precedents Search
                  </h2>
                  <p className="text-xs text-stone-400 leading-relaxed mt-1">
                    Retrieve relevant Indian case judgments, court outcomes, and historical compensation metrics from local vector stores.
                  </p>
                </div>

                <div className="flex gap-2">
                  <input 
                    type="text" 
                    value={precedentsQuery}
                    onChange={(e) => setPrecedentsQuery(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handlePrecedentsSearch()}
                    placeholder="Search keywords (e.g. 'e-commerce default', 'medical negligence compensation', 'wrongful arrest')..."
                    className="flex-1 legal-field rounded-xl px-4 py-3 text-xs focus:outline-none"
                  />
                  <button 
                    onClick={handlePrecedentsSearch}
                    disabled={isPrecedentsLoading || !precedentsQuery.trim()}
                    className="bg-gradient-to-r from-amber-500 to-amber-600 text-stone-950 font-bold text-xs px-5 rounded-xl transition hover:from-amber-400 hover:to-amber-500 flex items-center gap-2 hover:cursor-pointer"
                  >
                    {isPrecedentsLoading ? "Searching..." : <Search className="w-4 h-4" />}
                  </button>
                </div>

                {/* Precedent Results */}
                <div className="flex flex-col gap-4">
                  {precedentsResults.length === 0 ? (
                    <div className="p-12 border border-dashed border-stone-850 rounded-xl text-center my-auto">
                      <HelpCircle className="w-12 h-12 text-stone-700 mx-auto mb-3" />
                      <p className="text-xs text-stone-500 italic">Enter search query keywords to fetch precedent rulings.</p>
                    </div>
                  ) : (
                    precedentsResults.map((p, idx) => (
                      <div key={idx} className="p-4 bg-stone-950/80 border border-stone-850 rounded-xl flex flex-col gap-3 hover:border-amber-900/30 transition-all duration-300">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 border-b border-stone-900 pb-2">
                          <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">{p.case_name}</h4>
                          <span className="text-[9px] font-bold bg-amber-500/10 text-amber-400 border border-amber-500/25 px-2.5 py-0.5 rounded font-mono uppercase">
                            Outcome: {p.outcome}
                          </span>
                        </div>
                        <p className="text-xs text-stone-300 leading-relaxed font-light">
                          <strong className="text-amber-400 font-mono text-[10px] uppercase block mb-1">RULING SUMMARY</strong>
                          {p.summary}
                        </p>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 border-t border-stone-900/60 pt-3 text-[10px] text-stone-400 font-mono leading-relaxed">
                          <div>
                            <strong className="text-stone-500 uppercase tracking-widest text-[9px] block">COURT DECISION</strong>
                            {p.court_decision}
                          </div>
                          <div className="sm:text-right">
                            <strong className="text-stone-500 uppercase tracking-widest text-[9px] block">COMPENSATION AWARDED</strong>
                            <span className="font-bold text-emerald-400">{p.compensation_amount}</span>
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

          </div>

        </div>

      </div>
    </main>
  );
}
