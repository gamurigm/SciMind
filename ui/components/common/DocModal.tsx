"use client";

import React, { useEffect, useState } from "react";

interface DocModalProps {
    isOpen: boolean;
    onClose: () => void;
}

export default function DocModal({ isOpen, onClose }: DocModalProps) {
    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        if (isOpen) {
            setMounted(true);
            document.body.style.overflow = "hidden";
        } else {
            const timer = setTimeout(() => setMounted(false), 300);
            document.body.style.overflow = "unset";
            return () => clearTimeout(timer);
        }
    }, [isOpen]);

    if (!mounted) return null;

    return (
        <div
            className={`fixed inset-0 z-[10000] flex items-center justify-center p-6 transition-all duration-300 ${isOpen ? "opacity-100" : "opacity-0 pointer-events-none"
                }`}
        >
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/80 backdrop-blur-md"
                onClick={onClose}
            />

            {/* Modal Container */}
            <div
                className={`relative w-full max-w-5xl max-h-[85vh] bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-700/50 rounded-3xl shadow-2xl overflow-hidden transition-all duration-500 transform ${isOpen ? "translate-y-0 scale-100" : "translate-y-12 scale-95"
                    }`}
            >
                {/* Header */}
                <div className="sticky top-0 z-20 px-10 py-6 border-b border-slate-700/50 bg-slate-900/95 backdrop-blur-xl flex items-center justify-between shadow-md">
                    <div className="flex items-center gap-5">
                        <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
                            <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5S19.832 5.477 21 6.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                            </svg>
                        </div>
                        <div>
                            <h2 className="text-4xl font-black text-white tracking-tight">Guía de SciMind</h2>
                            <p className="text-xl text-slate-400 mt-1">Manual integral de uso</p>
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-3 hover:bg-white/10 rounded-xl text-slate-300 hover:text-white transition-colors group"
                    >
                        <svg className="w-7 h-7 group-hover:rotate-90 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Content with Modern Scroll */}
                <div className="overflow-y-auto px-10 pt-8 pb-20 max-h-[calc(85vh-100px)] scrollbar-thin scrollbar-track-slate-800 scrollbar-thumb-cyan-600/50 hover:scrollbar-thumb-cyan-500/80 space-y-16">

                    {/* Section 1: Workflow */}
                    <section>
                        <h3 className="text-2xl font-bold text-white mb-6 border-l-4 border-cyan-500 pl-3">📋 Flujo de Trabajo</h3>
                        <WorkflowContent />
                    </section>

                    {/* Section 2: Tips */}
                    <section>
                        <h3 className="text-2xl font-bold text-white mb-6 border-l-4 border-emerald-500 pl-3">💡 Consejos Expertos</h3>
                        <TipsContent />
                    </section>

                    {/* Section 3: FAQ */}
                    <section>
                        <h3 className="text-2xl font-bold text-white mb-6 border-l-4 border-indigo-500 pl-3">❓ Preguntas Frecuentes</h3>
                        <FAQContent />
                    </section>
                </div>
            </div>
        </div>
    );
}

function WorkflowContent() {
    const steps = [
        {
            num: "01",
            title: "Define tu Protocolo",
            content: "Ingresa el tema y SciMind generará preguntas automáticamente.",
            tip: "Sé específico con tu tema inicial."
        },
        {
            num: "02",
            title: "Refina Preguntas",
            content: "Mejora tus preguntas con IA usando taxonomías PICO/GQM.",
            tip: "Preguntas claras = mejores papers."
        },
        {
            num: "03",
            title: "Criterios",
            content: "Establece inclusiones y exclusiones para rigor PRISMA.",
            tip: "Evita sesgos definiendo esto antes."
        },
        {
            num: "04",
            title: "Búsqueda",
            content: "Queries automáticos en múltiples bases de datos académicas.",
            tip: "Agrega URLs manuales si es necesario."
        },
        {
            num: "05",
            title: "Grafo",
            content: "Descarga, OCR y análisis profundo de relaciones entre papers.",
            tip: "Toma un café, esto es intensivo."
        },
        {
            num: "06",
            title: "Edición",
            content: "Obtén un borrador Markdown, edita y exporta a PDF.",
            tip: "Tu toque personal es clave en la discusión."
        }
    ];

    return (
        <div className="space-y-6">
            <p className="text-slate-300 text-xl font-light leading-relaxed">
                Automatiza tu SLR elevando el estándar de tu investigación.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {steps.map((step) => (
                    <div key={step.num} className="p-5 bg-slate-800/80 border border-white/10 rounded-2xl hover:border-cyan-500/50 transition-all group shadow-md hover:bg-slate-800">
                        <div className="flex items-start gap-4">
                            <span className="text-5xl font-black text-white/10 group-hover:text-cyan-400 transition-colors">{step.num}</span>
                            <div className="flex-1 space-y-1">
                                <h4 className="text-white font-bold text-xl group-hover:text-cyan-400 transition-colors">{step.title}</h4>
                                <p className="text-slate-300 text-lg leading-snug">{step.content}</p>
                                <p className="text-cyan-400/80 text-sm mt-2 italic">Tip: {step.tip}</p>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

function TipsContent() {
    const tips = [
        { icon: "🎯", title: "Alcance Preciso", content: "Evita temas genéricos." },
        { icon: "📅", title: "Ventana de Tiempo", content: "5-10 años es ideal." },
        { icon: "🔍", title: "Híbrido es Mejor", content: "Valida con papers manuales." },
        { icon: "🚫", title: "Sin Sesgos", content: "Define exclusiones antes." },
        { icon: "📊", title: "Diagrama PRISMA", content: "Incluye los números del flujo." },
        { icon: "✍️", title: "Voz Propia", content: "Interpreta, no solo resumas." }
    ];

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {tips.map((tip, i) => (
                <div key={i} className="p-5 bg-slate-800/80 border border-white/10 rounded-2xl hover:border-emerald-500/40 transition-all shadow-md">
                    <div className="flex flex-col gap-3">
                        <span className="text-4xl">{tip.icon}</span>
                        <h4 className="text-white font-bold text-lg">{tip.title}</h4>
                        <p className="text-slate-300 text-base leading-relaxed">{tip.content}</p>
                    </div>
                </div>
            ))}
        </div>
    );
}

function FAQContent() {
    const faqs = [
        { q: "¿Por qué tarda?", a: "Descarga y lee PDFs completos." },
        { q: "¿Fallas de descarga?", a: "El sistema reintenta y continúa." },
        { q: "¿Es editable?", a: "Sí, es Markdown vivo." },
        { q: "¿Bases de datos?", a: "ArXiv, Semantic, Google Scholar." }
    ];

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {faqs.map((faq, i) => (
                <div key={i} className="p-5 bg-slate-800/50 border border-slate-700 rounded-2xl hover:bg-slate-800 transition-colors">
                    <h4 className="text-white font-bold text-lg mb-2 flex items-center gap-2">
                        <span className="text-cyan-400">Q:</span>
                        {faq.q}
                    </h4>
                    <p className="text-slate-300 text-base leading-relaxed border-l-2 border-emerald-500/50 pl-3">
                        {faq.a}
                    </p>
                </div>
            ))}
        </div>
    );
}
