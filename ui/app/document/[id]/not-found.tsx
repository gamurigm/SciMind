"use client";

import Link from "next/link";

export default function DocumentNotFound() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
            <div className="text-center max-w-xl">
                {/* Animated Icon */}
                <div className="mb-8 relative">
                    <div className="w-40 h-40 mx-auto relative">
                        {/* Broken document icon animation */}
                        <div className="absolute inset-0 flex items-center justify-center">
                            <div className="relative">
                                {/* Document outline with tear animation */}
                                <svg className="w-32 h-32 text-purple-500/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                                
                                {/* Animated X mark */}
                                <div className="absolute inset-0 flex items-center justify-center">
                                    <div className="relative w-16 h-16 bg-red-500/20 rounded-full flex items-center justify-center animate-pulse">
                                        <svg className="w-10 h-10 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M6 18L18 6M6 6l12 12" />
                                        </svg>
                                    </div>
                                </div>
                            </div>
                        </div>
                        
                        {/* Orbiting particles */}
                        <div className="absolute inset-0">
                            {[...Array(4)].map((_, i) => (
                                <div
                                    key={i}
                                    className="absolute w-2 h-2 bg-purple-400 rounded-full animate-orbit"
                                    style={{
                                        top: '50%',
                                        left: '50%',
                                        animationDelay: `${i * 0.25}s`,
                                        animationDuration: '2s'
                                    }}
                                ></div>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Message */}
                <h1 className="text-5xl font-bold text-white mb-4">
                    Sesión No Encontrada
                </h1>
                <p className="text-xl text-gray-300 mb-6">
                    El ID de sesión no existe en el sistema o la revisión fue eliminada.
                </p>

                {/* Info Box */}
                <div className="mb-8 p-6 bg-white/5 backdrop-blur-sm rounded-2xl border border-white/10 text-left">
                    <h3 className="text-lg font-semibold text-purple-400 mb-3">Posibles razones:</h3>
                    <ul className="space-y-2 text-gray-400">
                        <li className="flex items-start gap-2">
                            <span className="text-purple-400 mt-1">•</span>
                            <span>El ID de sesión es incorrecto o ha sido modificado</span>
                        </li>
                        <li className="flex items-start gap-2">
                            <span className="text-purple-400 mt-1">•</span>
                            <span>La revisión sistemática fue eliminada del servidor</span>
                        </li>
                        <li className="flex items-start gap-2">
                            <span className="text-purple-400 mt-1">•</span>
                            <span>Aún no se ha generado ninguna revisión con este ID</span>
                        </li>
                    </ul>
                </div>

                {/* Action Buttons */}
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                    <Link 
                        href="/"
                        className="inline-flex items-center justify-center gap-2 bg-gradient-to-r from-purple-600 to-blue-600 text-white px-6 py-3 rounded-full font-semibold hover:shadow-2xl hover:scale-105 transition-all duration-300"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
                        </svg>
                        Ir al Dashboard
                    </Link>
                    
                    <Link 
                        href="/explore"
                        className="inline-flex items-center justify-center gap-2 bg-white/10 hover:bg-white/20 text-white px-6 py-3 rounded-full font-semibold backdrop-blur-sm border border-white/20 hover:border-white/40 transition-all duration-300"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                        </svg>
                        Explorar Sesiones
                    </Link>
                </div>
            </div>

            <style jsx>{`
                @keyframes orbit {
                    0% {
                        transform: translate(-50%, -50%) rotate(0deg) translateX(80px) rotate(0deg);
                        opacity: 0;
                    }
                    50% {
                        opacity: 1;
                    }
                    100% {
                        transform: translate(-50%, -50%) rotate(360deg) translateX(80px) rotate(-360deg);
                        opacity: 0;
                    }
                }
                .animate-orbit {
                    animation: orbit 2s ease-in-out infinite;
                }
            `}</style>
        </div>
    );
}
