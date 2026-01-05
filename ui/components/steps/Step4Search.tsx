"use client";

import React, { useState } from "react";

interface Step4SearchProps {
    sourceQueries: any[];
    comparison: any | null;
    loading: boolean;
    isSearching: boolean;
    isComparing: boolean;
    isScraping: boolean;
    handleGenerateQueries: (sources?: string[]) => void;
    handleExecuteSearch: () => void;
    handleCompareSearch: () => void;
    handleScrapeCustomUrl: (url: string) => void;
    setStep: (s: number) => void;
    error: string | null;
    selectedSources: {
        semanticscholar: boolean;
        googlescholar: boolean;
        scopus: boolean;
    };
    toggleSource: (source: string) => void;
}

export default function Step4Search({
    sourceQueries,
    comparison,
    loading,
    isSearching,
    isComparing,
    isScraping,
    handleGenerateQueries,
    handleExecuteSearch,
    handleCompareSearch,
    handleScrapeCustomUrl,
    setStep,
    error,
    selectedSources, // New Prop
    toggleSource     // New Prop
}: Step4SearchProps) {
    const [customUrl, setCustomUrl] = useState("");

    // Removed local state selectedSources and toggleSource function
    // as they are now passed from props

    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Estrategia de Búsqueda</h2>
                <p className="text-slate-400">Genera consultas optimizadas o agrega recursos específicos manualmente.</p>
            </div>

            <div className="glass rounded-2xl p-8 space-y-8">
                {/* 1. Automated Queries Section */}
                <div className="space-y-4">
                    {/* Source Selection Toggles */}
                    <div className="flex flex-wrap gap-4 mb-4 justify-center">
                        <label className={`flex items-center gap-2 p-3 rounded-xl border cursor-pointer transition-all ${selectedSources["semanticscholar"] ? 'bg-cyan-500/20 border-cyan-500/50 text-white' : 'bg-white/5 border-white/10 text-slate-400'}`}>
                            <input type="checkbox" checked={selectedSources["semanticscholar"]} onChange={() => toggleSource("semanticscholar")} className="hidden" />
                            <span className="w-2 h-2 rounded-full bg-cyan-400" />
                            <span className="text-xs font-bold uppercase">Semantic Scholar</span>
                        </label>
                        <label className={`flex items-center gap-2 p-3 rounded-xl border cursor-pointer transition-all ${selectedSources["googlescholar"] ? 'bg-blue-500/20 border-blue-500/50 text-white' : 'bg-white/5 border-white/10 text-slate-400'}`}>
                            <input type="checkbox" checked={selectedSources["googlescholar"]} onChange={() => toggleSource("googlescholar")} className="hidden" />
                            <span className="w-2 h-2 rounded-full bg-blue-400" />
                            <span className="text-xs font-bold uppercase">Google Scholar</span>
                        </label>
                        <label className={`flex items-center gap-2 p-3 rounded-xl border cursor-pointer transition-all ${selectedSources["scopus"] ? 'bg-orange-500/20 border-orange-500/50 text-white' : 'bg-white/5 border-white/10 text-slate-400'}`}>
                            <input type="checkbox" checked={selectedSources["scopus"]} onChange={() => toggleSource("scopus")} className="hidden" />
                            <span className="w-2 h-2 rounded-full bg-orange-400" />
                            <span className="text-xs font-bold uppercase">Scopus</span>
                        </label>
                    </div>

                    <div className="flex justify-between items-center bg-cyan-500/10 p-4 rounded-xl border border-cyan-500/30">
                        <div>
                            <h3 className="text-cyan-400 font-semibold">Cadenas de Búsqueda (IA)</h3>
                            <p className="text-xs text-slate-400">Genera cadenas lógicas optimizadas para las fuentes seleccionadas.</p>
                        </div>
                        <button
                            onClick={() => {
                                const active = Object.keys(selectedSources).filter(k => selectedSources[k as keyof typeof selectedSources]);
                                handleGenerateQueries(active);
                            }}
                            disabled={loading || !Object.values(selectedSources).some(v => v)}
                            className="px-4 py-2 bg-cyan-500 hover:bg-cyan-600 text-white rounded-lg text-sm font-medium transition-all flex items-center gap-2 active:scale-95 disabled:opacity-50"
                        >
                            {loading ? "Generando..." : "✨ Generar Consultas"}
                        </button>
                    </div>

                    {sourceQueries.length > 0 && (
                        <div className="bg-white/5 border border-white/10 rounded-xl p-6 space-y-6">
                            <div className="flex justify-between items-center">
                                <h4 className="text-white font-medium flex items-center gap-2">
                                    <span className="w-2 h-2 bg-cyan-500 rounded-full animate-pulse" />
                                    Consultas Generadas
                                </h4>
                                <button
                                    onClick={handleCompareSearch}
                                    disabled={isComparing}
                                    className="text-xs px-3 py-1.5 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-all flex items-center gap-2"
                                >
                                    {isComparing ? "Evaluando..." : "📊 Evaluar Estrategia"}
                                </button>
                            </div>

                            {comparison && (
                                <div className="grid grid-cols-3 gap-4">
                                    <div className="p-3 bg-slate-800/50 rounded-lg border border-white/5">
                                        <p className="text-[10px] text-slate-500 uppercase font-bold mb-1">Simple</p>
                                        <p className="text-lg font-bold text-white">{comparison.simple.avg_relevance}</p>
                                    </div>
                                    <div className="p-3 bg-cyan-900/30 rounded-lg border border-cyan-500/20">
                                        <p className="text-[10px] text-cyan-400 uppercase font-bold mb-1">Optimizado</p>
                                        <p className="text-lg font-bold text-white">{comparison.optimized.avg_relevance}</p>
                                    </div>
                                    <div className="p-3 bg-emerald-900/30 rounded-lg border border-emerald-500/20 text-center">
                                        <p className="text-[10px] text-emerald-400 uppercase font-bold mb-1">Mejora</p>
                                        <p className="text-lg font-bold text-emerald-400">+{comparison.improvement_pct}%</p>
                                    </div>
                                </div>
                            )}

                            <div className="grid grid-cols-1 gap-4 max-h-60 overflow-y-auto custom-scrollbar pr-2">
                                {sourceQueries.map((sq, i) => (
                                    <div key={i} className="bg-black/30 p-4 rounded-xl border border-white/5">
                                        <span className="text-[9px] font-black uppercase text-cyan-500/70 tracking-widest">{sq.source}</span>
                                        <code className="block mt-1 text-xs text-cyan-100/90 break-all leading-relaxed">{sq.query_string}</code>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* 2. Custom URL Scraper Section (Scrapper Supremo) */}
                <div className="space-y-4">
                    <div className="flex items-center gap-2 mb-2">
                        <div className="p-2 bg-purple-500/20 rounded-lg">
                            <svg className="w-4 h-4 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.826a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" /></svg>
                        </div>
                        <h3 className="text-white font-semibold">Agregar Recurso Específico</h3>
                        <span className="text-[9px] bg-purple-500/20 text-purple-400 px-2 py-0.5 rounded-full font-bold uppercase tracking-tighter">Tools/Scrapper_Supremo</span>
                    </div>

                    <div className="flex gap-2">
                        <input
                            type="url"
                            value={customUrl}
                            onChange={(e) => setCustomUrl(e.target.value)}
                            placeholder="Pega la URL del paper o recurso (PDF, HTML, DOI...)"
                            className="flex-1 px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-white/30 focus:outline-none focus:ring-2 focus:ring-purple-500/50 transition-all text-sm"
                        />
                        <button
                            onClick={() => {
                                handleScrapeCustomUrl(customUrl);
                                setCustomUrl("");
                            }}
                            disabled={isScraping || !customUrl.trim()}
                            className="px-6 py-3 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-sm font-bold transition-all disabled:opacity-50 disabled:grayscale active:scale-95 shadow-lg shadow-purple-500/20"
                        >
                            {isScraping ? "Scrapeando..." : "Add URL"}
                        </button>
                    </div>
                </div>

                {/* Error Display */}
                {error && <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">{error}</div>}

                {/* Execution Buttons */}
                <div className="flex gap-4 pt-4">
                    <button onClick={() => setStep(3)} className="flex-1 py-4 bg-white/5 hover:bg-white/10 text-slate-400 hover:text-white font-medium rounded-xl transition-all">
                        ← Volver
                    </button>
                    <button
                        onClick={handleExecuteSearch}
                        disabled={isSearching || (sourceQueries.length === 0 && !isScraping)}
                        className="flex-1 py-4 bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 text-white font-bold rounded-xl disabled:opacity-50 flex items-center justify-center gap-2 shadow-2xl shadow-indigo-500/30 transition-all hover:brightness-110 active:scale-[0.98]"
                    >
                        {isSearching ? (
                            <>
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                Ejecutando búsqueda masiva...
                            </>
                        ) : (
                            "🚀 Iniciar Búsqueda Masiva"
                        )}
                    </button>
                </div>
            </div>

            <p className="text-center text-[10px] text-slate-600 uppercase tracking-[0.2em] font-medium">
                Tip: Las URLs personalizadas se agregan instantáneamente al pool de papers de la sesión.
            </p>
        </div>
    );
}
