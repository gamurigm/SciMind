"use client";

import React from "react";

interface StepIndicatorProps {
    currentStep: number;
}

const steps = ["Protocolo", "Preguntas", "Criterios", "Búsqueda", "Filtrado"];

export default function StepIndicator({ currentStep }: StepIndicatorProps) {
    return (
        <div className="flex items-center gap-2">
            {steps.map((label, i) => (
                <React.Fragment key={i}>
                    <div className="flex items-center gap-2">
                        <div
                            className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-all ${i + 1 <= currentStep ? "bg-gradient-to-r from-blue-500 to-cyan-500 text-white shadow-lg shadow-cyan-500/20" : "bg-white/10 text-white/50"
                                }`}
                        >
                            {i + 1}
                        </div>
                        {/* Optional: Add label here if needed for larger screens */}
                    </div>
                    {i < steps.length - 1 && <div className="w-8 h-0.5 bg-white/10" />}
                </React.Fragment>
            ))}
        </div>
    );
}
