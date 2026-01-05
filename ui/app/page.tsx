"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import WaveBackground from "@/components/WaveBackground";

// Components
import GlassDock from "@/components/GlassDock";
import LoadingOverlay from "@/components/common/LoadingOverlay";
import PDFModal from "@/components/common/PDFModal";

// Steps
import Step1Protocol from "@/components/steps/Step1Protocol";
import Step2Questions from "@/components/steps/Step2Questions";
import Step3Criteria from "@/components/steps/Step3Criteria";
import Step4Search from "@/components/steps/Step4Search";
import Step5Results from "@/components/steps/Step5Results";
import Step6Success from "@/components/steps/Step6Success";
import { Protocol } from "@/types";
import { useToast } from "@/hooks/useToast";
import Toast from "@/components/common/Toast";

const currentYear = new Date().getFullYear();
const startYear = currentYear - 5;

export default function Home() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [protocol, setProtocol] = useState<Protocol | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { toasts, showToast, removeToast } = useToast();

  // Form state
  const [topic, setTopic] = useState("");
  const [title, setTitle] = useState("");
  const [questions, setQuestions] = useState<string[]>([""]);

  // Criteria state
  const [inclusion, setInclusion] = useState<string[]>([
    `Artículos publicados en los últimos 5 años (${startYear}-${currentYear})`,
    "Trabajos académicos de fuentes primarias",
  ]);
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
  const [statusLogs, setStatusLogs] = useState<string[]>([]);
  const [executionTime, setExecutionTime] = useState<number>(0);
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);
  const [showPdf, setShowPdf] = useState(false);
  const [isScraping, setIsScraping] = useState(false);

  // Source Selection State (Lifted from Step4Search)
  const [selectedSources, setSelectedSources] = useState({
    semanticscholar: true,
    googlescholar: true,
    scopus: true,
    arxiv: true
  });

  const toggleSource = (source: string) => {
    setSelectedSources((prev) => ({
      ...prev,
      [source]: !prev[source as keyof typeof prev],
    }));
  };

  // Loading phrases state
  const [loadingPhraseIndex, setLoadingPhraseIndex] = useState(0);
  const loadingPhrases = [
    "Tejiendo conexiones entre miles de papers...",
    "Extrayendo conocimiento profundo...",
    "Puedes cambiar de pestaña, nosotros seguimos trabajando.",
    "Preparando tu revisión sistemática con precisión IA...",
    "Analizando tendencias académicas...",
    "Sintetizando hallazgos científicos...",
    "Casi listo, la calidad toma su tiempo...",
    "Organizando la bibliografía por ti...",
    "Validando criterios de inclusión y exclusión...",
    "Construyendo el estado del arte...",
  ];

  // Step names for navigation
  const stepNames = ["Protocolo", "Preguntas", "Criterios", "Búsqueda", "Resultados", "Completado"];

  // Handle step navigation
  const handleStepClick = (targetStep: number) => {
    // Only allow navigation to current or previous steps
    if (targetStep <= step && targetStep >= 1) {
      setStep(targetStep);
    }
  };

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (loading || isSearching || isGeneratingGraph) {
      interval = setInterval(() => {
        setLoadingPhraseIndex((prev) => (prev + 1) % loadingPhrases.length);
      }, 6000);
    }
    return () => clearInterval(interval);
  }, [loading, isSearching, isGeneratingGraph, loadingPhrases.length]);

  const API_BASE = "http://localhost:8000";

  // Sanitize text (remove LaTeX/Markdown markers for simple UI display)
  const sanitizeText = (text: string) => {
    if (!text) return "";
    return text
      .replace(/\$\$?/g, "") // Remove $ and $$
      .replace(/\\#/g, "#") // Fix \#
      .replace(/\\_/g, "_") // Fix \_
      .replace(/\{/g, "") // Remove {
      .replace(/\}/g, "") // Remove }
      .replace(/\\times/g, "×");
  };

  // Create protocol
  const handleCreateProtocol = async () => {
    if (!topic.trim()) {
      showToast("Se requiere un tema para iniciar la investigación bibliográfica.", "warning");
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
      if (!response.ok) throw new Error("No se pudo inicializar el protocolo. Verifique su conexión.");
      const data = await response.json();
      setSessionId(data.session_id);
      setProtocol(data.protocol);
      setStep(2);
      showToast("¡Protocolo creado! Iniciando fase de refinamiento de preguntas.", "success");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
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
  const updateCriterion = (type: "in" | "ex", index: number, value: string) => {
    if (type === "in") {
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
          inclusion: inclusion.filter((c) => c.trim()).map((c, i) => ({ id: `IC${i + 1}`, description: c })),
          exclusion: exclusion.filter((c) => c.trim()).map((c, i) => ({ id: `EC${i + 1}`, description: c })),
        }),
      });
      if (!response.ok) throw new Error("No se pudieron guardar los criterios. Intente nuevamente.");
      setStep(4);
      showToast("Criterios de inclusión/exclusión guardados exitosamente.", "success");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
    } finally {
      setLoading(false);
    }
  };

  // Search handlers
  const handleGenerateQueries = async () => {
    if (!sessionId) return;
    setLoading(true);
    setStatusMessage("Generando términos y consultas optimizadas...");

    const activeSources = [];
    if (selectedSources.googlescholar) activeSources.push("google_scholar");
    if (selectedSources.semanticscholar) activeSources.push("semantic_scholar");
    if (selectedSources.arxiv) activeSources.push("arxiv");
    if (selectedSources.scopus) activeSources.push("scopus");

    try {
      const response = await fetch(`${API_BASE}/api/generate-search-query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          sources: activeSources
        }),
      });
      if (!response.ok) throw new Error("Fallo en la generación de términos de búsqueda.");
      const data = await response.json();
      setSourceQueries(data.queries);
      showToast("Términos optimizados generados para las fuentes seleccionadas.", "info");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
    } finally {
      setLoading(false);
      setStatusMessage(null);
    }
  };

  const handleExecuteSearch = async () => {
    if (!sessionId) return;
    setIsSearching(true);
    setStatusMessage("Buscando artículos en múltiples fuentes...");

    const activeSources = [];
    if (selectedSources.googlescholar) activeSources.push("google_scholar");
    if (selectedSources.semanticscholar) activeSources.push("semantic_scholar");
    if (selectedSources.arxiv) activeSources.push("arxiv");
    // Noten: Scopus might not be fully implemented in backend search yet, but we allow passing it.

    try {
      const response = await fetch(`${API_BASE}/api/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          sources: activeSources,
          max_results_per_source: 20,
        }),
      });
      if (!response.ok) throw new Error("La búsqueda en servidores remotos falló o agotó el tiempo.");
      const data = await response.json();
      setPapers(data.papers);
      setStep(5);
      showToast(`¡Búsqueda completa! Se encontraron ${data.papers.length} artículos relevantes.`, "success");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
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
          max_results: 5,
        }),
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
        body: JSON.stringify({ session_id: sessionId }),
      });
      if (!response.ok) throw new Error("La generación del grafo de conocimiento falló. El análisis es complejo y puede fallar con PDFs corruptos.");
      const data = await response.json();
      setGraphStatus(data.status);
      setSynthesis(data.result_synthesis);
      if (data.pdf_filename) {
        setPdfUrl(`${API_BASE}/outputs/${data.pdf_filename}`);
      }
      setStep(6);
      showToast("¡Grafo generado y reporte sintetizado exitosamente!", "success");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
    } finally {
      setIsGeneratingGraph(false);
      setStatusMessage(null);
    }
  };

  const handleScrapeCustomUrl = async (url: string) => {
    if (!sessionId || !url.trim()) return;
    setIsScraping(true);
    setStatusMessage(`Scraping URL con Scrapper Supremo: ${url}`);
    try {
      const response = await fetch(`${API_BASE}/api/scrape-custom-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, url }),
      });
      if (!response.ok) throw new Error("No se pudo extraer información de la URL. Verifique que sea accesible públicamente.");
      const data = await response.json();

      // Add the new paper to our list
      setPapers((prev) => [data.paper, ...prev]);
      showToast("URL procesada y artículo añadido a la revisión.", "success");
    } catch (err) {
      const msg = (err as Error).message;
      setError(msg);
      showToast(msg, "error");
    } finally {
      setIsScraping(false);
    }
  };

  // Timer and Polling Effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    let poller: NodeJS.Timeout;
    if (isGeneratingGraph || isSearching || loading) {
      const startTime = Date.now();
      setExecutionTime(0);
      interval = setInterval(() => {
        setExecutionTime(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);

      // Status Poller
      if (sessionId) {
        poller = setInterval(async () => {
          try {
            const resp = await fetch(`${API_BASE}/api/session-status/${sessionId}`);
            if (resp.ok) {
              const data = await resp.json();
              if (data.logs) setStatusLogs(data.logs);
            }
          } catch (e) {
            console.error("Poller error:", e);
          }
        }, 2000);
      }
    }
    return () => {
      clearInterval(interval);
      clearInterval(poller);
    };
  }, [isGeneratingGraph, isSearching, loading, sessionId]);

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
    try {
      const response = await fetch(`${API_BASE}/api/improve-questions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          questions: validQuestions,
        }),
      });
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Error ${response.status}`);
      }
      const data = await response.json();
      if (data.improved_questions && data.improved_questions.length > 0) {
        setQuestions(data.improved_questions.map((q: { improved: string }) => q.improved));
      }
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen relative">
      <div className="relative z-10 pb-20">
        <header className="fixed top-6 left-26 right-10 h-16 flex items-center justify-between px-8 bg-slate-900/40 backdrop-blur-xl border border-white/20 rounded-2xl z-[60] shadow-[0_8px_32px_rgba(0,0,0,0.6)]">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-cyan-500 via-blue-500 to-indigo-600 flex items-center justify-center shadow-[0_0_24px_rgba(6,182,212,0.6)] flex-shrink-0">
              <span className="text-sm font-black text-white leading-none">S</span>
            </div>
            <div className="font-bold text-lg tracking-tight text-white leading-none">
              Sci<span className="text-cyan-400">Mind</span>
            </div>
          </div>

          {/* Step Indicator - Interactive & Minimal */}
          <div className="flex items-center gap-6">
            {/* Interactive Progress Bar with Segments */}
            <div className="hidden md:flex items-center gap-1">
              {[1, 2, 3, 4, 5, 6].map((s) => (
                <button
                  key={s}
                  onClick={() => handleStepClick(s)}
                  disabled={s > step}
                  className={`h-1.5 rounded-full transition-all duration-300 group relative
                    ${s <= step ? 'w-8 cursor-pointer' : 'w-6 cursor-not-allowed'}
                    ${s === step
                      ? 'bg-gradient-to-r from-cyan-400 to-blue-500 shadow-[0_0_8px_rgba(6,182,212,0.8)]'
                      : s < step
                        ? 'bg-blue-500/70 hover:bg-blue-400 hover:shadow-[0_0_6px_rgba(59,130,246,0.6)]'
                        : 'bg-white/10'
                    }`}
                  title={stepNames[s - 1]}
                >
                  {/* Tooltip on hover */}
                  <span className="absolute -top-8 left-1/2 -translate-x-1/2 px-2 py-1 bg-slate-900 text-white text-[10px] rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
                    {stepNames[s - 1]}
                  </span>
                </button>
              ))}
            </div>

            {/* Step Number & Phase Name */}
            <div className="flex items-center gap-3">
              <div className="flex items-baseline gap-1">
                <span className="text-2xl font-black text-cyan-400">{step}</span>
                <span className="text-sm font-bold text-white/60">/6</span>
              </div>
              <div className="h-4 w-px bg-white/20"></div>
              <span className="text-sm font-semibold text-white/80">{stepNames[step - 1]}</span>
            </div>
          </div>
        </header>

        <main className="max-w-4xl mx-auto px-6 pt-32 pb-12">
          {step === 1 && (
            <Step1Protocol
              topic={topic}
              setTopic={setTopic}
              title={title}
              setTitle={setTitle}
              questions={questions}
              addQuestion={addQuestion}
              removeQuestion={removeQuestion}
              updateQuestion={updateQuestion}
              handleCreateProtocol={handleCreateProtocol}
              loading={loading}
              error={error}
            />
          )}

          {step === 2 && protocol && (
            <Step2Questions
              sessionId={sessionId}
              questions={questions}
              setStep={setStep}
              addQuestion={addQuestion}
              removeQuestion={removeQuestion} // Added prop
              updateQuestion={updateQuestion}
              handleImproveQuestions={handleImproveQuestions}
              loading={loading}
              error={error}
            />
          )}

          {step === 3 && (
            <Step3Criteria
              inclusion={inclusion}
              exclusion={exclusion}
              updateCriterion={updateCriterion}
              addInclusion={addInclusion}
              addExclusion={addExclusion}
              handleSaveCriteria={handleSaveCriteria}
              setStep={setStep}
              loading={loading}
              error={error}
            />
          )}

          {step === 4 && (
            <Step4Search
              sourceQueries={sourceQueries}
              comparison={comparison}
              loading={loading}
              isSearching={isSearching}
              isComparing={isComparing}
              isScraping={isScraping}
              handleGenerateQueries={handleGenerateQueries}
              handleExecuteSearch={handleExecuteSearch}
              handleCompareSearch={handleCompareSearch}
              handleScrapeCustomUrl={handleScrapeCustomUrl}
              setStep={setStep}
              error={error}
              selectedSources={selectedSources}
              toggleSource={toggleSource}
            />
          )}

          {step === 5 && (
            <Step5Results
              papers={papers}
              isGeneratingGraph={isGeneratingGraph}
              handleGenerateGraph={handleGenerateGraph}
              setStep={setStep}
              sanitizeText={sanitizeText}
            />
          )}

          {step === 6 && (
            <Step6Success
              sessionId={sessionId}
              synthesis={synthesis}
              pdfUrl={pdfUrl}
              setShowPdf={setShowPdf}
              onEditReport={() => router.push(`/document/${sessionId}`)}
            />
          )}
        </main>

        <PDFModal isOpen={showPdf} onClose={() => setShowPdf(false)} pdfUrl={pdfUrl || ""} title={topic} />

        <LoadingOverlay
          isVisible={loading || isSearching || isGeneratingGraph}
          type={isSearching ? "searching" : isGeneratingGraph ? "graphing" : "generic"}
          executionTime={executionTime}
          statusMessage={statusMessage}
          statusLogs={statusLogs}
          loadingPhrase={loadingPhrases[loadingPhraseIndex]}
        />

        {/* Global Toasts Container */}
        <div className="fixed bottom-6 right-6 z-[10000] flex flex-col gap-3 max-w-md">
          {toasts.map(toast => (
            <Toast
              key={toast.id}
              message={toast.message}
              type={toast.type}
              onClose={() => removeToast(toast.id)}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
