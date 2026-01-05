"use client";

import React, { useRef, useState, useEffect } from 'react';
import Link from 'next/link';
import { useDraggable } from '@/hooks/useDraggable';
import DocModal from './common/DocModal';

export default function GlassDock() {
    const dockRef = useRef<HTMLDivElement>(null);
    // Initial position centered vertically on left edge
    const [initialPos, setInitialPos] = useState({ x: 24, y: 300 });

    useEffect(() => {
        setInitialPos({ x: 24, y: window.innerHeight / 2 - 150 });
    }, []);

    const { position, onMouseDown, isDragging } = useDraggable(dockRef, initialPos);
    const [isCollapsed, setIsCollapsed] = useState(false);
    const [isDocOpen, setIsDocOpen] = useState(false);

    const menuItems = [
        { icon: <DocumentIcon />, label: "Mis SLRs", href: "/slrs" },
        { icon: <LibraryIcon />, label: "Biblioteca PDF", href: "/library/papers" },
        { icon: <ReportIcon />, label: "Reportes Generados", href: "/library/reports" },
        { icon: <HelpIcon />, label: "Guía de Uso", onClick: () => setIsDocOpen(true) },
        { icon: <SettingsIcon />, label: "Configuración", href: "/settings" },
    ];

    return (
        <>
            <div
                ref={dockRef}
                onMouseDown={isCollapsed ? undefined : onMouseDown}
                onClick={() => isCollapsed && setIsCollapsed(false)}
                style={isCollapsed ? {} : {
                    transform: `translate(${position.x}px, ${position.y}px)`,
                    cursor: isDragging ? 'grabbing' : 'grab'
                }}
                className={`fixed z-[100] group transition-all duration-500 ease-[cubic-bezier(0.23,1,0.32,1)] ${isCollapsed
                    ? 'top-[3.25rem] left-10 w-2.5 h-2.5 rounded-full bg-cyan-400 shadow-[0_0_20px_4px_rgba(34,211,238,0.8)] hover:scale-[2.5] hover:bg-white hover:shadow-[0_0_30px_6px_rgba(34,211,238,1)] cursor-pointer'
                    : 'flex flex-col items-center gap-3 p-3 bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-2xl shadow-[0_8px_32px_rgba(0,0,0,0.5)] w-16'
                    }`}
            >
                {/* Collapse/Expand Toggle - Only visible when expanded */}
                {!isCollapsed && (
                    <button
                        onClick={(e) => {
                            e.stopPropagation();
                            setIsCollapsed(true);
                        }}
                        onMouseDown={(e) => e.stopPropagation()}
                        className="p-1.5 rounded-full text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
                        title="Minimizar menú"
                    >
                        <MinimizeIcon />
                    </button>
                )}

                {/* Menu Items */}
                {!isCollapsed && (
                    <>
                        <div className="w-8 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent my-1" />

                        {menuItems.map((item, index) => (
                            item.href ? (
                                <Link
                                    key={index}
                                    href={item.href}
                                    className="relative p-3 rounded-xl hover:bg-white/10 text-slate-400 hover:text-cyan-400 transition-all group/item hover:scale-110"
                                    onMouseDown={(e) => e.stopPropagation()}
                                >
                                    {item.icon}
                                    <DocTooltip label={item.label} />
                                </Link>
                            ) : (
                                <button
                                    key={index}
                                    onClick={item.onClick}
                                    className="relative p-3 rounded-xl hover:bg-white/10 text-slate-400 hover:text-cyan-400 transition-all group/item hover:scale-110 cursor-pointer"
                                    onMouseDown={(e) => e.stopPropagation()}
                                >
                                    {item.icon}
                                    <DocTooltip label={item.label} />
                                </button>
                            )
                        ))}
                    </>
                )}
            </div>

            <DocModal isOpen={isDocOpen} onClose={() => setIsDocOpen(false)} />
        </>
    );
}

function DocTooltip({ label }: { label: string }) {
    return (
        <div className="absolute left-full top-1/2 -translate-y-1/2 ml-4 px-3 py-1.5 bg-slate-900 backdrop-blur border border-white/10 rounded-lg text-xs font-medium text-white opacity-0 group-hover/item:opacity-100 transition-opacity whitespace-nowrap pointer-events-none z-[101]">
            {label}
            <div className="absolute right-full top-1/2 -translate-y-1/2 -mr-px border-4 border-transparent border-r-slate-900" />
        </div>
    );
}

// Icons
const MinimizeIcon = () => (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 12H6" /></svg>
);
// Removed MenuIcon and HomeIcon as they are no longer used or replaced
const DocumentIcon = () => (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" /></svg>
);
const LibraryIcon = () => (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2" /></svg>
);
const ReportIcon = () => (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
);
const HelpIcon = () => (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
);
const SettingsIcon = () => (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>
);
