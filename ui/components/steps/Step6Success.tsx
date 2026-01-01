"use client";

import React from "react";

interface Step6SuccessProps {
    sessionId: string | null;
    synthesis: string | null;
    pdfUrl: string | null;
    setShowPdf: (v: boolean) => void;
    onEditReport: () => void;
}

export default function Step6Success({
    sessionId,
    synthesis,
    pdfUrl,
    setShowPdf,
    onEditReport,
}: Step6SuccessProps) {
    return (
        <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
                <div className="w-20 h-20 bg-emerald-500/20 text-emerald-500 rounded-full flex items-center justify-center mx-auto mb-6">
                    <svg className="w-10 h-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                </div>
                <h2 className="text-3xl font-bold text-white">¡Revisión Completada!</h2>
                <p className="text-slate-400">
                    Los artículos han sido procesados, filtrados e indexados en el Grafo de Conocimiento de Neo4j.
                </p>
            </div>

            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
                <div className="space-y-2">
                    <h3 className="text-lg font-semibold text-white">Siguiente Paso:</h3>
                    <p className="text-slate-400 text-sm">
                        Ahora puedes explorar las relaciones semánticas en el dashboard de Neo4j o continuar agregando más fuentes.
                    </p>
                </div>

                <div className="p-4 bg-blue-500/10 border border-blue-500/30 rounded-xl space-y-4">
                    <p className="text-sm text-blue-400 font-medium">✨ Grafo generado con éxito en Neo4j</p>
                    <p className="text-xs text-slate-500">Session ID: {sessionId}</p>

                    {synthesis && (
                        <div className="mt-4 p-4 bg-black/40 rounded-lg border border-white/10 max-h-96 overflow-y-auto custom-scrollbar">
                            <h4 className="text-blue-300 font-bold mb-3 uppercase text-xs tracking-wider">
                                Reporte Final (Synthesized Review)
                            </h4>
                            <div className="text-slate-300 text-sm whitespace-pre-wrap leading-relaxed">{synthesis}</div>
                        </div>
                    )}
                </div>

                <div className="flex flex-wrap gap-4">
                    <button
                        onClick={() => window.location.reload()}
                        className="flex-1 py-4 min-w-[150px] bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl transition-all"
                    >
                        Nueva Revisión
                    </button>
                    {pdfUrl && (
                        <button
                            onClick={() => setShowPdf(true)}
                            className="flex-1 py-4 min-w-[150px] bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl border border-white/10 transition-all flex items-center justify-center gap-2"
                        >
                            <span>📄 Ver PDF</span>
                        </button>
                    )}
                    <button
                        onClick={onEditReport}
                        className="flex-1 py-4 min-w-[150px] bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl border border-white/10 transition-all flex items-center justify-center gap-2"
                    >
                        <span>✍️ Editar Reporte</span>
                    </button>
                    <button
                        onClick={() => window.location.href = `/explore/${sessionId}`}
                        className="flex-1 py-4 min-w-[150px] bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-medium rounded-xl shadow-lg shadow-blue-500/20 flex items-center justify-center gap-2"
                    >
                        <span>🔍 Explorar Grafo</span>
                    </button>
                </div>
            </div>
        </div>
    );
}
