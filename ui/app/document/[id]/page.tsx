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
    const [statusMessage, setStatusMessage] = useState<{ msg: string, type: 'success' | 'error' | 'info' } | null>(null);
    const [showSuccessSplash, setShowSuccessSplash] = useState(false);
    const [zoom, setZoom] = useState(100);
    const [iframeLoaded, setIframeLoaded] = useState(false);

    const API_BASE = "http://localhost:8000";
    const editorRef = useRef<HTMLTextAreaElement>(null);
    const iframeRef = useRef<HTMLIFrameElement>(null);

    // Initial load and LocalStorage persistence
    useEffect(() => {
        if (sessionId) {
            const savedDraft = localStorage.getItem(`scimind_draft_${sessionId}`);
            if (savedDraft) {
                setMarkdown(savedDraft);
            }
            fetchDraft();
        }
    }, [sessionId]);

    // Save to LocalStorage on change
    useEffect(() => {
        if (markdown && sessionId) {
            localStorage.setItem(`scimind_draft_${sessionId}`, markdown);
        }
    }, [markdown, sessionId]);

    const showToast = (msg: string, type: 'success' | 'error' | 'info' = 'success') => {
        setStatusMessage({ msg, type });
        if (type !== 'info') {
            setTimeout(() => setStatusMessage(null), 4000);
        }
    };

    const fetchDraft = async () => {
        setLoading(true);
        try {
            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/draft`);
            if (!resp.ok) throw new Error("No se pudo cargar el borrador");
            const data = await resp.json();

            // Prioridad a lo que hay en localStorage si es más reciente (opcional, por ahora mezclamos)
            if (!localStorage.getItem(`scimind_draft_${sessionId}`)) {
                setMarkdown(data.markdown);
            }

            setImages(data.images || []);

            if (data.pdf_url) {
                setPdfUrl(`${API_BASE}${data.pdf_url}`);
                setIframeLoaded(true);
            }
        } catch (err) {
            console.error(err);
            showToast("Error cargando sesión", "error");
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
            showToast("Borrador guardado", "success");
        } catch (err) {
            console.error(err);
            showToast("Error al guardar", "error");
        } finally {
            setIsSaving(false);
        }
    };

    const handleCompile = async () => {
        setIsCompiling(true);
        setIframeLoaded(false);
        showToast("Compilando LaTeX...", "info");

        try {
            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/compile`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown, session_id: sessionId }),
            });

            if (!resp.ok) {
                const errorData = await resp.json();
                throw new Error(errorData.detail || "Error en la compilación");
            }

            const data = await resp.json();

            // Refresh iframe
            if (iframeRef.current) {
                iframeRef.current.src = "about:blank";
                setTimeout(() => {
                    setPdfUrl(`${API_BASE}${data.pdf_url}?t=${Date.now()}`);
                }, 50);
            }

            showToast("¡Compilación exitosa!", "success");
        } catch (err: any) {
            console.error(err);
            showToast(err.message || "Error en la compilación", "error");
        } finally {
            setIsCompiling(false);
        }
    };

    const onIframeLoad = () => {
        if (pdfUrl && pdfUrl !== "about:blank") {
            setIframeLoaded(true);
            setShowSuccessSplash(true);
            setTimeout(() => setShowSuccessSplash(false), 2000);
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
        if (editorRef.current) editorRef.current.focus();
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-[#0b0f19] flex items-center justify-center text-white">
                <div className="animate-mesh opacity-30"></div>
                <div className="text-center space-y-4 relative z-10">
                    <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto shadow-[0_0_15px_rgba(59,130,246,0.5)]"></div>
                    <p className="text-slate-400 font-medium tracking-wider">Iniciando Live Editor...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-[#0b0f19] text-white flex flex-col relative overflow-hidden font-sans">
            <div className="animate-mesh opacity-20"></div>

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
                    <div className="logo font-semibold text-lg tracking-tight">
                        Sci<span className="text-blue-400 drop-shadow-[0_0_8px_rgba(59,130,246,0.4)]">Mind</span> <span className="font-light text-slate-400">Live Editor</span>
                    </div>
                </div>

                <div className="flex items-center gap-3">
                    <div className="hidden lg:flex items-center gap-2 px-3 py-1 bg-white/5 rounded-xl border border-white/5 mr-4">
                        <span className="text-[9px] text-slate-500 uppercase tracking-widest px-2 font-bold">Assets:</span>
                        {images.length > 0 ? images.map((img, i) => (
                            <button
                                key={i}
                                onClick={() => insertImageLink(img)}
                                className="w-8 h-8 rounded-lg bg-white/5 hover:bg-blue-500/20 border border-white/5 hover:border-blue-500/50 flex items-center justify-center transition-all group"
                                title={`Insertar ${img}`}
                            >
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="text-slate-500 group-hover:text-blue-400">
                                    <rect x="3" y="3" width="18" height="18" rx="2" />
                                    <circle cx="8.5" cy="8.5" r="1.5" />
                                    <path d="M21 15l-5-5L5 21" />
                                </svg>
                            </button>
                        )) : <span className="text-[9px] text-slate-600 italic px-2">Sin imágenes</span>}
                    </div>

                    <button
                        onClick={handleSave}
                        disabled={isSaving}
                        className="px-5 py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all active:scale-95 disabled:opacity-50"
                    >
                        {isSaving && <div className="w-3 h-3 border-2 border-slate-400 border-t-transparent rounded-full animate-spin"></div>}
                        {isSaving ? "Guardando..." : "Guardar"}
                    </button>

                    <button
                        onClick={handleCompile}
                        disabled={isCompiling}
                        className="px-6 py-2 bg-gradient-to-br from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 rounded-xl text-xs font-bold shadow-lg shadow-blue-500/20 transition-all flex items-center gap-2 active:scale-95 disabled:opacity-50"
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
                <section className="basis-[44%] flex flex-col border-r border-white/5 bg-slate-950/20">
                    <div className="h-10 flex items-center px-6 bg-slate-900/40 backdrop-blur-md border-b border-white/5 text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em]">
                        <svg className="w-3 h-3 mr-2 text-blue-500/60" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" /></svg>
                        Editor (Markdown)
                    </div>
                    <div className="flex-1 p-8 custom-scrollbar overflow-y-auto">
                        <textarea
                            ref={editorRef}
                            value={markdown}
                            onChange={(e) => setMarkdown(e.target.value)}
                            className="w-full h-full bg-transparent border-none outline-none resize-none font-mono text-sm leading-relaxed text-slate-300 placeholder:text-slate-700 selection:bg-blue-500/30"
                            placeholder="Escribe el contenido de tu reporte aquí..."
                            spellCheck={false}
                        />
                    </div>
                </section>

                {/* Preview Pane */}
                <section className="flex-1 flex flex-col bg-[#020617] relative">
                    <div className="h-10 flex items-center justify-between px-6 bg-slate-950/60 border-b border-white/5 z-20">
                        <span className="text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em] flex items-center gap-2">
                            <div className={`w-1.5 h-1.5 rounded-full ${iframeLoaded ? 'bg-green-500 animate-pulse' : 'bg-slate-600'}`}></div>
                            Vista Previa Real-Time
                        </span>
                        <div className="flex items-center gap-4">
                            <div className="flex bg-white/5 rounded-lg border border-white/5 p-0.5">
                                <button onClick={() => setZoom(Math.max(50, zoom - 10))} className="p-1 px-2 hover:bg-white/10 text-[10px] text-slate-400 transition-colors">-</button>
                                <span className="px-2 text-[9px] font-mono text-slate-500 flex items-center min-w-[3rem] justify-center">{zoom}%</span>
                                <button onClick={() => setZoom(Math.min(200, zoom + 10))} className="p-1 px-2 hover:bg-white/10 text-[10px] text-slate-400 transition-colors">+</button>
                            </div>
                        </div>
                    </div>

                    <div className="flex-1 overflow-auto custom-scrollbar flex flex-col items-center p-8 bg-grid-slate-900/[0.04]">
                        {pdfUrl ? (
                            <div
                                className={`relative bg-transparent shadow-[0_40px_100px_-20px_rgba(0,0,0,0.8)] transition-all duration-700 ease-out origin-top w-full max-w-[850px] ${iframeLoaded ? 'opacity-100 translate-y-0 scale-100' : 'opacity-0 translate-y-8 scale-[0.98]'}`}
                                style={{
                                    height: '1150px',
                                    transform: `scale(${zoom / 100})`,
                                    filter: isCompiling ? 'blur(4px)' : 'none',
                                }}
                            >
                                <iframe
                                    ref={iframeRef}
                                    src={`${pdfUrl}#toolbar=0&navpanes=0&scrollbar=0&view=FitH`}
                                    className="w-full h-full border-none rounded-sm"
                                    onLoad={onIframeLoad}
                                />

                                {/* Overlay de carga */}
                                {isCompiling && (
                                    <div className="absolute inset-0 bg-slate-900/40 backdrop-blur-[2px] z-10 rounded-sm flex items-center justify-center">
                                        <div className="w-10 h-10 border-2 border-blue-500/50 border-t-blue-500 rounded-full animate-spin"></div>
                                    </div>
                                )}
                            </div>
                        ) : (
                            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-6 max-w-sm">
                                <div className="w-20 h-20 bg-slate-900/50 rounded-3xl flex items-center justify-center border border-white/5 shadow-inner">
                                    <svg className="w-10 h-10 text-slate-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                    </svg>
                                </div>
                                <div className="space-y-3">
                                    <h3 className="text-slate-300 font-medium text-lg tracking-tight">Preparando Visor...</h3>
                                    <p className="text-slate-500 text-xs leading-relaxed font-light">
                                        Si ya generaste el grafo, el reporte debería aparecer aquí en segundos. Si no, haz clic abajo.
                                    </p>
                                </div>
                                <button
                                    onClick={handleCompile}
                                    className="px-8 py-3 bg-white/5 hover:bg-white/10 border border-white/5 hover:border-white/10 rounded-2xl text-[11px] font-bold text-slate-400 hover:text-white transition-all active:scale-95"
                                >
                                    Fuerzo Generación PDF
                                </button>
                            </div>
                        )}
                    </div>

                    {/* Success Splash Overlay */}
                    {showSuccessSplash && (
                        <div className="absolute inset-0 flex items-center justify-center bg-slate-950/80 backdrop-blur-md z-[100] transition-all animate-in fade-in duration-500">
                            <div className="text-center animate-in zoom-in duration-500 flex flex-col items-center">
                                <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center shadow-[0_0_40px_rgba(59,130,246,0.5)] mb-6">
                                    <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={3}>
                                        <polyline points="20 6 9 17 4 12"></polyline>
                                    </svg>
                                </div>
                                <h2 className="text-2xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">¡Reporte Sincronizado!</h2>
                                <p className="text-slate-500 text-sm mt-2 font-light tracking-wide">La vista previa ha sido actualizada con éxito.</p>
                            </div>
                        </div>
                    )}
                </section>
            </main>

            {/* Notification Toasts */}
            <div className="fixed top-8 right-8 z-[1000] flex flex-col gap-3">
                {statusMessage && (
                    <div className={`px-5 py-3 rounded-2xl border backdrop-blur-xl shadow-2xl flex items-center gap-3 animate-in slide-in-from-right duration-500 min-w-[240px]
                       ${statusMessage.type === 'success' ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400' :
                            statusMessage.type === 'error' ? 'bg-rose-500/10 border-rose-500/20 text-rose-400' :
                                'bg-blue-500/10 border-blue-500/20 text-blue-400'}`}
                    >
                        {statusMessage.type === 'info' ? (
                            <div className="w-4 h-4 border-2 border-blue-400/30 border-t-blue-400 rounded-full animate-spin"></div>
                        ) : statusMessage.type === 'success' ? (
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" /></svg>
                        ) : (
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                        )}
                        <p className="text-xs font-semibold tracking-tight uppercase tracking-widest">{statusMessage.msg}</p>
                    </div>
                )}
            </div>
        </div>
    );
}
