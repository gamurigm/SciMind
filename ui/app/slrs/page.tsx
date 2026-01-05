"use client";

import React, { useEffect, useState } from 'react';
import Link from 'next/link';

interface SLRSession {
    session_id: string;
    topic: string;
    title: string;
    created_at: string;
    step: number;
    papers_count: number;
}

export default function SLRsPage() {
    const [sessions, setSessions] = useState<SLRSession[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const API_BASE = "http://localhost:8000";

    useEffect(() => {
        const fetchSessions = async () => {
            try {
                const response = await fetch(`${API_BASE}/api/sessions`);
                if (!response.ok) throw new Error("Error al cargar sesiones");
                const data = await response.json();
                setSessions(data.sessions || []);
            } catch (err) {
                setError((err as Error).message);
            } finally {
                setLoading(false);
            }
        };
        fetchSessions();
    }, []);

    const stepNames = ["Protocolo", "Preguntas", "Criterios", "Búsqueda", "Resultados", "Completado"];

    return (
        <div className="min-h-screen p-8 pt-32">
            <div className="max-w-5xl mx-auto">
                {/* Header */}
                <div className="mb-10">
                    <Link href="/" className="text-cyan-400 hover:text-cyan-300 text-sm font-medium mb-4 inline-flex items-center gap-2 transition-colors">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" /></svg>
                        Volver al Inicio
                    </Link>
                    <h1 className="text-4xl font-black text-white mt-4">
                        Mis Revisiones <span className="text-cyan-400">Sistemáticas</span>
                    </h1>
                    <p className="text-slate-400 mt-2">Gestiona tus SLRs activas y revisa el progreso de tus investigaciones.</p>
                </div>

                {/* Content */}
                {loading ? (
                    <div className="flex items-center justify-center py-20">
                        <div className="w-12 h-12 border-4 border-cyan-500/30 border-t-cyan-500 rounded-full animate-spin" />
                    </div>
                ) : error ? (
                    <div className="p-6 bg-red-500/10 border border-red-500/20 rounded-2xl text-center">
                        <p className="text-red-400 font-medium">{error}</p>
                        <p className="text-slate-500 text-sm mt-2">Asegúrese de que el servidor backend esté activo en localhost:8000</p>
                    </div>
                ) : sessions.length === 0 ? (
                    <div className="p-12 glass rounded-3xl text-center">
                        <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-cyan-500/20 to-blue-500/20 flex items-center justify-center">
                            <svg className="w-10 h-10 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                        </div>
                        <h3 className="text-xl font-bold text-white mb-2">No hay SLRs activas</h3>
                        <p className="text-slate-400 mb-6 max-w-sm mx-auto">Comienza creando un nuevo protocolo de investigación para tu primera revisión sistemática.</p>
                        <Link href="/" className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-bold rounded-xl hover:shadow-[0_0_30px_rgba(6,182,212,0.4)] transition-all">
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>
                            Crear Nueva SLR
                        </Link>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        {sessions.map((session) => (
                            <Link
                                key={session.session_id}
                                href={`/document/${session.session_id}`}
                                className="group p-6 glass rounded-2xl hover:border-cyan-500/30 transition-all hover:shadow-[0_0_40px_rgba(6,182,212,0.15)]"
                            >
                                <div className="flex items-start justify-between mb-4">
                                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform">
                                        <span className="text-white font-black text-lg">{session.step || 1}</span>
                                    </div>
                                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${(session.step || 1) === 6
                                            ? 'bg-emerald-500/20 text-emerald-400'
                                            : 'bg-amber-500/20 text-amber-400'
                                        }`}>
                                        {(session.step || 1) === 6 ? "Completada" : "En Progreso"}
                                    </span>
                                </div>
                                <h3 className="text-lg font-bold text-white mb-1 group-hover:text-cyan-400 transition-colors line-clamp-1">
                                    {session.title || session.topic || "SLR sin título"}
                                </h3>
                                <p className="text-slate-400 text-sm mb-4 line-clamp-2">
                                    {session.topic || "Tema de investigación no definido"}
                                </p>
                                <div className="flex items-center justify-between text-xs text-slate-500">
                                    <span className="flex items-center gap-1">
                                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                                        {session.papers_count || 0} papers
                                    </span>
                                    <span>Fase: {stepNames[(session.step || 1) - 1]}</span>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
