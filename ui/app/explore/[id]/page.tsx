"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";

interface Fact {
    fact: string;
    source: string;
    target: string;
    created_at: string;
}

export default function GraphExplorer() {
    const params = useParams();
    const sessionId = params.id as string;

    const [session, setSession] = useState<any>(null);
    const [query, setQuery] = useState("");
    const [results, setResults] = useState<Fact[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [recentFacts, setRecentFacts] = useState<Fact[]>([]);

    const API_BASE = "http://localhost:8000";

    useEffect(() => {
        if (sessionId) {
            fetchSession();
            // Initially load some "recent" knowledge without a specific query
            handleSearch("principales hallazgos y metodologías", true);
        }
    }, [sessionId]);

    const fetchSession = async () => {
        try {
            const resp = await fetch(`${API_BASE}/api/session/${sessionId}`);
            if (resp.ok) {
                const data = await resp.json();
                setSession(data);
            }
        } catch (err) {
            console.error("Error fetching session:", err);
        }
    };

    const handleSearch = async (searchQuery: string, isInitial: boolean = false) => {
        const q = searchQuery || query;
        if (!q) return;

        if (!isInitial) setLoading(true);
        setError(null);
        try {
            const resp = await fetch(`${API_BASE}/v1/retrieve`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: q,
                    session_id: sessionId,
                    limit: 12,
                }),
            });

            if (!resp.ok) throw new Error("Error al consultar el grafo de conocimiento");
            const data = await resp.json();

            if (isInitial) {
                setRecentFacts(data.results);
            } else {
                setResults(data.results);
            }
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const suggestions = [
        "¿Cuáles son los desafíos mencionados?",
        "Resumen de metodologías utilizadas",
        "Principales tecnologías y herramientas",
        "Limitaciones de los estudios actuales",
        "Tendencias futuras de investigación",
    ];

    return (
        <div className="min-h-screen bg-[#020617] text-slate-200 font-sans selection:bg-blue-500/30">
            {/* Background Glow */}
            <div className="fixed inset-0 overflow-hidden pointer-events-none">
                <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-600/10 blur-[120px] rounded-full" />
                <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-indigo-600/10 blur-[120px] rounded-full" />
            </div>

            <header className="h-16 border-b border-white/5 backdrop-blur-xl bg-slate-950/50 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto h-full px-6 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                        <Link href="/" className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                            <svg className="w-5 h-5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                            </svg>
                        </Link>
                        <div className="h-6 w-px bg-white/10" />
                        <Link href="/" className="flex items-center gap-3 hover:opacity-80 transition-opacity cursor-pointer">
                            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center shadow-[0_0_10px_rgba(59,130,246,0.3)]">
                                <span className="text-xs font-bold text-white">S</span>
                            </div>
                            <div>
                                <h1 className="text-sm font-bold text-white uppercase tracking-wider">Graphiti Explorer</h1>
                                <p className="text-[10px] text-blue-400 font-mono">{sessionId}</p>
                            </div>
                        </Link>
                    </div>

                    <div className="hidden md:flex items-center gap-6 text-[11px] font-bold uppercase tracking-widest text-slate-500">
                        <span className="text-blue-500">Descubrimiento</span>
                        <Link href={`/document/${sessionId}`} className="hover:text-white transition-colors">Reporte</Link>
                        <span>Neo4j Active</span>
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-6 py-12 relative">
                <div className="max-w-3xl mx-auto text-center space-y-6 mb-16">
                    <h2 className="text-4xl md:text-5xl font-black text-white tracking-tight">
                        Descubre <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400">Conexiones Semánticas</span>
                    </h2>
                    <p className="text-slate-400 text-lg">
                        Consulta el grafo de conocimiento generado a partir de tus artículos.
                        SciMind utiliza <span className="text-blue-400 font-semibold">Graphiti</span> para mapear relaciones profundas.
                    </p>

                    <div className="relative mt-8">
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && handleSearch("")}
                            placeholder="Pregunta algo al grafo... (ej: ¿Qué metodologías son comunes?)"
                            className="w-full px-6 py-5 bg-white/5 border border-white/10 rounded-2xl text-white placeholder:text-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all text-lg shadow-2xl"
                        />
                        <button
                            onClick={() => handleSearch("")}
                            disabled={loading}
                            className="absolute right-3 top-1/2 -translate-y-1/2 px-6 py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl transition-all shadow-lg shadow-blue-600/20 disabled:opacity-50"
                        >
                            {loading ? "Consultando..." : "Buscar"}
                        </button>
                    </div>

                    <div className="flex flex-wrap justify-center gap-2 mt-4">
                        {suggestions.map((s, i) => (
                            <button
                                key={i}
                                onClick={() => {
                                    setQuery(s);
                                    handleSearch(s);
                                }}
                                className="px-3 py-1.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-full text-[11px] text-slate-400 hover:text-white transition-all"
                            >
                                {s}
                            </button>
                        ))}
                    </div>
                </div>

                {error && (
                    <div className="max-w-2xl mx-auto p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm mb-8 text-center">
                        {error}
                    </div>
                )}

                <div className="space-y-12 animate-fadeIn">
                    {results.length > 0 && (
                        <section className="space-y-6">
                            <h3 className="text-xs font-bold text-blue-500 uppercase tracking-[0.2em] flex items-center gap-3">
                                <span className="h-px w-8 bg-blue-500/30" />
                                Resultados de la búsqueda
                            </h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                                {results.map((r, i) => (
                                    <GraphCard key={i} fact={r} index={i} />
                                ))}
                            </div>
                        </section>
                    )}

                    <section className="space-y-6">
                        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-[0.2em] flex items-center gap-3">
                            <span className="h-px w-8 bg-slate-800" />
                            Conocimiento Reciente Extraído
                        </h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 opacity-80">
                            {recentFacts.length > 0 ? (
                                recentFacts.map((r, i) => (
                                    <GraphCard key={`recent-${i}`} fact={r} index={i} />
                                ))
                            ) : (
                                <div className="col-span-full py-12 text-center text-slate-600 text-sm italic">
                                    No se ha extraído conocimiento aún. Ejecuta la búsqueda primero.
                                </div>
                            )}
                        </div>
                    </section>
                </div>
            </main>

            <style jsx global>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fadeIn {
          animation: fadeIn 0.8s ease-out forwards;
        }
      `}</style>
        </div>
    );
}

function GraphCard({ fact, index }: { fact: Fact; index: number }) {
    return (
        <div
            className="group bg-[#0f172a]/40 backdrop-blur-sm border border-white/5 p-6 rounded-3xl hover:border-blue-500/30 transition-all duration-500 hover:shadow-2xl hover:shadow-blue-500/5 flex flex-col justify-between"
            style={{ animationDelay: `${index * 0.1}s` }}
        >
            <div className="space-y-4">
                <div className="flex items-center gap-3">
                    <div className="p-2 bg-blue-500/10 rounded-lg">
                        <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                    </div>
                    <span className="text-[10px] uppercase font-bold text-slate-500 tracking-tighter">Hecho Extraído</span>
                </div>

                <p className="text-lg font-medium text-slate-200 leading-snug">
                    {fact.fact}
                </p>
            </div>

            <div className="mt-8 pt-4 border-t border-white/5 flex items-center justify-between">
                <div className="flex -space-x-2">
                    <div className="w-6 h-6 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-[8px] font-bold text-blue-400">
                        {fact.source?.[0] || 'S'}
                    </div>
                    <div className="w-6 h-6 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-[8px] font-bold text-indigo-400">
                        {fact.target?.[0] || 'T'}
                    </div>
                </div>
                <div className="text-right">
                    <p className="text-[9px] font-black text-slate-500 uppercase tracking-widest truncate max-w-[150px]">
                        {fact.source} → {fact.target}
                    </p>
                </div>
            </div>
        </div>
    );
}
