"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";

// Components
import ArtifactSidebar from "@/components/editor/ArtifactSidebar";
import SectionEditor from "@/components/editor/SectionEditor";
import ConfirmDialog from "@/components/common/ConfirmDialog";
import { useToast } from "@/components/common/Toast";
import { Artifact } from "@/types";

export default function DocumentEditor() {
    const params = useParams();
    const router = useRouter();
    const sessionId = params.id as string;

    const [session, setSession] = useState<any>(null);
    const [artifacts, setArtifacts] = useState<Artifact[]>([]);
    const [selectedArtifact, setSelectedArtifact] = useState<Artifact | null>(null);
    const [editText, setEditText] = useState("");
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [activeTab, setActiveTab] = useState<"viewer" | "editor">("viewer");
    const [isDirty, setIsDirty] = useState(false);
    const [autosaveStatus, setAutosaveStatus] = useState<"idle" | "saving" | "saved">("idle");
    const [conflictDialog, setConflictDialog] = useState<{ isOpen: boolean; message: string; serverVersion?: string }>({
        isOpen: false,
        message: "",
    });

    // Refs for autosave
    const saveTimeoutRef = useRef<NodeJS.Timeout | null>(null);
    const lastAutosaveRef = useRef<number>(0);

    // Toast notifications
    const { showToast, ToastContainer } = useToast();

    const API_BASE = "http://localhost:8000";

    useEffect(() => {
        if (sessionId) {
            fetchData();
        }
    }, [sessionId]);

    // Handle dirtiness and autosave
    useEffect(() => {
        if (selectedArtifact && editText !== selectedArtifact.user_text) {
            setIsDirty(true);
            setAutosaveStatus("idle");

            // Debounced autosave (non-approved, just draft update)
            if (saveTimeoutRef.current) clearTimeout(saveTimeoutRef.current);
            saveTimeoutRef.current = setTimeout(() => {
                const now = Date.now();
                // Only autosave if at least 3 seconds have passed since last autosave
                if (now - lastAutosaveRef.current > 3000) {
                    handleSaveArtifact(false); // background save
                    lastAutosaveRef.current = now;
                }
            }, 3000); // Reduced from 5s to 3s for better UX
        } else {
            setIsDirty(false);
        }
        return () => {
            if (saveTimeoutRef.current) clearTimeout(saveTimeoutRef.current);
        };
    }, [editText, selectedArtifact]);

    const fetchData = async () => {
        setLoading(true);
        try {
            const sResp = await fetch(`${API_BASE}/api/session/${sessionId}`);
            if (!sResp.ok) throw new Error("Sesión no encontrada");
            const sData = await sResp.json();
            setSession(sData);

            const aResp = await fetch(`${API_BASE}/api/artifacts/${sessionId}`);
            if (!aResp.ok) throw new Error("Error al cargar artifacts");
            const aData = await aResp.json();
            setArtifacts(aData);

            if (aData.length > 0) {
                setSelectedArtifact(aData[0]);
                setEditText(aData[0].user_text);
            }
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleSaveArtifact = async (markAsApproved: boolean = true, forceVersion?: number) => {
        if (!selectedArtifact) return;
        if (!markAsApproved && !isDirty) return; // Don't autosave if not changed

        if (markAsApproved) {
            setSaving(true);
        } else {
            setAutosaveStatus("saving");
        }

        try {
            const resp = await fetch(`${API_BASE}/api/artifacts/${sessionId}/${selectedArtifact.id}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_text: editText,
                    status: markAsApproved ? "approved" : selectedArtifact.status,
                    version: forceVersion ?? selectedArtifact.version, // OPTIMISTIC CONCURRENCY
                }),
            });

            if (resp.status === 409) {
                const data = await resp.json();
                const conflict = data.detail;
                const serverVersion = data.server_version;
                
                // Show conflict dialog
                setConflictDialog({
                    isOpen: true,
                    message: conflict.message || "Este artifact ha sido modificado por otra sesión. ¿Deseas sobrescribir con tu versión actual?",
                    serverVersion: serverVersion,
                });
                
                if (markAsApproved) {
                    setSaving(false);
                } else {
                    setAutosaveStatus("idle");
                }
                return;
            }

            if (!resp.ok) {
                const errorData = await resp.json().catch(() => ({}));
                throw new Error(errorData.detail || "Error al guardar");
            }

            const updated = await resp.json();
            const newVersion = updated.version || selectedArtifact.version + 1;

            setArtifacts((prev) =>
                prev.map((a) => (a.id === selectedArtifact.id ? { ...a, user_text: editText, status: markAsApproved ? "approved" : a.status, version: newVersion } : a))
            );

            // Update selected locally
            setSelectedArtifact((prev) => (prev ? { ...prev, user_text: editText, status: markAsApproved ? "approved" : prev.status, version: newVersion } : null));
            setIsDirty(false);

            if (markAsApproved) {
                showToast("Artifact guardado y aprobado exitosamente", "success");
            } else {
                setAutosaveStatus("saved");
                setTimeout(() => setAutosaveStatus("idle"), 2000);
            }
        } catch (err: any) {
            console.error(err.message);
            if (markAsApproved) {
                showToast(`Error al guardar: ${err.message}`, "error");
            } else {
                setAutosaveStatus("idle");
                showToast("Error en autoguardado. Intenta guardar manualmente.", "warning");
            }
        } finally {
            if (markAsApproved) {
                setSaving(false);
            }
        }
    };

    const handleConflictResolution = async (overwrite: boolean) => {
        setConflictDialog({ isOpen: false, message: "" });
        
        if (overwrite && selectedArtifact) {
            // Force save with a higher version
            const forceVersion = conflictDialog.serverVersion ? conflictDialog.serverVersion + 1 : selectedArtifact.version + 1;
            await handleSaveArtifact(true, forceVersion);
        } else {
            // Refresh to get latest version
            await fetchData();
            if (selectedArtifact) {
                setEditText(selectedArtifact.user_text);
            }
            showToast("Se cargó la versión más reciente del servidor", "info");
        }
    };

    const handleCompile = async () => {
        if (isDirty) {
            // Confirm before compiling if there are unsaved changes
            const shouldProceed = window.confirm("Tienes cambios sin guardar. ¿Deseas guardarlos antes de compilar?");
            if (shouldProceed) {
                await handleSaveArtifact(true);
            }
        }

        setSaving(true);
        try {
            const resp = await fetch(`${API_BASE}/api/artifacts/${sessionId}/compile`, {
                method: "POST",
            });
            if (!resp.ok) {
                const errorData = await resp.json().catch(() => ({}));
                throw new Error(errorData.detail || "Error en la compilación LaTeX");
            }
            const data = await resp.json();
            showToast("¡Compilación exitosa! Abriendo PDF...", "success");
            setTimeout(() => {
                window.open(`${API_BASE}${data.pdf_url}`, "_blank");
            }, 500);
        } catch (err: any) {
            showToast(`Error: ${err.message}`, "error");
        } finally {
            setSaving(false);
        }
    };

    const syncFromSynthesis = async () => {
        if (!session || !session.result_synthesis) return;
        
        if (isDirty) {
            const shouldProceed = window.confirm("Tienes cambios sin guardar. ¿Deseas continuar? Se perderán los cambios actuales.");
            if (!shouldProceed) return;
        }

        setLoading(true);
        try {
            const sections = session.result_synthesis.split(/(?=## )/g);
            for (let i = 0; i < sections.length; i++) {
                const content = sections[i].trim();
                if (!content) continue;
                const firstLine = content.split("\n")[0].replace("## ", "");
                const sectionName = firstLine || `Sección ${i + 1}`;
                const payload = {
                    id: `art_${Date.now()}_${i}`,
                    document_id: sessionId,
                    section: sectionName,
                    original_text: content,
                    user_text: content,
                    status: "draft",
                    version: 1,
                    history: [],
                };
                await fetch(`${API_BASE}/api/artifacts/${sessionId}`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload),
                });
            }
            await fetchData();
            showToast("Artifacts sincronizados desde la síntesis", "success");
        } catch (err: any) {
            showToast(`Error al sincronizar: ${err.message}`, "error");
        } finally {
            setLoading(false);
        }
    };

    if (loading && !session) {
        return (
            <div className="min-h-screen bg-slate-950 flex items-center justify-center">
                <div className="text-center space-y-4">
                    <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto" />
                    <p className="text-slate-400 font-medium">Cargando editor de documentos...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-slate-950 text-white font-sans selection:bg-blue-500/30">
            <header className="h-16 border-b border-white/10 backdrop-blur-md bg-slate-950/50 sticky top-0 z-50">
                <div className="max-w-[1800px] mx-auto h-full px-6 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                        <Link href="/" className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                            <svg className="w-5 h-5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                            </svg>
                        </Link>
                        <div className="h-8 w-px bg-white/10 mx-2" />
                        <div>
                            <h1 className="text-sm font-bold truncate max-w-md">
                                Editor: {session?.protocol?.research_title || "Documento sin título"}
                            </h1>
                            <div className="flex items-center gap-2">
                                <p className="text-[10px] text-slate-500 uppercase tracking-widest">{sessionId}</p>
                                {isDirty && (
                                    <span className="flex items-center gap-1 text-[9px] text-amber-500 animate-pulse font-bold">
                                        <span className="w-1 h-1 bg-amber-500 rounded-full" /> Cambios sin guardar
                                    </span>
                                )}
                                {autosaveStatus === "saving" && !isDirty && (
                                    <span className="flex items-center gap-1 text-[9px] text-blue-400 font-bold">
                                        <span className="w-1 h-1 bg-blue-400 rounded-full animate-pulse" /> Guardando...
                                    </span>
                                )}
                                {autosaveStatus === "saved" && (
                                    <span className="flex items-center gap-1 text-[9px] text-emerald-400 font-bold">
                                        <span className="w-1 h-1 bg-emerald-400 rounded-full" /> Guardado
                                    </span>
                                )}
                            </div>
                        </div>
                    </div>

                    <div className="flex items-center gap-3">
                        <div className="flex bg-white/5 p-1 rounded-xl border border-white/10">
                            <button
                                onClick={() => setActiveTab("viewer")}
                                className={`px-4 py-1.5 rounded-lg text-xs font-medium transition-all ${activeTab === "viewer" ? "bg-blue-600 text-white shadow-lg shadow-blue-600/20" : "text-slate-400 hover:text-white"
                                    }`}
                            >
                                Visor PDF
                            </button>
                            <button
                                onClick={() => setActiveTab("editor")}
                                className={`px-4 py-1.5 rounded-lg text-xs font-medium transition-all ${activeTab === "editor" ? "bg-blue-600 text-white shadow-lg shadow-blue-600/20" : "text-slate-400 hover:text-white"
                                    }`}
                            >
                                Editor de Secciones
                            </button>
                        </div>

                        <button
                            onClick={handleCompile}
                            disabled={saving}
                            className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-lg transition-all shadow-lg shadow-emerald-600/20 disabled:opacity-50"
                        >
                            🚀 {saving ? "Compilando..." : "Compilar Final"}
                        </button>
                    </div>
                </div>
            </header>

            <main className="h-[calc(100vh-4rem)] flex overflow-hidden">
                <ArtifactSidebar
                    artifacts={artifacts}
                    selectedArtifactId={selectedArtifact?.id || null}
                    onSelect={(art) => {
                        if (isDirty) {
                            // Autosave before switching? Or confirm? 
                            // Let's autosave immediately for UX smoothness
                            handleSaveArtifact(false);
                        }
                        setSelectedArtifact(art);
                        setEditText(art.user_text);
                        setActiveTab("editor");
                    }}
                    onSync={syncFromSynthesis}
                />

                <section className="flex-1 relative bg-black">
                    {activeTab === "viewer" ? (
                        <div className="w-full h-full flex flex-col">
                            <div className="p-3 bg-slate-900/80 border-b border-white/10 flex justify-between items-center text-xs">
                                <span className="text-slate-400">Previsualización del Documento Generado</span>
                                <span className="text-blue-400 font-mono">PDF Viewer Engine</span>
                            </div>
                            <div className="flex-1 bg-slate-800 flex items-center justify-center p-8 overflow-y-auto">
                                <div className="w-full h-full max-w-4xl bg-white shadow-2xl rounded-sm overflow-hidden flex flex-col">
                                    <div className="p-12 text-slate-900 prose prose-slate max-w-none overflow-y-auto h-full selection:bg-blue-100">
                                        <h1 className="text-3xl font-bold mb-4">{session?.protocol?.research_title}</h1>
                                        <div className="whitespace-pre-wrap font-serif text-lg leading-relaxed">{session?.result_synthesis || "Cargando..."}</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="w-full h-full flex">
                            <SectionEditor
                                sectionName={selectedArtifact?.section || ""}
                                content={editText}
                                onContentChange={setEditText}
                                onSave={() => handleSaveArtifact(true)}
                                disabled={!selectedArtifact}
                                saving={saving}
                                isDirty={isDirty}
                            />
                            <div className="w-[40%] bg-slate-900/30 overflow-y-auto custom-scrollbar p-8">
                                <div className="flex items-center justify-between mb-6">
                                    <h3 className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Vista Previa Renderizada</h3>
                                    {isDirty && <span className="text-[9px] text-blue-400 font-medium">Editando...</span>}
                                </div>
                                <div className="prose prose-invert prose-blue max-w-none">
                                    <div className="whitespace-pre-wrap font-serif text-slate-400 leading-relaxed">{editText}</div>
                                </div>
                            </div>
                        </div>
                    )}
                </section>
            </main>

            {/* Confirmation Dialog */}
            <ConfirmDialog
                isOpen={conflictDialog.isOpen}
                title="Conflicto de Versión"
                message={conflictDialog.message}
                confirmText="Sobrescribir"
                cancelText="Cargar Versión del Servidor"
                variant="warning"
                onConfirm={() => handleConflictResolution(true)}
                onCancel={() => handleConflictResolution(false)}
            />

            {/* Toast Notifications */}
            <ToastContainer />
        </div>
    );
}
