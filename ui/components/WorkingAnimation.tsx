"use client";

export default function WorkingAnimation() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-900 to-slate-900 flex items-center justify-center p-4">
            <div className="text-center max-w-2xl">
                {/* Main Animation - DNA Helix / Processing */}
                <div className="mb-12 relative h-48 flex items-center justify-center">
                    {/* Central Brain/AI Icon */}
                    <div className="relative">
                        {/* Pulsing Core */}
                        <div className="absolute inset-0 bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full blur-xl opacity-50 animate-pulse"></div>
                        
                        {/* Rotating Rings */}
                        <div className="relative w-32 h-32">
                            <div className="absolute inset-0 border-4 border-cyan-500/30 rounded-full animate-spin-slow"></div>
                            <div className="absolute inset-2 border-4 border-blue-500/40 rounded-full animate-spin-reverse"></div>
                            <div className="absolute inset-4 border-4 border-indigo-500/50 rounded-full animate-spin-slow"></div>
                            
                            {/* Center Icon */}
                            <div className="absolute inset-0 flex items-center justify-center">
                                <svg className="w-16 h-16 text-cyan-400 animate-pulse" fill="currentColor" viewBox="0 0 24 24">
                                    <path d="M12 2L2 7v10c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-10-5zm0 18c-3.87-.96-7-5.47-7-10V8.3l7-3.5 7 3.5V10c0 4.53-3.13 9.04-7 10z"/>
                                    <path d="M10.5 14L8 11.5l1.41-1.41L10.5 11.17l3.59-3.58L15.5 9z"/>
                                </svg>
                            </div>
                        </div>
                    </div>

                    {/* Floating Particles */}
                    <div className="absolute inset-0 overflow-hidden pointer-events-none">
                        {[...Array(8)].map((_, i) => (
                            <div
                                key={i}
                                className="absolute w-2 h-2 bg-gradient-to-r from-cyan-400 to-blue-500 rounded-full animate-float"
                                style={{
                                    left: `${Math.random() * 100}%`,
                                    top: `${Math.random() * 100}%`,
                                    animationDelay: `${i * 0.3}s`,
                                    animationDuration: `${3 + Math.random() * 2}s`
                                }}
                            ></div>
                        ))}
                    </div>
                </div>

                {/* Status Message */}
                <div className="space-y-4">
                    <h1 className="text-5xl font-bold bg-gradient-to-r from-cyan-400 via-blue-500 to-indigo-600 bg-clip-text text-transparent animate-pulse">
                        SciMind Trabajando
                    </h1>
                    
                    <p className="text-2xl text-gray-300 font-light">
                        Generando revisión sistemática de literatura
                    </p>

                    <div className="mt-8 p-6 bg-white/5 backdrop-blur-sm rounded-2xl border border-white/10">
                        <p className="text-gray-400 mb-4">
                            🔬 Analizando papers académicos<br/>
                            🤖 Extrayendo información clave<br/>
                            📊 Sintetizando hallazgos<br/>
                            📝 Redactando reporte
                        </p>
                        
                        {/* Progress Bar */}
                        <div className="w-full h-2 bg-gray-700/50 rounded-full overflow-hidden">
                            <div className="h-full bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500 animate-progress"></div>
                        </div>
                    </div>

                    <p className="text-sm text-gray-500 mt-8">
                        Solo puede procesarse una revisión a la vez. Por favor espera...
                    </p>
                </div>

                {/* Animated Dots */}
                <div className="mt-12 flex justify-center gap-3">
                    {[...Array(5)].map((_, i) => (
                        <div
                            key={i}
                            className="w-3 h-3 bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full animate-bounce"
                            style={{ animationDelay: `${i * 0.15}s` }}
                        ></div>
                    ))}
                </div>
            </div>

            <style jsx>{`
                @keyframes spin-slow {
                    from { transform: rotate(0deg); }
                    to { transform: rotate(360deg); }
                }
                @keyframes spin-reverse {
                    from { transform: rotate(360deg); }
                    to { transform: rotate(0deg); }
                }
                @keyframes float {
                    0%, 100% { 
                        transform: translateY(0) translateX(0);
                        opacity: 0;
                    }
                    50% { 
                        opacity: 0.8;
                    }
                    100% {
                        transform: translateY(-100px) translateX(20px);
                        opacity: 0;
                    }
                }
                @keyframes progress {
                    0% { width: 0%; }
                    50% { width: 70%; }
                    100% { width: 100%; }
                }
                .animate-spin-slow {
                    animation: spin-slow 3s linear infinite;
                }
                .animate-spin-reverse {
                    animation: spin-reverse 4s linear infinite;
                }
                .animate-float {
                    animation: float 4s ease-in-out infinite;
                }
                .animate-progress {
                    animation: progress 3s ease-in-out infinite;
                }
            `}</style>
        </div>
    );
}
