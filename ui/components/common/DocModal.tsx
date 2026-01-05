"use client";

import React, { useEffect, useState } from "react";

interface DocModalProps {
    isOpen: boolean;
    onClose: () => void;
}

export default function DocModal({ isOpen, onClose }: DocModalProps) {
    const [mounted, setMounted] = useState(false);
    const [activeTab, setActiveTab] = useState<'workflow' | 'tips' | 'faq'>('workflow');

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
                className={`relative w-full max-w-5xl max-h-[90vh] bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-700/50 rounded-3xl shadow-2xl overflow-hidden transition-all duration-500 transform ${isOpen ? "translate-y-0 scale-100" : "translate-y-12 scale-95"
                    }`}
            >
                {/* Header */}
                <div className="sticky top-0 z-20 px-10 py-8 border-b border-slate-700/50 bg-slate-900/95 backdrop-blur-xl flex items-center justify-between">
                    <div className="flex items-center gap-6">
                        <div className="w-16 h-16 rounded-3xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
                            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5S19.832 5.477 21 6.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                            </svg>
                        </div>
                        <div>
                            <h2 className="text-4xl font-black text-white tracking-tight">Guía de SciMind</h2>
                            <p className="text-xl text-slate-300 mt-1">Tu manual para una SLR profesional</p>
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-4 hover:bg-white/10 rounded-2xl text-slate-300 hover:text-white transition-colors group"
                    >
                        <svg className="w-8 h-8 group-hover:rotate-90 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Tabs */}
                <div className="px-10 py-6 border-b border-slate-700/30 flex gap-4 bg-slate-900/50">
                    {[
                        { id: 'workflow', label: '📋 Flujo de Trabajo' },
                        { id: 'tips', label: '💡 Consejos Expertos' },
                        { id: 'faq', label: '❓ Preguntas Frecuentes' },
                    ].map((tab) => (
                        <button
                            key={tab.id}
                            onClick={() => setActiveTab(tab.id as typeof activeTab)}
                            className={`px-8 py-4 rounded-xl text-lg font-bold transition-all ${activeTab === tab.id
                                    ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/20 transform scale-105'
                                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                                }`}
                        >
                            {tab.label}
                        </button>
                    ))}
                </div>

                {/* Content with Modern Scroll */}
                <div className="overflow-y-auto p-10 max-h-[calc(90vh-220px)] scrollbar-thin scrollbar-track-slate-800 scrollbar-thumb-cyan-600/50 hover:scrollbar-thumb-cyan-500/80">
                    {activeTab === 'workflow' && <WorkflowContent />}
                    {activeTab === 'tips' && <TipsContent />}
                    {activeTab === 'faq' && <FAQContent />}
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
            content: "Ingresa el tema central de tu investigación. SciMind genera automáticamente preguntas de investigación usando modelos LLM. Puedes agregar autores y un título específico para tu revisión.",
            tip: "Tip: Un tema bien definido al inicio ahorra horas de filtrado después. Sé específico."
        },
        {
            num: "02",
            title: "Refina las Preguntas",
            content: "Usa el botón 'Mejorar con IA' para transformar tus preguntas iniciales en preguntas de investigación estructuradas siguiendo taxonomías académicas probadas (PICO/GQM).",
            tip: "Tip: Las preguntas estructuradas mejoran drásticamente la relevancia de los resultados."
        },
        {
            num: "03",
            title: "Establece Criterios",
            content: "Define criterios de inclusión (qué papers aceptas) y exclusión (qué papers rechazas). Esto garantiza el rigor metodológico exigido por el estándar PRISMA.",
            tip: "Tip: Define los criterios antes de ver los papers para evitar sesgos."
        },
        {
            num: "04",
            title: "Ejecuta la Búsqueda",
            content: "SciMind genera queries optimizados y consulta múltiples bases de datos (ArXiv, Semantic/Google Scholar). También puedes forzar la inclusión de papers específicos vía URL.",
            tip: "Tip: Si conoces un paper seminal, agrégalo manualmente para asegurar su presencia."
        },
        {
            num: "05",
            title: "Genera el Grafo",
            content: "El sistema descarga PDFs, aplica OCR, extrae entidades y construye un grafo de conocimiento. Este análisis profundo conecta hallazgos entre múltiples documentos.",
            tip: "Tip: Este proceso es intensivo. Aprovecha para tomar un café mientras SciMind lee por ti."
        },
        {
            num: "06",
            title: "Edita y Exporta",
            content: "Obtén un borrador en Markdown listo para editar. Usa el Live Editor para refinar el texto y exportarlo a PDF con formato académico y bibliografía.",
            tip: "Tip: SciMind hace el trabajo pesado, pero tu toque personal en la discusión es insustituible."
        }
    ];

    return (
        <div className="space-y-10">
            <p className="text-slate-200 text-2xl font-light leading-relaxed">
                SciMind automatiza tu <span className="text-cyan-400 font-bold">Revisión Sistemática de Literatura (SLR)</span> elevando el estándar de tu investigación.
            </p>
            <div className="grid grid-cols-1 gap-6">
                {steps.map((step) => (
                    <div key={step.num} className="p-8 bg-slate-800/50 border border-slate-700 rounded-3xl hover:border-cyan-500/50 hover:bg-slate-800 transition-all group">
                        <div className="flex items-start gap-8">
                            <span className="text-6xl font-black text-slate-700 group-hover:text-cyan-500/50 transition-colors">{step.num}</span>
                            <div className="flex-1 space-y-3">
                                <h4 className="text-white font-bold text-2xl group-hover:text-cyan-400 transition-colors">{step.title}</h4>
                                <p className="text-slate-300 text-xl leading-relaxed">{step.content}</p>
                                <div className="inline-flex items-center gap-3 px-4 py-2 mt-2 bg-cyan-900/30 border border-cyan-700/30 rounded-lg">
                                    <span className="text-xl">💡</span>
                                    <p className="text-cyan-200 text-lg font-medium">{step.tip}</p>
                                </div>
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
        { icon: "🎯", title: "Alcance Preciso", content: "Evita temas genéricos. 'IA en Salud' es vasto; 'Deep Learning para diagnóstico de Rayos X' es manejable y publicable." },
        { icon: "📅", title: "Ventana de Tiempo", content: "En tecnología, más de 5 años es arqueología. En ciencias básicas, 10-15 años muestra la evolución teórica." },
        { icon: "🔍", title: "Híbrido es Mejor", content: "Confía en la búsqueda automática, pero siempre valida incluyendo manualmente los 2-3 papers fundamentales de tu área." },
        { icon: "🚫", title: "Sin Sesgos", content: "Establece tus criterios de exclusión antes de empezar a leer. Esto blinda tu investigación contra el sesgo de confirmación." },
        { icon: "📊", title: "Diagrama PRISMA", content: "El flujo de filtrado es tan importante como el resultado. Incluye siempre los números del proceso en tu metodología." },
        { icon: "✍️", title: "Voz Propia", content: "La IA sintetiza, pero tú interpretas. Usa la sección de discusión para contrastar hallazgos con tu propia hipótesis." }
    ];

    return (
        <div className="space-y-8">
            <p className="text-slate-200 text-2xl font-light leading-relaxed mb-8">
                Secretos para elevar la calidad de tu paper y aumentar tus probabilidades de <span className="text-emerald-400 font-bold">publicación exitosa</span>.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {tips.map((tip, i) => (
                    <div key={i} className="p-8 bg-slate-800/50 border border-slate-700 rounded-3xl hover:border-emerald-500/40 hover:bg-slate-800/80 transition-all">
                        <div className="flex flex-col gap-4">
                            <span className="text-5xl mb-2">{tip.icon}</span>
                            <h4 className="text-white font-bold text-2xl">{tip.title}</h4>
                            <p className="text-slate-300 text-lg leading-relaxed">{tip.content}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

function FAQContent() {
    const faqs = [
        { q: "¿Por qué el análisis toma tiempo?", a: "No es una búsqueda simple. SciMind lee el PDF completo, entiende el contexto semántico y cruza referencias para generar conocimiento real." },
        { q: "¿Qué pasa si falla una descarga?", a: "El sistema es resiliente. Reintentará automáticamente con diferentes proxies y, si persiste el error, marcará el paper sin detener el resto del proceso." },
        { q: "¿El documento final es editable?", a: "Absolutamente. Obtienes un borrador vivo en Markdown. Puedes reescribir, reordenar y regenerar el PDF final tantas veces como necesites." },
        { q: "¿Qué bases de datos incluye?", a: "Nativamente ArXiv y Semantic Scholar. Google Scholar se usa para complementar metadatos. La función de URL personalizada abre la puerta a cualquier repositorio." },
        { q: "¿Es reproducible mi estudio?", a: "Sí. SciMind guarda un registro auditoriable de todos los criterios, queries y fechas de acceso, cumpliendo con los estándares de reproducibilidad científica." },
        { q: "¿Funciona offline?", a: "La fase de búsqueda y análisis requiere nube. Una vez generado el grafo y el borrador, puedes trabajar en la edición y exportación sin conexión." }
    ];

    return (
        <div className="space-y-6">
            {faqs.map((faq, i) => (
                <div key={i} className="p-8 bg-slate-800/50 border border-slate-700 rounded-3xl">
                    <h4 className="text-white font-bold text-xl mb-4 flex items-start gap-3">
                        <span className="text-cyan-400 text-2xl">Q:</span>
                        {faq.q}
                    </h4>
                    <p className="text-slate-300 text-lg leading-relaxed pl-9 border-l-2 border-slate-600">
                        <span className="text-emerald-400 font-bold">R:</span> {faq.a}
                    </p>
                </div>
            ))}
        </div>
    );
}
