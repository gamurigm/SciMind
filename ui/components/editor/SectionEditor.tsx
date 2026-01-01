"use client";

import React from "react";

interface SectionEditorProps {
    sectionName: string;
    content: string;
    onContentChange: (v: string) => void;
    onSave: () => void;
    disabled: boolean;
    saving: boolean;
    isDirty?: boolean;
}

export default function SectionEditor({
    sectionName,
    content,
    onContentChange,
    onSave,
    disabled,
    saving,
    isDirty,
}: SectionEditorProps) {
    return (
        <div className="flex-1 flex flex-col border-r border-white/10">
            <div className="p-4 bg-slate-900/80 border-b border-white/10 flex justify-between items-center">
                <div className="flex items-center gap-4">
                    <h2 className="text-sm font-bold text-blue-400">
                        Editando: {sectionName || "Selecciona una sección"}
                    </h2>
                    {isDirty && (
                        <span className="text-[10px] bg-amber-500/10 text-amber-500 px-2 py-0.5 rounded border border-amber-500/20 font-bold uppercase tracking-tighter">
                            Cambios sin guardar
                        </span>
                    )}
                </div>
                <div className="flex items-center gap-2">
                    <button
                        onClick={onSave}
                        disabled={saving || disabled}
                        className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-all disabled:opacity-50"
                    >
                        {saving ? "Guardando..." : "✅ Guardar y Aprobar"}
                    </button>
                </div>
            </div>

            <textarea
                value={content}
                onChange={(e) => onContentChange(e.target.value)}
                disabled={disabled}
                className="flex-1 w-full bg-slate-950 p-8 text-lg font-serif leading-relaxed text-slate-300 focus:outline-none resize-none custom-scrollbar"
                placeholder="El contenido de la sección aparecerá aquí..."
            />
        </div>
    );
}
