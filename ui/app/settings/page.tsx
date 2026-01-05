"use client";

import React from 'react';
import Link from 'next/link';

export default function SettingsPage() {
    return (
        <div className="min-h-screen p-8 pt-32">
            <div className="max-w-3xl mx-auto">
                {/* Header */}
                <div className="mb-10">
                    <Link href="/" className="text-cyan-400 hover:text-cyan-300 text-sm font-medium mb-4 inline-flex items-center gap-2 transition-colors">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" /></svg>
                        Volver al Inicio
                    </Link>
                    <h1 className="text-4xl font-black text-white mt-4">
                        Configuración
                    </h1>
                    <p className="text-slate-400 mt-2">Personaliza el comportamiento de SciMind.</p>
                </div>

                {/* Settings Sections */}
                <div className="space-y-6">
                    {/* API Configuration */}
                    <div className="p-6 glass rounded-2xl">
                        <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                            <svg className="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>
                            Conexión API
                        </h3>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-300 mb-2">URL del Backend</label>
                                <input
                                    type="text"
                                    defaultValue="http://localhost:8000"
                                    className="w-full px-4 py-3 rounded-xl"
                                    disabled
                                />
                                <p className="text-xs text-slate-500 mt-1">Configurado en variables de entorno</p>
                            </div>
                        </div>
                    </div>

                    {/* Search Preferences */}
                    <div className="p-6 glass rounded-2xl">
                        <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                            <svg className="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
                            Preferencias de Búsqueda
                        </h3>
                        <div className="space-y-4">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-white font-medium">ArXiv</p>
                                    <p className="text-xs text-slate-500">Preprints científicos</p>
                                </div>
                                <div className="w-12 h-6 bg-cyan-500 rounded-full relative cursor-pointer">
                                    <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full" />
                                </div>
                            </div>
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-white font-medium">Semantic Scholar</p>
                                    <p className="text-xs text-slate-500">Base con métricas de citación</p>
                                </div>
                                <div className="w-12 h-6 bg-cyan-500 rounded-full relative cursor-pointer">
                                    <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full" />
                                </div>
                            </div>
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-white font-medium">Google Scholar</p>
                                    <p className="text-xs text-slate-500">Cobertura amplia</p>
                                </div>
                                <div className="w-12 h-6 bg-cyan-500 rounded-full relative cursor-pointer">
                                    <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full" />
                                </div>
                            </div>
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-white font-medium">Scopus</p>
                                    <p className="text-xs text-slate-500">Base de datos bibliográfica de alto impacto</p>
                                </div>
                                <div className="w-12 h-6 bg-cyan-500 rounded-full relative cursor-pointer">
                                    <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full" />
                                </div>
                            </div>
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-white font-medium">Búsqueda Personalizada</p>
                                    <p className="text-xs text-slate-500">Crawling avanzado con Scraper Supremo</p>
                                </div>
                                <div className="w-12 h-6 bg-slate-700 rounded-full relative cursor-pointer">
                                    <div className="absolute left-1 top-1 w-4 h-4 bg-white/50 rounded-full" />
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* About */}
                    <div className="p-6 glass rounded-2xl">
                        <h3 className="text-lg font-bold text-white mb-4">Acerca de SciMind</h3>
                        <div className="space-y-2 text-sm text-slate-400">
                            <p><span className="text-slate-300">Versión:</span> 3.1.0</p>
                            <p><span className="text-slate-300">Stack:</span> Next.js 15 + FastAPI + Neo4j + PostgreSQL + PydanticAI</p>
                            <p><span className="text-slate-300">Modelos LLM:</span> NVIDIA NIM (Llama 3.3 70B)</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
