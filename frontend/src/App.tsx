import React, { useState, useEffect, useRef } from 'react';
import { Send, FileText, UploadCloud, Database, Loader2, Info } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

type DocumentType = {
  id: number;
  filename: string;
  status: string;
};

type Message = {
  role: 'user' | 'assistant';
  content: string;
  sources?: any[];
};

export default function App() {
  const [documents, setDocuments] = useState<DocumentType[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [indexing, setIndexing] = useState(false);
  
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [asking, setAsking] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const fetchDocuments = async () => {
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/documents", { cache: "no-store" });
      const data = await res.json();
      setDocuments(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error("Failed to fetch documents", e);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    
    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      await fetch("http://127.0.0.1:8000/api/v1/upload", { method: "POST", body: formData });
      setFile(null);
      await fetchDocuments();
    } catch (e) {
      console.error(e);
    } finally {
      setUploading(false);
    }
  };

  const handleIndex = async () => {
    const pendingIds = documents.filter(d => d.status === 'pending').map(d => d.id);
    if (pendingIds.length === 0) return;

    setIndexing(true);
    try {
      await fetch("http://127.0.0.1:8000/api/v1/index", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(pendingIds),
      });
      await fetchDocuments();
    } catch (e) {
      console.error(e);
    } finally {
      setIndexing(false);
    }
  };

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || asking) return;

    const userQuery = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userQuery }]);
    setAsking(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: userQuery, top_k: 5 }),
      });
      const data = await res.json();
      
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: data.answer,
        sources: data.sources 
      }]);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Error connecting to the RAG backend.' }]);
    } finally {
      setAsking(false);
    }
  };

  const pendingCount = documents.filter(d => d.status === 'pending').length;

  return (
    <div className="flex h-screen bg-background overflow-hidden selection:bg-primary/30">
      
      {/* Decorative Background Elements */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary/10 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-5%] w-[30%] h-[40%] rounded-full bg-secondary/10 blur-[100px] pointer-events-none" />

      {/* Sidebar */}
      <aside className="w-80 h-full p-6 flex flex-col z-10 border-r border-surfaceLight/30 bg-surface/40 backdrop-blur-md">
        <div className="flex items-center gap-3 mb-10">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-lg shadow-primary/20">
            <Database className="text-background w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white tracking-wide">MaraRAG</h1>
            <p className="text-xs text-primary/80 font-medium">Research Engine</p>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto pr-2 space-y-6">
          <div className="glass-panel p-4">
            <h2 className="text-sm font-semibold text-gray-300 mb-4 flex items-center gap-2">
              <UploadCloud className="w-4 h-4 text-primary" /> Upload Document
            </h2>
            <form onSubmit={handleUpload} className="flex flex-col gap-3">
              <label className="border-2 border-dashed border-surfaceLight hover:border-primary/50 transition-colors rounded-xl p-4 flex flex-col items-center justify-center cursor-pointer bg-dark/30">
                <FileText className="w-6 h-6 text-gray-400 mb-2" />
                <span className="text-xs text-gray-400 text-center">
                  {file ? file.name : "Click to select Marathi PDF/TXT"}
                </span>
                <input 
                  type="file" 
                  className="hidden" 
                  accept=".pdf,.txt"
                  onChange={e => setFile(e.target.files?.[0] || null)}
                />
              </label>
              <button 
                type="submit" 
                disabled={!file || uploading}
                className="glass-button-solid py-2 text-sm disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {uploading && <Loader2 className="w-4 h-4 animate-spin" />}
                {uploading ? 'Uploading...' : 'Upload'}
              </button>
            </form>
          </div>

          <div className="glass-panel p-4 flex flex-col h-[40vh]">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-sm font-semibold text-gray-300">Document Corpus</h2>
              <span className="text-xs bg-surfaceLight text-primary px-2 py-0.5 rounded-full font-medium">
                {documents.length} Files
              </span>
            </div>
            
            <div className="flex-1 overflow-y-auto space-y-2 pr-1">
              {documents.length === 0 ? (
                <div className="h-full flex items-center justify-center text-xs text-gray-500 text-center">
                  No documents found.
                </div>
              ) : (
                documents.map(doc => (
                  <div key={doc.id} className="flex items-center justify-between p-2 rounded-lg bg-dark/40 border border-surfaceLight/20">
                    <span className="text-xs text-gray-300 truncate w-3/4" title={doc.filename}>{doc.filename}</span>
                    <span className={`w-2 h-2 rounded-full ${
                      doc.status === 'processed' ? 'bg-green-500' :
                      doc.status === 'error' ? 'bg-red-500' :
                      doc.status === 'processing' ? 'bg-yellow-500 animate-pulse' : 'bg-gray-400'
                    }`} title={doc.status} />
                  </div>
                ))
              )}
            </div>

            {pendingCount > 0 && (
              <button 
                onClick={handleIndex}
                disabled={indexing}
                className="mt-4 glass-button-solid py-2 text-sm disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {indexing && <Loader2 className="w-4 h-4 animate-spin" />}
                {indexing ? 'Indexing...' : `Index ${pendingCount} Pending`}
              </button>
            )}
          </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col h-full relative z-10">
        <header className="h-16 flex items-center px-8 border-b border-surfaceLight/30 bg-surface/20 backdrop-blur-sm">
          <h2 className="text-sm font-semibold text-gray-300">Marathi QA Engine</h2>
        </header>

        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-gray-500">
              <Database className="w-16 h-16 text-surfaceLight mb-4 opacity-50" />
              <p className="text-lg font-medium text-gray-400">Ask a question in Marathi to begin.</p>
              <p className="text-sm mt-2">The model will search the Document Corpus to formulate an answer.</p>
            </div>
          )}

          <AnimatePresence>
            {messages.map((msg, i) => (
              <motion.div 
                key={i} 
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`max-w-[70%] p-5 rounded-2xl ${
                  msg.role === 'user' 
                    ? 'bg-primary/20 text-white border border-primary/30 rounded-tr-none' 
                    : 'glass-panel text-gray-200 rounded-tl-none'
                }`}>
                  <p className="whitespace-pre-wrap leading-relaxed text-sm">{msg.content}</p>
                  
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-surfaceLight/30 space-y-3">
                      <p className="text-xs font-semibold text-primary flex items-center gap-1">
                        <Info className="w-3 h-3" /> Sources
                      </p>
                      {msg.sources.map((src, idx) => (
                        <div key={idx} className="bg-dark/40 rounded-lg p-3 border border-surfaceLight/20">
                          <p className="text-[10px] text-gray-400 mb-1 flex justify-between">
                            <span>{src.metadata?.source || 'Unknown'}</span>
                            <span className="text-primary/70">Score: {src.score.toFixed(3)}</span>
                          </p>
                          <p className="text-xs text-gray-500 italic line-clamp-3 hover:line-clamp-none transition-all">{src.content}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          {asking && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex justify-start">
              <div className="glass-panel p-5 rounded-2xl rounded-tl-none flex gap-2 items-center">
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '0ms' }} />
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '150ms' }} />
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </motion.div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-6 bg-surface/20 backdrop-blur-md border-t border-surfaceLight/30">
          <form onSubmit={handleAsk} className="max-w-4xl mx-auto relative flex items-center">
            <input 
              type="text" 
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="तुम्हाला काय जाणून घ्यायचे आहे? (What do you want to know?)"
              disabled={asking}
              className="w-full glass-input py-4 pl-6 pr-16 text-sm"
            />
            <button 
              type="submit" 
              disabled={!input.trim() || asking}
              className="absolute right-3 p-2 bg-primary hover:bg-primary/90 text-background rounded-lg disabled:opacity-50 transition-all active:scale-95"
            >
              <Send className="w-5 h-5" />
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}
