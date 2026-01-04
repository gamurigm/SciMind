"use client";

import React from "react";
import Link from "next/link";
import StepIndicator from "./StepIndicator";

interface NavbarProps {
    currentStep: number;
}

export default function Navbar({ currentStep }: NavbarProps) {
    return (
        <header className="border-b border-white/10 backdrop-blur-md bg-slate-900/60 sticky top-0 z-[50]">
            <div className="max-w-7xl mx-auto px-6 py-4">
                <div className="flex items-center justify-between">
                    <Link href="/" className="flex items-center gap-3 hover:opacity-80 transition-opacity cursor-pointer">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center">
                            <span className="text-xl font-bold text-white">S</span>
                        </div>
                        <div>
                            <h1 className="text-xl font-bold text-white">SciMind</h1>
                            <p className="text-xs text-slate-400">Systematic Literature Review</p>
                        </div>
                    </Link>

                    <StepIndicator currentStep={currentStep} />
                </div>
            </div>
        </header>
    );
}
