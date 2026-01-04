"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import WaveBackground from "@/components/WaveBackground";

// Components
import Navbar from "@/components/common/Navbar";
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

const currentYear = new Date().getFullYear();
const startYear = currentYear - 5;

export default function Home() {
  const router = useRouter();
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
        body: JSON.stringify({ session_id: sessionId }),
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
          max_results_per_source: 20,
        }),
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
      if (!response.ok) throw new Error("Error al generar el grafo");
      const data = await response.json();
      setGraphStatus(data.status);
      setSynthesis(data.result_synthesis);
      if (data.pdf_filename) {
        setPdfUrl(`${API_BASE}/outputs/${data.pdf_filename}`);
      }
      setStep(6);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsGeneratingGraph(false);
      setStatusMessage(null);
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
      <div className="relative z-10">
        <Navbar currentStep={step} />

        <main className="max-w-4xl mx-auto px-6 py-12">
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
              handleGenerateQueries={handleGenerateQueries}
              handleExecuteSearch={handleExecuteSearch}
              handleCompareSearch={handleCompareSearch}
              setStep={setStep}
              error={error}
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
      </div>
    </div>
  );
}
