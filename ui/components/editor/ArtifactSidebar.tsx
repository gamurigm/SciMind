"use client";

import React from "react";
import { Artifact } from "@/types";

interface ArtifactSidebarProps {
    artifacts: Artifact[];
    selectedArtifactId: string | null;
    onSelect: (art: Artifact) => void;
    onSync: () => void;
}

export default function ArtifactSidebar({
    artifacts,
    selectedArtifactId,
    onSelect,
    onSync,
}: ArtifactSidebarProps) {
    return (
        <aside className="w-80 border-r border-white/10 bg-slate-900/50 flex flex-col">
            <div className="p-4 border-b border-white/10">
                <div className="flex items-center justify-between mb-2">
                    <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest">Secciones</h3>
                    {artifacts.length === 0 && (
                        <button onClick={onSync} className="text-[10px] text-blue-400 hover:underline">
                            Inicializar
                        </button>
                    )}
                </div>
                <p className="text-[10px] text-slate-500">Selecciona una sección para editar su contenido.</p>
            </div>

            <div className="flex-1 overflow-y-auto custom-scrollbar p-2 space-y-1">
                {artifacts.length === 0 ? (
                    <div className="p-8 text-center space-y-2">
                        <p className="text-xs text-slate-600">No hay artifacts creados.</p>
                        <button
                            onClick={onSync}
                            className="px-4 py-2 bg-blue-600/10 text-blue-400 border border-blue-500/20 rounded-lg text-xs hover:bg-blue-600/20 transition-all font-medium"
                        >
                            Extraer del Reporte
                        </button>
                    </div>
                ) : (
                    artifacts.map((art) => (
                        <button
                            key={art.id}
                            onClick={() => onSelect(art)}
                            className={`w-full text-left p-3 rounded-xl transition-all border ${selectedArtifactId === art.id ? "bg-blue-600/10 border-blue-500/50" : "border-transparent hover:bg-white/5"
                                }`}
                        >
                            <div className="flex justify-between items-start mb-1">
                                <span className="text-xs font-bold text-white truncate max-w-[180px]">{art.section}</span>
                                <div
                                    className={`w-2 h-2 rounded-full ${art.status === "approved" ? "bg-emerald-500" : "bg-amber-500 animate-pulse"
                                        }`}
                                />
                            </div>
                            <p className="text-[10px] text-slate-500 line-clamp-2 leading-relaxed">
                                {art.user_text.slice(0, 100)}...
                            </p>
                            <div className="mt-2 flex items-center justify-between">
                                <span className="text-[9px] text-slate-600">v{art.version}</span>
                                <span className="text-[9px] uppercase tracking-tighter text-slate-600">{art.status}</span>
                            </div>
                        </button>
                    ))
                )}
            </div>
        </aside>
    );
}
