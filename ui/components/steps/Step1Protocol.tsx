"use client";

import React from "react";

interface Step1ProtocolProps {
    topic: string;
    setTopic: (v: string) => void;
    title: string;
    setTitle: (v: string) => void;
    questions: string[];
    addQuestion: () => void;
    removeQuestion: (i: number) => void;
    updateQuestion: (i: number, v: string) => void;
    handleCreateProtocol: () => void;
    loading: boolean;
    error: string | null;
}

export default function Step1Protocol({
    topic,
    setTopic,
    title,
    setTitle,
    questions,
    addQuestion,
    removeQuestion,
    updateQuestion,
    handleCreateProtocol,
    loading,
    error,
}: Step1ProtocolProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Define tu Protocolo SLR</h2>
                <p className="text-slate-400 max-w-2xl mx-auto">
                    Ingresa el tema de investigación y las preguntas iniciales. El sistema te ayudará a refinar y estructurar tu revisión sistemática.
                </p>
            </div>

            <div className="glass rounded-2xl p-8 space-y-6">
                {/* Research Topic */}
                <div className="space-y-2">
                    <label className="block text-sm font-medium text-slate-300">Tema de Investigación *</label>
                    <input
                        type="text"
                        value={topic}
                        onChange={(e) => setTopic(e.target.value)}
                        placeholder="Ej: Aplicación de Machine Learning en Ciberseguridad"
                        className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder:text-white/70 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-blue-500/50 transition-all font-medium"
                    />
                </div>

                {/* Title (optional) */}
                <div className="space-y-2">
                    <label className="block text-sm font-medium text-slate-300">Título de la SLR (opcional)</label>
                    <input
                        type="text"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                        placeholder="Se generará automáticamente si se deja vacío"
                        className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder:text-white/70 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-blue-500/50 transition-all font-medium"
                    />
                </div>

                {/* Research Questions */}
                <div className="space-y-4">
                    <div className="flex items-center justify-between">
                        <label className="block text-sm font-medium text-slate-300">Preguntas de Investigación</label>
                        <button onClick={addQuestion} className="text-sm text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400 hover:opacity-80 transition-opacity font-medium">
                            + Agregar pregunta
                        </button>
                    </div>

                    {questions.map((q, i) => (
                        <div key={i} className="flex gap-2">
                            <div className="flex-1 relative">
                                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">RQ{i + 1}:</span>
                                <input
                                    type="text"
                                    value={q}
                                    onChange={(e) => updateQuestion(i, e.target.value)}
                                    placeholder="Escribe tu pregunta de investigación..."
                                    className="w-full pl-14 pr-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder:text-white/70 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-blue-500/50 transition-all font-medium"
                                />
                            </div>
                            {questions.length > 1 && (
                                <button
                                    onClick={() => removeQuestion(i)}
                                    className="px-3 py-3 text-red-400 hover:bg-red-500/10 rounded-xl transition-colors"
                                >
                                    ×
                                </button>
                            )}
                        </div>
                    ))}

                    <p className="text-xs text-cyan-200/90 font-medium tracking-wide">💡 Tip: Puedes mejorar tus preguntas con IA en el siguiente paso</p>
                </div>

                {/* Error */}
                {error && <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">{error}</div>}

                {/* Submit */}
                <button
                    onClick={handleCreateProtocol}
                    disabled={loading || !topic.trim()}
                    className="w-full py-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-medium rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-lg shadow-cyan-500/20"
                >
                    {loading ? (
                        <>
                            <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            Creando protocolo...
                        </>
                    ) : (
                        "Crear Protocolo →"
                    )}
                </button>
            </div>
        </div>
    );
}
