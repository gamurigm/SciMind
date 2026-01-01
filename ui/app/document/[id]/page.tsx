"use client";

import { useState, useEffect, useRef } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";

export default function LiveEditor() {
    const params = useParams();
    const router = useRouter();
    const sessionId = params.id as string;

    const [markdown, setMarkdown] = useState("");
    const [images, setImages] = useState<string[]>([]);
    const [pdfUrl, setPdfUrl] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);
    const [isCompiling, setIsCompiling] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const [statusMessage, setStatusMessage] = useState<string | null>(null);
    const [zoom, setZoom] = useState(100);

    const API_BASE = "http://localhost:8000";
    const editorRef = useRef<HTMLTextAreaElement>(null);

    useEffect(() => {
        if (sessionId) {
            fetchDraft();
        }
    }, [sessionId]);

    const fetchDraft = async () => {
        setLoading(true);
        try {
            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/draft`);
            if (!resp.ok) throw new Error("No se pudo cargar el borrador");
            const data = await resp.json();
            setMarkdown(data.markdown);
            setImages(data.images || []);

            // Si ya existe un PDF en la sesión, intentamos cargarlo
            // Por ahora, asumimos que el PDF se genera al compilar
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setIsSaving(true);
        try {
            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/save`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown, session_id: sessionId }),
            });
            if (!resp.ok) throw new Error("Error al guardar");
        } catch (err) {
            console.error(err);
        } finally {
            setIsSaving(false);
        }
    };

    const handleCompile = async () => {
        setIsCompiling(true);
        setStatusMessage("Compilando LaTeX...");

        try {
            // Primero guardamos los cambios actuales
            await handleSave();

            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/compile`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown, session_id: sessionId }),
            });

            if (!resp.ok) throw new Error("Error en la compilación");
            const data = await resp.json();

            // Actualizar URL del PDF con un timestamp para forzar refresco del iframe
            setPdfUrl(`${API_BASE}${data.pdf_url}?t=${Date.now()}`);
            setStatusMessage("¡Compilación exitosa!");
            setTimeout(() => setStatusMessage(null), 3000);
        } catch (err) {
            console.error(err);
            setStatusMessage("Error en la compilación");
            setTimeout(() => setStatusMessage(null), 5000);
        } finally {
            setIsCompiling(false);
        }
    };

    const insertImageLink = (img: string) => {
        if (!editorRef.current) return;
        const start = editorRef.current.selectionStart;
        const end = editorRef.current.selectionEnd;
        const text = editorRef.current.value;
        const before = text.substring(0, start);
        const after = text.substring(end);
        const newMarkdown = `${before}\n![Descripción de la imagen](${img})\n${after}`;
        setMarkdown(newMarkdown);
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-[#0b0f19] flex items-center justify-center text-white">
                <div className="animate-mesh"></div>
                <div className="text-center space-y-4 relative z-10">
                    <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
                    <p className="text-slate-400 font-medium">Iniciando Live Editor...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-[#0b0f19] text-white flex flex-col relative overflow-hidden">
            <div className="animate-mesh"></div>

            {/* Header */}
            <header className="h-16 flex items-center justify-between px-8 bg-slate-900/40 backdrop-blur-xl border-b border-white/10 relative z-50">
                <div className="flex items-center gap-6">
                    <Link href="/" className="group flex items-center gap-2 text-slate-400 hover:text-white transition-all">
                        <svg className="w-5 h-5 group-hover:-translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                        </svg>
                        <span className="text-sm font-medium">Dashboard</span>
                    </Link>
                    <div className="h-6 w-px bg-white/10"></div>
                    <div className="logo font-semibold text-lg">
                        Sci<span className="text-blue-400 drop-shadow-[0_0_10px_rgba(59,130,246,0.5)]">Mind</span> Live Editor
                    </div>
                </div>

                <div className="flex items-center gap-3">
                    <div className="hidden lg:flex items-center gap-2 px-3 py-1.5 bg-white/5 rounded-full border border-white/5 mr-4">
                        <span className="text-[10px] text-slate-500 uppercase tracking-widest px-2">Assets:</span>
                        {images.map((img, i) => (
                            <button
                                key={i}
                                onClick={() => insertImageLink(img)}
                                className="w-8 h-8 rounded-lg bg-white/10 hover:bg-blue-500/20 border border-white/5 hover:border-blue-500/50 flex items-center justify-center transition-all group"
                                title={`Insertar ${img}`}
                            >
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="text-slate-400 group-hover:text-blue-400">
                                    <rect x="3" y="3" width="18" height="18" rx="2" />
                                    <circle cx="8.5" cy="8.5" r="1.5" />
                                    <path d="M21 15l-5-5L5 21" />
                                </svg>
                            </button>
                        ))}
                    </div>

                    <button
                        onClick={handleSave}
                        disabled={isSaving}
                        className="btn px-5 py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all"
                    >
                        {isSaving && <div className="w-3 h-3 border-2 border-slate-400 border-t-transparent rounded-full animate-spin"></div>}
                        {isSaving ? "Guardando..." : "Guardar Borrador"}
                    </button>

                    <button
                        onClick={handleCompile}
                        disabled={isCompiling}
                        className="px-6 py-2 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 rounded-xl text-xs font-bold shadow-lg shadow-blue-500/20 transition-all flex items-center gap-2"
                    >
                        {isCompiling ? (
                            <div className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                        ) : (
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 2v6h-6" /><path d="M3 12a9 9 0 0 1 15-6.7L21 8" /><path d="M3 22v-6h6" /><path d="M21 12a9 9 0 0 1-15 6.7L3 16" /></svg>
                        )}
                        {isCompiling ? "Compilando..." : "Actualizar Reporte"}
                    </button>
                </div>
            </header>

            {/* Main Content */}
            <main className="flex-1 flex overflow-hidden relative z-10">
                {/* Editor Pane */}
                <section className="basis-[42%] flex flex-col border-right border-white/5">
                    <div className="h-10 flex items-center px-6 bg-slate-900/20 backdrop-blur-md border-b border-white/5 text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em]">
                        Contenido (Markdown)
                    </div>
                    <div className="flex-1 bg-white/[0.02] backdrop-blur-sm p-8 custom-scrollbar overflow-y-auto">
                        <textarea
                            ref={editorRef}
                            value={markdown}
                            onChange={(e) => setMarkdown(e.target.value)}
                            className="w-full h-full bg-transparent border-none outline-none resize-none font-mono text-sm leading-relaxed text-slate-300 placeholder:text-slate-600"
                            placeholder="Escribe el contenido de tu reporte aquí..."
                            spellCheck={false}
                        />
                    </div>
                </section>

                {/* Preview Pane */}
                <section className="flex-1 flex flex-col bg-[#020617] relative">
                    <div className="h-10 flex items-center justify-between px-6 bg-slate-950/50 border-b border-white/5 z-20">
                        <span className="text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em]">Vista Previa del Documento</span>
                        <div className="flex items-center gap-4">
                            <div className="flex bg-white/5 rounded-lg border border-white/5 p-0.5">
                                <button onClick={() => setZoom(Math.max(50, zoom - 10))} className="p-1 px-2 hover:bg-white/10 text-xs text-slate-400">-</button>
                                <span className="px-2 text-[10px] text-slate-500 flex items-center min-w-[3.5rem] justify-center">{zoom}%</span>
                                <button onClick={() => setZoom(Math.min(200, zoom + 10))} className="p-1 px-2 hover:bg-white/10 text-xs text-slate-400">+</button>
                            </div>
                        </div>
                    </div>

                    <div className="flex-1 overflow-auto custom-scrollbar flex flex-col items-center p-12 scroll-smooth">
                        {pdfUrl ? (
                            <div
                                className="bg-[#1e293b] shadow-[0_30px_60px_-15px_rgba(0,0,0,0.6)] rounded-sm overflow-hidden transition-all duration-300 origin-top"
                                style={{
                                    width: '100%',
                                    maxWidth: '900px',
                                    height: '1160px',
                                    transform: `scale(${zoom / 100})`,
                                    filter: isCompiling ? 'blur(8px) grayscale(0.5)' : 'none',
                                    opacity: isCompiling ? 0.3 : 1
                                }}
                            >
                                <iframe
                                    src={`${pdfUrl}#toolbar=0&navpanes=0&scrollbar=0`}
                                    className="w-full h-full border-none"
                                />
                            </div>
                        ) : (
                            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-6 max-w-sm">
                                <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center border border-white/5">
                                    <svg className="w-8 h-8 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                    </svg>
                                </div>
                                <div className="space-y-2">
                                    <h3 className="text-slate-300 font-semibold">Sin Vista Previa</h3>
                                    <p className="text-slate-500 text-xs leading-relaxed">
                                        Haz clic en "Actualizar Reporte" para generar la primera versión PDF con tu borrador actual.
                                    </p>
                                </div>
                                <button
                                    onClick={handleCompile}
                                    className="px-6 py-2.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-xs font-semibold transition-all"
                                >
                                    Generar PDF Ahora
                                </button>
                            </div>
                        )}
                    </div>
                </section>
            </main>

            {/* Status Badge */}
            <div className={`fixed bottom-8 right-8 z-[100] transition-all duration-500 ${statusMessage ? 'translate-y-0 opacity-100' : 'translate-y-10 opacity-0'}`}>
                <div className="px-6 py-3 bg-slate-900/90 backdrop-blur-xl border border-blue-500/50 rounded-2xl shadow-2xl flex items-center gap-4">
                    <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin"></div>
                    <span className="text-sm font-medium text-slate-200">{statusMessage}</span>
                </div>
            </div>
        </div>
    );
}
