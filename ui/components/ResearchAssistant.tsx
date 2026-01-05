"use client";

import React, { useState } from "react";

interface SearchResult {
    title: string;
    content: string;
    metadata: any;
    distance?: number;
    similarity?: number;
}

interface ResearchAssistantProps {
    sessionId: string;
    onInsert: (text: string) => void;
}

export default function ResearchAssistant({ sessionId, onInsert }: ResearchAssistantProps) {
    const [query, setQuery] = useState("");
    const [results, setResults] = useState<SearchResult[]>([]);
    const [loading, setLoading] = useState(false);
    const [isOpen, setIsOpen] = useState(false);

    const handleSearch = async (e?: React.FormEvent) => {
        if (e) e.preventDefault();
        if (!query.trim()) return;

        setLoading(true);
        try {
            const res = await fetch("http://localhost:8000/v1/retrieve", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: query,
                    session_id: sessionId,
                    limit: 5
                })
            });

            if (!res.ok) throw new Error("Search failed");

            const data = await res.json();
            setResults(data.results || []);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            {/* Toggle Button */}
            {!isOpen && (
                <button
                    onClick={() => setIsOpen(true)}
                    className="fixed bottom-8 right-8 z-50 w-14 h-14 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-full shadow-[0_0_30px_rgba(59,130,246,0.3)] flex items-center justify-center text-white hover:scale-110 transition-transform"
                    title="Abrir Asistente de Investigación"
                >
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                </button>
            )}

            {/* Sidebar */}
            <div className={`fixed inset-y-0 right-0 w-96 bg-slate-900/90 backdrop-blur-xl border-l border-white/10 z-50 transform transition-transform duration-300 ease-in-out flex flex-col shadow-2xl ${isOpen ? 'translate-x-0' : 'translate-x-full'}`}>
                {/* Header */}
                <div className="p-4 border-b border-white/10 flex items-center justify-between bg-slate-950/50">
                    <h3 className="font-bold text-white flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
                        Research Assistant
                    </h3>
                    <button
                        onClick={() => setIsOpen(false)}
                        className="p-2 hover:bg-white/10 rounded-lg text-slate-400 hover:text-white transition-colors"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>

                {/* Search Bar */}
                <div className="p-4 border-b border-white/5 bg-slate-900/50">
                    <form onSubmit={handleSearch} className="relative">
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            placeholder="Buscar en tus documentos..."
                            className="w-full bg-black/20 border border-white/10 rounded-xl py-3 pl-10 pr-4 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-blue-500/50 focus:bg-black/40 transition-all"
                        />
                        <svg className="w-4 h-4 text-slate-500 absolute left-3.5 top-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                        </svg>
                        {loading && (
                            <div className="absolute right-3.5 top-3.5 w-4 h-4 border-2 border-blue-500/30 border-t-blue-500 rounded-full animate-spin" />
                        )}
                    </form>
                </div>

                {/* Results Area */}
                <div className="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-4">
                    {results.length === 0 && !loading && (
                        <div className="text-center py-10 opacity-50">
                            <p className="text-xs text-slate-500">Realiza una búsqueda semántica para encontrar contenido relevante en tus documents.</p>
                        </div>
                    )}

                    {results.map((res, i) => {
                        const score = res.distance !== undefined ? (1 - res.distance) : 0;
                        return (
                            <div key={i} className="group p-4 bg-white/5 hover:bg-white/10 border border-white/5 hover:border-blue-500/30 rounded-xl transition-all">
                                <div className="flex justify-between items-start mb-2 gap-2">
                                    <h4 className="text-sm font-semibold text-blue-300 line-clamp-1" title={res.title}>
                                        {res.title}
                                    </h4>
                                    <span className="text-[9px] font-mono px-1.5 py-0.5 bg-black/40 rounded text-slate-400">
                                        {(score * 100).toFixed(0)}%
                                    </span>
                                </div>
                                <p className="text-xs text-slate-400 leading-relaxed line-clamp-4 mb-3">
                                    {res.content}
                                </p>
                                <button
                                    onClick={() => onInsert(res.content)}
                                    className="w-full py-1.5 bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 text-[10px] font-medium rounded-lg border border-blue-500/20 transition-colors flex items-center justify-center gap-2 opacity-0 group-hover:opacity-100"
                                >
                                    <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>
                                    Insertar en Editor
                                </button>
                            </div>
                        );
                    })}
                </div>
            </div>
        </>
    );
}
