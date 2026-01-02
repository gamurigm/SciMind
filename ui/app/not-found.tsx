"use client";

import Link from "next/link";

export default function NotFound() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
            <div className="text-center">
                {/* Animated Icon */}
                <div className="mb-8 relative">
                    <div className="w-32 h-32 mx-auto relative">
                        {/* Orbiting circles animation */}
                        <div className="absolute inset-0 border-4 border-purple-500/30 rounded-full animate-ping"></div>
                        <div className="absolute inset-2 border-4 border-blue-500/40 rounded-full animate-pulse"></div>
                        <div className="absolute inset-4 bg-gradient-to-br from-purple-600 to-blue-600 rounded-full flex items-center justify-center shadow-2xl">
                            <span className="text-5xl font-bold text-white">404</span>
                        </div>
                    </div>
                </div>

                {/* Message */}
                <h1 className="text-4xl md:text-6xl font-bold text-white mb-4">
                    Sesión No Encontrada
                </h1>
                <p className="text-xl text-gray-300 mb-8 max-w-md mx-auto">
                    La revisión sistemática que buscas no existe o ha sido eliminada.
                </p>

                {/* Action Button */}
                <Link 
                    href="/"
                    className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-600 to-blue-600 text-white px-8 py-4 rounded-full font-semibold text-lg hover:shadow-2xl hover:scale-105 transition-all duration-300"
                >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                    </svg>
                    Volver al Inicio
                </Link>

                {/* Decorative Elements */}
                <div className="mt-16 flex justify-center gap-4">
                    <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
            </div>
        </div>
    );
}
