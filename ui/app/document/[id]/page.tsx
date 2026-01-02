"use client";

import { useState, useEffect, useRef } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import WorkingAnimation from "@/components/WorkingAnimation";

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
    const [systemBusy, setSystemBusy] = useState(false);

    const API_BASE = "http://localhost:8000";
    const editorRef = useRef<HTMLTextAreaElement>(null);
    const iframeRef = useRef<HTMLIFrameElement>(null);

    // Initial load
    useEffect(() => {
        if (sessionId) {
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
        setStatusMessage({ msg: "Sincronizando con el servidor...", type: 'info' });
        try {
            const resp = await fetch(`${API_BASE}/api/editor/${sessionId}/draft`);
            if (!resp.ok) {
                // Check if it's a 404 or session not found
                if (resp.status === 404) {
                    router.push('/not-found');
                    return;
                }
                const errorData = await resp.json().catch(() => ({}));
                throw new Error(errorData.detail || "No se pudo cargar el borrador");
            }
            const data = await resp.json();

            // Logic for markdown:
            // 1. If we have a draft in localStorage, use it (user's unsaved work)
            // 2. Otherwise, use the server's version
            const savedDraft = localStorage.getItem(`scimind_draft_${sessionId}`);
            
            // Heuristic: If saved draft is empty/whitespace or significantly smaller than server version (and server version is substantial),
            // prefer server version. This fixes issues where a previous empty state was saved.
            const serverHasContent = data.markdown && data.markdown.length > 50;
            const localIsTiny = savedDraft && savedDraft.length < 20;
            
            if (savedDraft && savedDraft.trim().length > 0 && !(serverHasContent && localIsTiny)) {
                setMarkdown(savedDraft);
                if (serverHasContent && savedDraft !== data.markdown) {
                    showToast("Se cargó tu versión local no guardada", "info");
                }
            } else {
                setMarkdown(data.markdown);
                // Update local storage to match server if we're resetting
                if (data.markdown) {
                    localStorage.setItem(`scimind_draft_${sessionId}`, data.markdown);
                }
            }

            setImages(data.images || []);

            if (data.pdf_url) {
                setPdfUrl(`${API_BASE}${data.pdf_url}?t=${Date.now()}`);
                setIframeLoaded(true);
            }

            setStatusMessage({ msg: "Datos recuperados", type: 'success' });
            setTimeout(() => setStatusMessage(null), 2000);
        } catch (err: any) {
            console.error(err);
            showToast(err.message || "Error cargando sesión", "error");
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
                <div className="relative z-10 flex flex-col items-center gap-4">
                    <div className="loader-ring"></div>
                    <div className="text-lg tracking-wider font-medium text-slate-300">Cargando editor...</div>
                </div>
            </div>
        );
    }

    // Show busy animation if system is processing another SLR
    if (systemBusy) {
        return <WorkingAnimation />;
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
                    <Link href="/" className="flex items-center gap-3 hover:opacity-80 transition-opacity cursor-pointer">
                        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center shadow-[0_0_10px_rgba(59,130,246,0.3)]">
                            <span className="text-xs font-bold text-white">S</span>
                        </div>
                        <div className="logo font-semibold text-lg tracking-tight">
                            Sci<span className="text-blue-400 drop-shadow-[0_0_8px_rgba(59,130,246,0.4)]">Mind</span> <span className="font-light text-slate-400">Live Editor</span>
                        </div>
                    </Link>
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
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M21 2v6h-6" /><path d="M3 12a9 9 0 0 1 15-6.7L21 8" /><path d="M3 22v-6h6" /><path d="M21 12a9 9 0 0 1-15 6.7L3 16" /></svg>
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
                    <div className="h-10 border-b border-white/5 flex items-center justify-between px-6 bg-slate-950/40 backdrop-blur-md z-20">
                        <div className="flex items-center gap-2">
                            <div className={`w-2 h-2 rounded-full ${iframeLoaded ? 'bg-emerald-500 shadow-[0_0_10px_rgba(16,185,129,0.4)]' : 'bg-slate-600'}`}></div>
                            <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-slate-500">
                                Vista Previa Real-Time
                            </span>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="flex bg-white/5 rounded-lg border border-white/5 p-0.5">
                                <button
                                    onClick={() => setZoom(Math.max(50, zoom - 10))}
                                    className="p-1 px-2 hover:bg-white/10 text-[10px] text-slate-400 transition-colors"
                                    title="Alejar"
                                >-</button>
                                <span className="px-2 text-[9px] font-mono text-slate-500 flex items-center min-w-[3rem] justify-center">{zoom}%</span>
                                <button
                                    onClick={() => setZoom(Math.min(200, zoom + 10))}
                                    className="p-1 px-2 hover:bg-white/10 text-[10px] text-slate-400 transition-colors"
                                    title="Acercar"
                                >+</button>
                            </div>
                            <button
                                onClick={fetchDraft}
                                className="p-1 hover:bg-white/5 rounded text-slate-500 hover:text-white transition-all"
                                title="Recargar vista previa"
                            >
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
                            </button>
                        </div>
                    </div>

                    <div className="flex-1 overflow-auto custom-scrollbar flex flex-col items-center p-12 bg-[#0b0f19]">
                        {pdfUrl ? (
                            <div
                                className={`relative transition-all duration-700 ease-out origin-top w-full max-w-[850px] shadow-[0_50px_100px_rgba(0,0,0,0.7)] ${iframeLoaded ? 'opacity-100 translate-y-0 scale-100' : 'opacity-0 translate-y-10 scale-[0.98]'}`}
                                style={{
                                    height: '1100px',
                                    transform: `scale(${zoom / 100})`,
                                    filter: isCompiling ? 'blur(8px) grayscale(0.5)' : 'none',
                                    transition: 'all 0.6s cubic-bezier(0.16, 1, 0.3, 1)'
                                }}
                            >
                                <iframe
                                    ref={iframeRef}
                                    src={`${pdfUrl}#toolbar=0&navpanes=0&scrollbar=0&view=FitH`}
                                    className="w-full h-full border-none bg-white rounded-sm shadow-inner"
                                    onLoad={onIframeLoad}
                                />

                                {/* Overlay de carga sutil */}
                                {isCompiling && (
                                    <div className="absolute inset-0 bg-slate-950/30 backdrop-blur-[4px] z-10 rounded-sm flex flex-col items-center justify-center border border-white/5">
                                        <div className="w-12 h-12 border-4 border-blue-500/20 border-t-blue-500 rounded-full animate-spin mb-4"></div>
                                        <span className="text-[10px] text-white font-bold tracking-[0.3em] uppercase animate-pulse">Compilando...</span>
                                    </div>
                                )}
                            </div>
                        ) : (
                            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-8 max-w-sm">
                                <div className="w-24 h-24 bg-slate-900/50 rounded-[2.5rem] flex items-center justify-center border border-white/5 shadow-2xl relative group">
                                    <div className="absolute inset-0 bg-blue-600/5 blur-2xl group-hover:bg-blue-600/10 transition-all rounded-full"></div>
                                    <svg className="w-10 h-10 text-slate-700 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                    </svg>
                                </div>
                                <div className="space-y-4">
                                    <h3 className="text-slate-300 font-bold text-xl tracking-tight">Preparando Editor...</h3>
                                    <p className="text-slate-500 text-sm leading-relaxed font-light">
                                        Detectamos la sesión <span className="text-blue-500/60 font-mono">{sessionId}</span>. El reporte se cargará automáticamente al detectar cambios.
                                    </p>
                                </div>
                                <button
                                    onClick={fetchDraft}
                                    className="px-10 py-4 bg-gradient-to-br from-slate-800 to-slate-950 hover:from-slate-700 hover:to-slate-900 border border-white/5 rounded-2xl text-[11px] font-black text-slate-400 hover:text-white transition-all active:scale-95 shadow-2xl"
                                >
                                    Sincronizar Manualmente
                                </button>
                            </div>
                        )}
                    </div>

                    {/* Success Splash Overlay */}
                    {showSuccessSplash && (
                        <div className="absolute inset-0 flex items-center justify-center bg-slate-950/80 backdrop-blur-xl z-[100] transition-all animate-in fade-in duration-700">
                            <div className="text-center animate-in zoom-in slide-in-from-bottom-10 duration-700 flex flex-col items-center">
                                <div className="w-24 h-24 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center shadow-[0_0_60px_rgba(59,130,246,0.4)] mb-8 border border-white/20">
                                    <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={3}>
                                        <polyline points="20 6 9 17 4 12"></polyline>
                                    </svg>
                                </div>
                                <h2 className="text-3xl font-black bg-gradient-to-r from-white via-white to-slate-500 bg-clip-text text-transparent tracking-tight">¡Sincronización Exitosa!</h2>
                                <p className="text-slate-500 text-sm mt-3 font-light tracking-[0.1em] uppercase">El reporte PDF ha sido actualizado.</p>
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
