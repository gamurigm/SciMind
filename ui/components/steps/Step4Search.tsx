"use client";

import React from "react";

interface Step4SearchProps {
    sourceQueries: any[];
    comparison: any | null;
    loading: boolean;
    isSearching: boolean;
    isComparing: boolean;
    handleGenerateQueries: () => void;
    handleExecuteSearch: () => void;
    handleCompareSearch: () => void;
    setStep: (s: number) => void;
    error: string | null;
}

export default function Step4Search({
    sourceQueries,
    comparison,
    loading,
    isSearching,
    isComparing,
    handleGenerateQueries,
    handleExecuteSearch,
    handleCompareSearch,
    setStep,
    error,
}: Step4SearchProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Estrategia de Búsqueda</h2>
                <p className="text-slate-400">Genera consultas optimizadas y busca en bases de datos académicas.</p>
            </div>

            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
                <div className="flex justify-between items-center bg-blue-500/10 p-4 rounded-xl border border-blue-500/30">
                    <div>
                        <h3 className="text-blue-400 font-semibold">Cadenas de Búsqueda (AI)</h3>
                        <p className="text-xs text-slate-400">Genera sintaxis específica para Scopus, Google Scholar y ArXiv.</p>
                    </div>
                    <button
                        onClick={handleGenerateQueries}
                        disabled={loading}
                        className="px-4 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 transition-all flex items-center gap-2"
                    >
                        {loading ? "Generando..." : "✨ Generar Consultas"}
                    </button>
                </div>

                {error && <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">{error}</div>}

                {sourceQueries.length > 0 && (
                    <div className="space-y-6">
                        {/* Benchmarking Section */}
                        <div className="bg-white/5 border border-white/10 rounded-xl p-6">
                            <div className="flex justify-between items-center mb-6">
                                <h4 className="text-white font-medium flex items-center gap-2">
                                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                                    Validación de Estrategia
                                </h4>
                                <button
                                    onClick={handleCompareSearch}
                                    disabled={isComparing}
                                    className="text-xs px-3 py-1.5 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-all flex items-center gap-2"
                                >
                                    {isComparing ? "Evaluando..." : "📊 Comparar Simple vs Optimizado"}
                                </button>
                            </div>

                            {comparison && (
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                                    <div className="p-4 bg-slate-800/50 rounded-lg border border-white/5">
                                        <p className="text-xs text-slate-400 mb-1">Búsqueda Simple</p>
                                        <p className="text-xl font-bold text-white">{comparison.simple.avg_relevance}</p>
                                        <p className="text-[10px] text-slate-500">Relevancia Media</p>
                                    </div>
                                    <div className="p-4 bg-blue-900/30 rounded-lg border border-blue-500/20">
                                        <p className="text-xs text-blue-300 mb-1">Búsqueda Optimizada</p>
                                        <p className="text-xl font-bold text-white">{comparison.optimized.avg_relevance}</p>
                                        <p className="text-[10px] text-blue-400">Relevancia Media (IA)</p>
                                    </div>
                                    <div className="p-4 bg-emerald-900/30 rounded-lg border border-emerald-500/20">
                                        <p className="text-xs text-emerald-300 mb-1">Incremento Calidad</p>
                                        <p className="text-xl font-bold text-emerald-400">+{comparison.improvement_pct}%</p>
                                        <p className="text-[10px] text-emerald-500">Mejora en precisión</p>
                                    </div>
                                </div>
                            )}

                            <div className="grid grid-cols-1 gap-4">
                                {sourceQueries.map((sq, i) => (
                                    <div key={i} className="bg-white/5 p-4 rounded-xl border border-white/10">
                                        <div className="flex justify-between mb-2">
                                            <span className="text-xs font-bold uppercase text-blue-400">{sq.source}</span>
                                        </div>
                                        <code className="block p-3 bg-black/30 rounded-lg text-xs text-blue-200 break-all">{sq.query_string}</code>
                                        <p className="mt-2 text-xs text-slate-500 italic">{sq.explanation}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                <div className="flex gap-4 mt-8">
                    <button onClick={() => setStep(3)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">
                        ← Volver
                    </button>
                    <button
                        onClick={handleExecuteSearch}
                        disabled={isSearching || sourceQueries.length === 0}
                        className="flex-1 py-4 bg-gradient-to-r from-purple-500 to-pink-500 text-white font-medium rounded-xl disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {isSearching ? (
                            <>
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                Buscando en bases de datos...
                            </>
                        ) : (
                            "🚀 Ejecutar Búsqueda Masiva (Optimizado)"
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
