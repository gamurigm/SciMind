"use client";

import React from "react";

interface Step5ResultsProps {
    papers: any[];
    isGeneratingGraph: boolean;
    handleGenerateGraph: () => void;
    setStep: (s: number) => void;
    sanitizeText: (t: string) => string;
}

export default function Step5Results({
    papers,
    isGeneratingGraph,
    handleGenerateGraph,
    setStep,
    sanitizeText,
}: Step5ResultsProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Artículos Identificados</h2>
                <p className="text-slate-400">
                    Se han encontrado {papers.length} artículos. Listos para screening y graficación.
                </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {papers.map((p, i) => (
                    <div
                        key={i}
                        className="bg-white/5 border border-white/10 p-5 rounded-2xl hover:bg-white/10 transition-all group flex flex-col justify-between"
                    >
                        <div>
                            <div className="flex justify-between items-start mb-2 gap-2">
                                <h3 className="text-white font-semibold text-sm group-hover:text-blue-400 transition-colors line-clamp-2">
                                    {sanitizeText(p.title)}
                                </h3>
                                <span className="text-[10px] px-2 py-1 bg-blue-500/20 text-blue-400 rounded-md border border-blue-500/30 whitespace-nowrap">
                                    {p.source}
                                </span>
                            </div>
                            <p className="text-[10px] text-slate-500 mb-2">
                                {p.authors?.slice(0, 2).join(", ")} {p.authors?.length > 2 && "et al."} ({p.year})
                            </p>
                            <p className="text-xs text-slate-400 line-clamp-3 leading-relaxed">{p.abstract}</p>
                        </div>
                        {p.relevance_score > 0 && (
                            <div className="mt-4 flex items-center justify-between border-t border-white/5 pt-3">
                                <div className="flex items-center gap-2">
                                    <div className="w-full h-1 w-20 bg-white/10 rounded-full overflow-hidden">
                                        <div className="h-full bg-blue-500" style={{ width: `${p.relevance_score * 100}%` }} />
                                    </div>
                                    <span className="text-[10px] text-slate-500">{Math.round(p.relevance_score * 100)}% relevancia</span>
                                </div>
                                <span
                                    className={`text-[10px] px-2 py-0.5 rounded-full ${p.status === "approved" ? "bg-emerald-500/20 text-emerald-400" : "bg-red-500/20 text-red-400"
                                        }`}
                                >
                                    {p.status === "approved" ? "Relevante" : "Descartado"}
                                </span>
                            </div>
                        )}
                    </div>
                ))}
            </div>

            <div className="flex gap-4">
                <button onClick={() => setStep(4)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">
                    ← Volver
                </button>
                <button
                    onClick={handleGenerateGraph}
                    disabled={isGeneratingGraph || papers.length === 0}
                    className="flex-1 py-4 bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-medium rounded-xl disabled:opacity-50"
                >
                    {isGeneratingGraph ? (
                        <div className="flex items-center justify-center gap-2">
                            <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            Procesando con Graphiti...
                        </div>
                    ) : (
                        "📊 Generar Grafo de Conocimiento"
                    )}
                </button>
            </div>
        </div>
    );
}
