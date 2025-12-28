"use client";

import { useState } from "react";

interface ResearchQuestion {
  id: string;
  question: string;
  question_type: "primary" | "secondary";
}

interface Criterion {
  id: string;
  description: string;
  is_active: boolean;
}

interface Protocol {
  research_topic: string;
  research_title: string;
  research_questions: ResearchQuestion[];
  criteria: {
    inclusion: Criterion[];
    exclusion: Criterion[];
  };
}

const currentYear = new Date().getFullYear();
const startYear = currentYear - 5;

export default function Home() {
  const [step, setStep] = useState(1);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [protocol, setProtocol] = useState<Protocol | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Form state
  const [topic, setTopic] = useState("");
  const [title, setTitle] = useState("");
  const [questions, setQuestions] = useState<string[]>([""]);

  // Criteria state
  const [inclusion, setInclusion] = useState<string[]>([`Artículos publicados en los últimos 5 años (${startYear}-${currentYear})`, "Trabajos académicos de fuentes primarias"]);
  const [exclusion, setExclusion] = useState<string[]>([`Artículos previos a ${startYear}`, "Literatura gris o no académica"]);

  // Search state
  const [sourceQueries, setSourceQueries] = useState<any[]>([]);
  const [papers, setPapers] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isGeneratingGraph, setIsGeneratingGraph] = useState(false);
  const [graphStatus, setGraphStatus] = useState<string | null>(null);
  const [synthesis, setSynthesis] = useState<string | null>(null);
  const [comparison, setComparison] = useState<any | null>(null);
  const [isComparing, setIsComparing] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const API_BASE = "http://localhost:8000";

  // Create protocol
  const handleCreateProtocol = async () => {
    if (!topic.trim()) {
      setError("Por favor ingresa un tema de investigación");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE}/api/protocol`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          research_topic: topic,
          research_title: title || `SLR: ${topic}`,
          initial_questions: questions.filter((q) => q.trim()),
          date_range: [startYear, currentYear],
        }),
      });

      if (!response.ok) throw new Error("Error al crear protocolo");

      const data = await response.json();
      setSessionId(data.session_id);
      setProtocol(data.protocol);
      setStep(2);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  // Add/remove questions
  const addQuestion = () => setQuestions([...questions, ""]);
  const removeQuestion = (index: number) => {
    if (questions.length > 1) {
      setQuestions(questions.filter((_, i) => i !== index));
    }
  };
  const updateQuestion = (index: number, value: string) => {
    const newQuestions = [...questions];
    newQuestions[index] = value;
    setQuestions(newQuestions);
  };

  // Criteria handlers
  const addInclusion = () => setInclusion([...inclusion, ""]);
  const addExclusion = () => setExclusion([...exclusion, ""]);
  const updateCriterion = (type: 'in' | 'ex', index: number, value: string) => {
    if (type === 'in') {
      const next = [...inclusion];
      next[index] = value;
      setInclusion(next);
    } else {
      const next = [...exclusion];
      next[index] = value;
      setExclusion(next);
    }
  };

  const handleSaveCriteria = async () => {
    if (!sessionId) return;
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/protocol/${sessionId}/criteria`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          inclusion: inclusion.filter(c => c.trim()).map((c, i) => ({ id: `IC${i + 1}`, description: c })),
          exclusion: exclusion.filter(c => c.trim()).map((c, i) => ({ id: `EC${i + 1}`, description: c })),
        })
      });
      if (!response.ok) throw new Error("Error al guardar criterios");
      setStep(4);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  // Search handlers
  const handleGenerateQueries = async () => {
    if (!sessionId) return;
    setLoading(true);
    setStatusMessage("Generando términos y consultas optimizadas...");
    try {
      const response = await fetch(`${API_BASE}/api/generate-search-query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId })
      });
      if (!response.ok) throw new Error("Error al generar queries");
      const data = await response.json();
      setSourceQueries(data.queries);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
      setStatusMessage(null);
    }
  };

  const handleExecuteSearch = async () => {
    if (!sessionId) return;
    setIsSearching(true);
    setStatusMessage("Buscando artículos en múltiples fuentes (ArXiv, Scholar, Semantic)...");
    try {
      const response = await fetch(`${API_BASE}/api/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          sources: ["google_scholar", "arxiv", "semantic_scholar"],
          max_results_per_source: 20
        })
      });
      if (!response.ok) throw new Error("Error en la búsqueda");
      const data = await response.json();
      setPapers(data.papers);
      setStep(5);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsSearching(false);
      setStatusMessage(null);
    }
  };

  const handleCompareSearch = async () => {
    if (!sessionId) return;
    setIsComparing(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/api/compare-search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          sources: ["google_scholar", "arxiv"],
          max_results: 5
        })
      });
      if (!response.ok) throw new Error("Error al comparar búsquedas");
      const data = await response.json();
      setComparison(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsComparing(false);
    }
  };

  const handleGenerateGraph = async () => {
    if (!sessionId) return;
    setIsGeneratingGraph(true);
    setError(null);
    setStatusMessage("Iniciando generación de Grafo de Conocimiento (Screener -> Parser -> Graphiti)...");
    try {
      const response = await fetch(`${API_BASE}/api/generate-graph`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId })
      });
      if (!response.ok) throw new Error("Error al generar el grafo");
      const data = await response.json();
      setGraphStatus(data.status);
      setSynthesis(data.result_synthesis); // Save the report!
      setStep(6);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsGeneratingGraph(false);
      setStatusMessage(null);
    }
  };

  // Improve questions with AI
  const handleImproveQuestions = async () => {
    if (!sessionId) {
      setError("No hay sesión activa");
      return;
    }

    const validQuestions = questions.filter((q) => q.trim());
    if (validQuestions.length === 0) {
      setError("No hay preguntas para mejorar");
      return;
    }

    setLoading(true);
    setError(null);
    console.log("Calling improve-questions with:", { sessionId, questions: validQuestions });

    try {
      const response = await fetch(`${API_BASE}/api/improve-questions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          questions: validQuestions,
        }),
      });

      console.log("Response status:", response.status);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        console.error("Error response:", errorData);
        throw new Error(errorData.detail || `Error ${response.status}`);
      }

      const data = await response.json();
      console.log("Success response:", data);

      // Update questions with improved versions
      if (data.improved_questions && data.improved_questions.length > 0) {
        const improved = data.improved_questions.map(
          (q: { improved: string }) => q.improved
        );
        setQuestions(improved);
      }
    } catch (err) {
      console.error("Error:", err);
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      {/* Header */}
      <header className="border-b border-white/10 backdrop-blur-sm bg-white/5">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center">
                <span className="text-xl font-bold text-white">S</span>
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">SciMind</h1>
                <p className="text-xs text-slate-400">
                  Systematic Literature Review
                </p>
              </div>
            </div>

            {/* Progress Steps */}
            <div className="flex items-center gap-2">
              {[
                "Protocolo",
                "Preguntas",
                "Criterios",
                "Búsqueda",
                "Filtrado",
              ].map((label, i) => (
                <div key={i} className="flex items-center gap-2">
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-all ${i + 1 <= step
                      ? "bg-blue-500 text-white"
                      : "bg-white/10 text-white/50"
                      }`}
                  >
                    {i + 1}
                  </div>
                  {i < 4 && <div className="w-8 h-0.5 bg-white/10" />}
                </div>
              ))}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-6 py-12">
        {/* Step 1: Define Research Topic */}
        {step === 1 && (
          <div className="space-y-8 animate-fadeIn">
            <div className="text-center space-y-4">
              <h2 className="text-3xl font-bold text-white">
                Define tu Protocolo SLR
              </h2>
              <p className="text-slate-400 max-w-2xl mx-auto">
                Ingresa el tema de investigación y las preguntas iniciales. El
                sistema te ayudará a refinar y estructurar tu revisión
                sistemática.
              </p>
            </div>

            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
              {/* Research Topic */}
              <div className="space-y-2">
                <label className="block text-sm font-medium text-slate-300">
                  Tema de Investigación *
                </label>
                <input
                  type="text"
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="Ej: Aplicación de Machine Learning en Ciberseguridad"
                  className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 transition-all"
                />
              </div>

              {/* Title (optional) */}
              <div className="space-y-2">
                <label className="block text-sm font-medium text-slate-300">
                  Título de la SLR (opcional)
                </label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Se generará automáticamente si se deja vacío"
                  className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 transition-all"
                />
              </div>

              {/* Research Questions */}
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <label className="block text-sm font-medium text-slate-300">
                    Preguntas de Investigación
                  </label>
                  <button
                    onClick={addQuestion}
                    className="text-sm text-blue-400 hover:text-blue-300 transition-colors"
                  >
                    + Agregar pregunta
                  </button>
                </div>

                {questions.map((q, i) => (
                  <div key={i} className="flex gap-2">
                    <div className="flex-1 relative">
                      <span className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">
                        RQ{i + 1}:
                      </span>
                      <input
                        type="text"
                        value={q}
                        onChange={(e) => updateQuestion(i, e.target.value)}
                        placeholder="Escribe tu pregunta de investigación..."
                        className="w-full pl-14 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 transition-all"
                      />
                    </div>
                    {questions.length > 1 && (
                      <button
                        onClick={() => removeQuestion(i)}
                        className="px-3 py-3 text-red-400 hover:bg-red-500/10 rounded-xl transition-colors"
                      >
                        ×
                      </button>
                    )}
                  </div>
                ))}

                <p className="text-xs text-slate-500">
                  💡 Tip: Puedes mejorar tus preguntas con IA en el siguiente
                  paso
                </p>
              </div>

              {/* Error */}
              {error && (
                <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">
                  {error}
                </div>
              )}

              {/* Submit */}
              <button
                onClick={handleCreateProtocol}
                disabled={loading || !topic.trim()}
                className="w-full py-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-medium rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    Creando protocolo...
                  </>
                ) : (
                  "Crear Protocolo →"
                )}
              </button>
            </div>
          </div>
        )
        }

        {/* Step 2: Improve Questions */}
        {
          step === 2 && protocol && (
            <div className="space-y-8 animate-fadeIn">
              <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">
                  Mejora tus Preguntas
                </h2>
                <p className="text-slate-400 max-w-2xl mx-auto">
                  Session: <code className="text-blue-400">{sessionId}</code>
                </p>
              </div>

              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <label className="block text-sm font-medium text-slate-300">
                      Tus Preguntas de Investigación
                    </label>
                    <button
                      onClick={handleImproveQuestions}
                      disabled={loading}
                      className="px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white text-sm rounded-lg hover:from-purple-600 hover:to-pink-600 transition-all disabled:opacity-50 flex items-center gap-2"
                    >
                      {loading ? (
                        <>
                          <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                          Mejorando...
                        </>
                      ) : (
                        "✨ Mejorar con IA"
                      )}
                    </button>
                  </div>

                  {questions.map((q, i) => (
                    <div key={i} className="flex gap-2">
                      <div className="flex-1 relative">
                        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">
                          RQ{i + 1}:
                        </span>
                        <input
                          type="text"
                          value={q}
                          onChange={(e) => updateQuestion(i, e.target.value)}
                          className="w-full pl-14 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all"
                        />
                      </div>
                      <button
                        onClick={addQuestion}
                        className="px-3 py-3 text-blue-400 hover:bg-blue-500/10 rounded-xl transition-colors"
                      >
                        +
                      </button>
                    </div>
                  ))}
                </div>

                {error && (
                  <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">
                    {error}
                  </div>
                )}

                <div className="flex gap-4">
                  <button
                    onClick={() => setStep(1)}
                    className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl transition-all"
                  >
                    ← Volver
                  </button>
                  <button
                    onClick={() => setStep(3)}
                    className="flex-1 py-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-medium rounded-xl transition-all"
                  >
                    Continuar a Criterios →
                  </button>
                </div>
              </div>
            </div>
          )
        }

        {/* Step 3: Criteria */}
        {
          step === 3 && (
            <div className="space-y-8 animate-fadeIn">
              <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Criterios de Elegibilidad</h2>
                <p className="text-slate-400">Define qué artículos serán incluidos o excluidos de tu revisión.</p>
              </div>

              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-8">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  {/* Inclusion */}
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-emerald-400 font-semibold border-l-4 border-emerald-400 pl-3">Inclusión</h3>
                      <button onClick={addInclusion} className="text-xs text-emerald-400 hover:underline">+ Agregar</button>
                    </div>
                    {inclusion.map((c, i) => (
                      <input
                        key={i}
                        value={c}
                        onChange={(e) => updateCriterion('in', i, e.target.value)}
                        placeholder={`Criterio de inclusión ${i + 1}`}
                        className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white text-sm focus:ring-1 focus:ring-emerald-500/50 outline-none"
                      />
                    ))}
                  </div>

                  {/* Exclusion */}
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-red-400 font-semibold border-l-4 border-red-400 pl-3">Exclusión</h3>
                      <button onClick={addExclusion} className="text-xs text-red-400 hover:underline">+ Agregar</button>
                    </div>
                    {exclusion.map((c, i) => (
                      <input
                        key={i}
                        value={c}
                        onChange={(e) => updateCriterion('ex', i, e.target.value)}
                        placeholder={`Criterio de exclusión ${i + 1}`}
                        className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white text-sm focus:ring-1 focus:ring-red-500/50 outline-none"
                      />
                    ))}
                  </div>
                </div>

                {error && (
                  <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">
                    {error}
                  </div>
                )}

                <div className="flex gap-4">
                  <button onClick={() => setStep(2)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">← Volver</button>
                  <button
                    onClick={handleSaveCriteria}
                    disabled={loading}
                    className="flex-1 py-4 bg-gradient-to-r from-blue-500 to-cyan-500 text-white font-medium rounded-xl disabled:opacity-50 flex items-center justify-center gap-2"
                  >
                    {loading ? (
                      <>
                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        Guardando...
                      </>
                    ) : (
                      "Guardar y Continuar →"
                    )}
                  </button>
                </div>
              </div>
            </div>
          )
        }

        {/* Step 4: Search & Query Generation */}
        {
          step === 4 && (
            <div className="space-y-8 animate-fadeIn">
              <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Estrategia de Búsqueda</h2>
                <p className="text-slate-400">Genera consultas optimizadas y busca en bases de datos académicas.</p>
              </div>

              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
                <div className="flex justify-between items-center bg-blue-500/10 p-4 rounded-xl border border-blue-500/30">
                  <div>
                    <h3 className="text-blue-400 font-semibold">Cadenas de Búsqueda (AI)</h3>
                    <p className="text-xs text-slate-400">Genera sintaxis específica para Scopus, Google Scholar y ArXiv.</p>
                  </div>
                  <button
                    onClick={handleGenerateQueries}
                    disabled={loading}
                    className="px-4 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 transition-all flex items-center gap-2"
                  >
                    {loading ? "Generando..." : "✨ Generar Consultas"}
                  </button>
                </div>

                {error && (
                  <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm">
                    {error}
                  </div>
                )}

                {sourceQueries.length > 0 && (
                  <div className="space-y-6">
                    {/* Benchmarking Section */}
                    <div className="bg-white/5 border border-white/10 rounded-xl p-6">
                      <div className="flex justify-between items-center mb-6">
                        <h4 className="text-white font-medium flex items-center gap-2">
                          <span className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                          Validación de Estrategia
                        </h4>
                        <button
                          onClick={handleCompareSearch}
                          disabled={isComparing}
                          className="text-xs px-3 py-1.5 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-all flex items-center gap-2"
                        >
                          {isComparing ? "Evaluando..." : "📊 Comparar Simple vs Optimizado"}
                        </button>
                      </div>

                      {comparison && (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                          <div className="p-4 bg-slate-800/50 rounded-lg border border-white/5">
                            <p className="text-xs text-slate-400 mb-1">Búsqueda Simple</p>
                            <p className="text-xl font-bold text-white">{comparison.simple.avg_relevance}</p>
                            <p className="text-[10px] text-slate-500">Relevancia Media</p>
                          </div>
                          <div className="p-4 bg-blue-900/30 rounded-lg border border-blue-500/20">
                            <p className="text-xs text-blue-300 mb-1">Búsqueda Optimizada</p>
                            <p className="text-xl font-bold text-white">{comparison.optimized.avg_relevance}</p>
                            <p className="text-[10px] text-blue-400">Relevancia Media (IA)</p>
                          </div>
                          <div className="p-4 bg-emerald-900/30 rounded-lg border border-emerald-500/20">
                            <p className="text-xs text-emerald-300 mb-1">Incremento Calidad</p>
                            <p className="text-xl font-bold text-emerald-400">+{comparison.improvement_pct}%</p>
                            <p className="text-[10px] text-emerald-500">Mejora en precisión</p>
                          </div>
                        </div>
                      )}

                      <div className="grid grid-cols-1 gap-4">
                        {sourceQueries.map((sq, i) => (
                          <div key={i} className="bg-white/5 p-4 rounded-xl border border-white/10">
                            <div className="flex justify-between mb-2">
                              <span className="text-xs font-bold uppercase text-blue-400">{sq.source}</span>
                            </div>
                            <code className="block p-3 bg-black/30 rounded-lg text-xs text-blue-200 break-all">{sq.query_string}</code>
                            <p className="mt-2 text-xs text-slate-500 italic">{sq.explanation}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                <div className="flex gap-4 mt-8">
                  <button onClick={() => setStep(3)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">← Volver</button>
                  <button
                    onClick={handleExecuteSearch}
                    disabled={isSearching || sourceQueries.length === 0}
                    className="flex-1 py-4 bg-gradient-to-r from-purple-500 to-pink-500 text-white font-medium rounded-xl disabled:opacity-50 flex items-center justify-center gap-2"
                  >
                    {isSearching ? (
                      <>
                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        Buscando en bases de datos...
                      </>
                    ) : "🚀 Ejecutar Búsqueda Masiva (Optimizado)"}
                  </button>
                </div>
              </div>
            </div>
          )
        }

        {/* Step 5: Results & Graph Building */}
        {
          step === 5 && (
            <div className="space-y-8 animate-fadeIn">
              <div className="text-center space-y-4">
                <h2 className="text-3xl font-bold text-white">Artículos Identificados</h2>
                <p className="text-slate-400">Se han encontrado {papers.length} artículos. Listos para screening y graficación.</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {papers.map((p, i) => (
                  <div key={i} className="bg-white/5 border border-white/10 p-5 rounded-2xl hover:bg-white/10 transition-all group flex flex-col justify-between">
                    <div>
                      <div className="flex justify-between items-start mb-2 gap-2">
                        <h3 className="text-white font-semibold text-sm group-hover:text-blue-400 transition-colors line-clamp-2">{p.title}</h3>
                        <span className="text-[10px] px-2 py-1 bg-blue-500/20 text-blue-400 rounded-md border border-blue-500/30 whitespace-nowrap">{p.source}</span>
                      </div>
                      <p className="text-[10px] text-slate-500 mb-2">{p.authors?.slice(0, 2).join(", ")} {p.authors?.length > 2 && "et al."} ({p.year})</p>
                      <p className="text-xs text-slate-400 line-clamp-3 leading-relaxed">{p.abstract}</p>
                    </div>
                    {p.relevance_score > 0 && (
                      <div className="mt-4 flex items-center justify-between border-t border-white/5 pt-3">
                        <div className="flex items-center gap-2">
                          <div className="w-full h-1 w-20 bg-white/10 rounded-full overflow-hidden">
                            <div className="h-full bg-blue-500" style={{ width: `${p.relevance_score * 100}%` }} />
                          </div>
                          <span className="text-[10px] text-slate-500">{Math.round(p.relevance_score * 100)}% relevancia</span>
                        </div>
                        <span className={`text-[10px] px-2 py-0.5 rounded-full ${p.status === 'approved' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400'}`}>
                          {p.status === 'approved' ? 'Relevante' : 'Descartado'}
                        </span>
                      </div>
                    )}
                  </div>
                ))}
              </div>

              <div className="flex gap-4">
                <button onClick={() => setStep(4)} className="flex-1 py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl">← Volver</button>
                <button
                  onClick={handleGenerateGraph}
                  disabled={isGeneratingGraph || papers.length === 0}
                  className="flex-1 py-4 bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-medium rounded-xl disabled:opacity-50"
                >
                  {isGeneratingGraph ? (
                    <div className="flex items-center justify-center gap-2">
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      Procesando con Graphiti...
                    </div>
                  ) : (
                    "📊 Generar Grafo de Conocimiento"
                  )}
                </button>
              </div>
            </div>
          )
        }

        {/* Step 6: Completion */}
        {
          step === 6 && (
            <div className="space-y-8 animate-fadeIn">
              <div className="text-center space-y-4">
                <div className="w-20 h-20 bg-emerald-500/20 text-emerald-500 rounded-full flex items-center justify-center mx-auto mb-6">
                  <svg className="w-10 h-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <h2 className="text-3xl font-bold text-white">¡Revisión Completada!</h2>
                <p className="text-slate-400">Los artículos han sido procesados, filtrados e indexados en el Grafo de Conocimiento de Neo4j.</p>
              </div>

              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8 space-y-6">
                <div className="space-y-2">
                  <h3 className="text-lg font-semibold text-white">Siguiente Paso:</h3>
                  <p className="text-slate-400 text-sm">
                    Ahora puedes explorar las relaciones semánticas en el dashboard de Neo4j o continuar agregando más fuentes.
                  </p>
                </div>

                <div className="p-4 bg-blue-500/10 border border-blue-500/30 rounded-xl space-y-4">
                  <p className="text-sm text-blue-400 font-medium">✨ Grafo generado con éxito en Neo4j</p>
                  <p className="text-xs text-slate-500">Session ID: {sessionId}</p>

                  {synthesis && (
                    <div className="mt-4 p-4 bg-black/40 rounded-lg border border-white/10 max-h-96 overflow-y-auto custom-scrollbar">
                      <h4 className="text-blue-300 font-bold mb-3 uppercase text-xs tracking-wider">Reporte Final (Synthesized Review)</h4>
                      <div className="text-slate-300 text-sm whitespace-pre-wrap leading-relaxed">
                        {synthesis}
                      </div>
                    </div>
                  )}
                </div>

                <button
                  onClick={() => window.location.reload()}
                  className="w-full py-4 bg-white/10 hover:bg-white/20 text-white font-medium rounded-xl transition-all"
                >
                  Iniciar Nueva Revisión
                </button>
              </div>
            </div>
          )
        }
      </main >

      {/* Premium Immersive Loading Overlay - Moved to Root */}
      {
        (loading || isSearching || isGeneratingGraph) && (
          <div className="fixed inset-0 z-[9999] flex items-center justify-center backdrop-blur-md bg-slate-950/80 transition-all duration-500">
            <div className="max-w-md w-full mx-4 space-y-8 text-center animate-slideUp">
              {/* Visual Element: Pulsing Orb */}
              <div className="relative mx-auto w-32 h-32 flex items-center justify-center">
                <div className="absolute inset-0 bg-blue-500/20 rounded-full animate-ping" />
                <div className="absolute inset-2 bg-gradient-to-br from-blue-500 to-cyan-400 rounded-full animate-pulseGlow shadow-[0_0_50px_rgba(59,130,246,0.6)]" />
                <div className="relative w-16 h-16 glass rounded-2xl flex items-center justify-center animate-float">
                  <div className="w-8 h-8 border-4 border-white/20 border-t-white rounded-full animate-spin" />
                </div>
              </div>

              <div className="space-y-4">
                <h3 className="text-3xl font-bold text-white tracking-tight drop-shadow-lg">
                  {isSearching ? "Explorando Universos Académicos" :
                    isGeneratingGraph ? "Tejiendo el Grafo de Conocimiento" :
                      "SciMind está Pensando..."}
                </h3>

                <div className="flex flex-col items-center gap-2">
                  <div className="px-6 py-3 glass rounded-full shadow-xl">
                    <span className="text-blue-400 text-base font-medium tracking-wide flex items-center gap-3">
                      <span className="w-3 h-3 bg-blue-500 rounded-full animate-pulse shadow-[0_0_10px_rgba(59,130,246,0.8)]" />
                      {statusMessage || "Cargando..."}
                    </span>
                  </div>
                  <p className="text-slate-400 text-sm mt-4 max-w-xs mx-auto font-medium leading-relaxed">
                    Asegurando la precisión científica con LLMs de NVIDIA. <br />Esto puede tomar un momento.
                  </p>
                </div>
              </div>

              {/* Progress Line */}
              <div className="max-w-xs mx-auto w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-blue-600 via-cyan-400 to-blue-600 animate-[progress_15s_ease-in-out_infinite]" style={{ width: '100%' }} />
              </div>
            </div>
          </div>
        )
      }

      <style jsx>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(20px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out;
        }
      `}</style>
    </div >
  );
}
