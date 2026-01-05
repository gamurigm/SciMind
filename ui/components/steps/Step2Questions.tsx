"use client";

import React from "react";

interface Step2QuestionsProps {
    sessionId: string | null;
    questions: string[];
    setStep: (s: number) => void;
    addQuestion: () => void;
    updateQuestion: (i: number, v: string) => void;
    handleImproveQuestions: () => void;
    loading: boolean;
    error: string | null;
    removeQuestion: (i: number) => void;
}

export default function Step2Questions({
    sessionId,
    questions,
    setStep,
    addQuestion,
    updateQuestion,
    removeQuestion,
    handleImproveQuestions,
    loading,
    error,
}: Step2QuestionsProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Mejora tus Preguntas</h2>
                <p className="text-slate-400 max-w-2xl mx-auto">
                    Session: <code className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400">{sessionId}</code>
                </p>
            </div>

            <div className="glass rounded-2xl p-8 space-y-6">
                <div className="space-y-4">
                    <div className="flex items-center justify-between">
                        <label className="block text-sm font-medium text-slate-300">Tus Preguntas de Investigación</label>
                        <button
                            onClick={handleImproveQuestions}
                            disabled={loading}
                            className="px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white text-sm rounded-lg hover:from-purple-600 hover:to-pink-600 transition-all disabled:opacity-50 flex items-center gap-2"
                        >
                            {loading ? (
                                <>
                                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                    Mejorando...
                                </>
                            ) : (
                                "✨ Mejorar con IA"
                            )}
                        </button>
                    </div>

                    <div className="space-y-3">
                        {questions.map((q, i) => (
                            <div key={i} className="flex gap-2 group">
                                <div className="flex-1 relative">
                                    <span className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">RQ{i + 1}:</span>
                                    <input
                                        type="text"
                                        value={q}
                                        onChange={(e) => updateQuestion(i, e.target.value)}
                                        className="w-full pl-14 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-blue-500/50 transition-all"
                                    />
                                </div>
                                <button
                                    onClick={() => removeQuestion(i)}
                                    disabled={questions.length <= 1}
                                    className="px-4 text-slate-400 hover:text-red-400 hover:bg-red-500/10 rounded-xl transition-all disabled:opacity-30 disabled:hover:bg-transparent disabled:hover:text-slate-400"
                                    title="Eliminar pregunta"
                                >
                                    ✕
                                </button>
                            </div>
                        ))}
                    </div>

                    <button
                        onClick={addQuestion}
                        className="w-full py-3 border-2 border-dashed border-white/10 rounded-xl text-slate-400 hover:border-cyan-500/50 hover:text-cyan-400 hover:bg-cyan-500/5 transition-all text-sm font-medium flex items-center justify-center gap-2"
                    >
                        <span>+</span> Añadir otra pregunta
                    </button>
                </div>

                {error && <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">{error}</div>}

                <div className="flex gap-4">
                    <button
                        onClick={() => setStep(1)}
                        className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl transition-all"
                    >
                        ← Volver
                    </button>
                    <button
                        onClick={() => setStep(3)}
                        className="flex-1 py-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-medium rounded-xl transition-all shadow-lg shadow-cyan-500/20"
                    >
                        Continuar a Criterios →
                    </button>
                </div>
            </div>
        </div>
    );
}
