"use client";

import React from "react";

interface LoadingOverlayProps {
    isVisible: boolean;
    type: "searching" | "graphing" | "generic";
    executionTime: number;
    statusMessage: string | null;
    statusLogs: string[];
    loadingPhrase: string;
}

export default function LoadingOverlay({
    isVisible,
    type,
    executionTime,
    statusMessage,
    statusLogs,
    loadingPhrase,
}: LoadingOverlayProps) {
    if (!isVisible) return null;

    const title =
        type === "searching"
            ? "Explorando Universos Académicos"
            : type === "graphing"
                ? "Tejiendo el Grafo de Conocimiento"
                : "Procesando Inteligencia...";

    return (
        <div className="fixed inset-0 z-[9999] flex items-center justify-center backdrop-blur-md bg-slate-950/80 transition-all duration-500">
            <div className="max-w-md w-full mx-4 space-y-8 text-center animate-slideUp">
                {/* Visual Element: Pulsing Orb */}
                <div className="relative mx-auto w-32 h-32 flex items-center justify-center">
                    <div className="absolute inset-0 bg-blue-500/20 rounded-full animate-ping" />
                    <div className="absolute inset-2 bg-gradient-to-br from-blue-500 to-cyan-400 rounded-full animate-pulseGlow shadow-[0_0_50px_rgba(59,130,246,0.6)]" />
                    <div className="relative w-16 h-16 glass rounded-2xl flex items-center justify-center animate-float">
                        <div className="w-3 h-3 bg-white rounded-full animate-pulse shadow-[0_0_15px_rgba(255,255,255,0.8)]" />
                    </div>
                </div>

                <div className="space-y-4">
                    <h3 className="text-3xl font-bold text-white tracking-tight drop-shadow-lg">
                        {title}
                    </h3>

                    <div className="flex items-center justify-center gap-2 text-blue-400 font-mono text-lg">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        <span>
                            {Math.floor(executionTime / 60)}:
                            {(executionTime % 60).toString().padStart(2, "0")}
                        </span>
                    </div>

                    <div className="p-4 bg-black/40 border border-white/10 rounded-2xl overflow-hidden max-w-sm mx-auto shadow-inner text-left">
                        <div className="flex items-center gap-2 mb-2 border-b border-white/5 pb-2">
                            <div className="flex gap-1.5">
                                <div className="w-2.5 h-2.5 rounded-full bg-red-500/50" />
                                <div className="w-2.5 h-2.5 rounded-full bg-amber-500/50" />
                                <div className="w-2.5 h-2.5 rounded-full bg-emerald-500/50" />
                            </div>
                            <span className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">
                                SciMind Terminal
                            </span>
                        </div>
                        <div className="h-32 overflow-y-auto space-y-1 custom-scrollbar pr-2">
                            {statusLogs.map((log, i) => (
                                <div key={i} className="text-xs font-mono text-emerald-400/80 animate-fadeIn">
                                    <span className="text-slate-600 mr-2">[{i}]</span>
                                    {log}
                                </div>
                            ))}
                            <div className="animate-pulse text-xs font-mono text-blue-400">
                                <span className="text-slate-600 mr-2">[_]</span>
                                Coordinando agentes NIM...
                            </div>
                        </div>
                    </div>

                    {/* Progress Line */}
                    <div className="max-w-xs mx-auto w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
                        <div
                            className="h-full bg-gradient-to-r from-blue-600 via-cyan-400 to-blue-600 animate-[progress_15s_ease-in-out_infinite]"
                            style={{ width: "100%" }}
                        />
                    </div>

                    <div className="h-12 flex items-center justify-center">
                        <p className="text-slate-400 text-sm italic max-w-xs mx-auto animate-fadeIn">
                            {statusMessage || loadingPhrase}
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
