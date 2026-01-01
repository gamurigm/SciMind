"use client";

import React from "react";

interface Step3CriteriaProps {
    inclusion: string[];
    exclusion: string[];
    updateCriterion: (type: "in" | "ex", index: number, value: string) => void;
    addInclusion: () => void;
    addExclusion: () => void;
    handleSaveCriteria: () => void;
    setStep: (s: number) => void;
    loading: boolean;
    error: string | null;
}

export default function Step3Criteria({
    inclusion,
    exclusion,
    updateCriterion,
    addInclusion,
    addExclusion,
    handleSaveCriteria,
    setStep,
    loading,
    error,
}: Step3CriteriaProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Criterios de Elegibilidad</h2>
                <p className="text-slate-400">Define qué artículos serán incluidos o excluidos de tu revisión.</p>
            </div>

            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-8">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {/* Inclusion */}
                    <div className="space-y-4">
                        <div className="flex items-center justify-between">
                            <h3 className="text-emerald-400 font-semibold border-l-4 border-emerald-400 pl-3">Inclusión</h3>
                            <button onClick={addInclusion} className="text-xs text-emerald-400 hover:underline">
                                + Agregar
                            </button>
                        </div>
                        {inclusion.map((c, i) => (
                            <input
                                key={i}
                                value={c}
                                onChange={(e) => updateCriterion("in", i, e.target.value)}
                                placeholder={`Criterio de inclusión ${i + 1}`}
                                className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white text-sm focus:ring-1 focus:ring-emerald-500/50 outline-none"
                            />
                        ))}
                    </div>

                    {/* Exclusion */}
                    <div className="space-y-4">
                        <div className="flex items-center justify-between">
                            <h3 className="text-red-400 font-semibold border-l-4 border-red-400 pl-3">Exclusión</h3>
                            <button onClick={addExclusion} className="text-xs text-red-400 hover:underline">
                                + Agregar
                            </button>
                        </div>
                        {exclusion.map((c, i) => (
                            <input
                                key={i}
                                value={c}
                                onChange={(e) => updateCriterion("ex", i, e.target.value)}
                                placeholder={`Criterio de exclusión ${i + 1}`}
                                className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white text-sm focus:ring-1 focus:ring-red-500/50 outline-none"
                            />
                        ))}
                    </div>
                </div>

                {error && <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">{error}</div>}

                <div className="flex gap-4">
                    <button onClick={() => setStep(2)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">
                        ← Volver
                    </button>
                    <button
                        onClick={handleSaveCriteria}
                        disabled={loading}
                        className="flex-1 py-4 bg-gradient-to-r from-blue-500 to-cyan-500 text-white font-medium rounded-xl disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {loading ? (
                            <>
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                Guardando...
                            </>
                        ) : (
                            "Guardar y Continuar →"
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
