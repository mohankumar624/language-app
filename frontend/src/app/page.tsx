"use client";

import { useState } from "react";
import { generateCard, evaluateAnswer, ingestText, Flashcard, Feedback } from "@/lib/api";
import FlashcardCanvas from "@/components/FlashcardCanvas";
import { BookOpen, Plus } from "lucide-react";

export default function Home() {
    const [currentCard, setCurrentCard] = useState<Flashcard | null>(null);
    const [feedback, setFeedback] = useState<Feedback | null>(null);
    const [userVal, setUserVal] = useState("");
    const [loading, setLoading] = useState(false);
    const [targetWord, setTargetWord] = useState("correr"); // Default for demo
    const [showIngest, setShowIngest] = useState(false);
    const [ingestTextVal, setIngestTextVal] = useState("");

    const handleGenerate = async () => {
        setLoading(true);
        setFeedback(null);
        setUserVal("");
        try {
            const card = await generateCard(targetWord);
            setCurrentCard(card);
        } catch (e) {
            alert("Error generating card. Make sure backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const handleCheck = async () => {
        if (!currentCard) return;
        setLoading(true);
        try {
            const fb = await evaluateAnswer(currentCard, userVal);
            setFeedback(fb);
        } catch (e) {
            alert("Error evaluating answer.");
        } finally {
            setLoading(false);
        }
    };

    const handleIngest = async () => {
        if (!ingestTextVal.trim()) return;
        try {
            await ingestText(ingestTextVal);
            alert("Text ingested! You can now generate cards based on this context.");
            setShowIngest(false);
            setIngestTextVal("");
        } catch (e) {
            alert("Ingestion failed.");
        }
    };

    return (
        <div className="flex flex-col items-center w-full">
            <header className="mb-8 text-center">
                <h1 className="text-4xl font-bold tracking-tight text-gray-900 mb-2">Lingual Mind</h1>
                <p className="text-gray-600">Contextual Flashcards powered by RAG</p>
            </header>

            {/* TOP CONTROLS */}
            <div className="w-full flex justify-between mb-8">
                <div className="flex bg-white/90 backdrop-blur rounded-xl shadow-lg border-2 border-indigo-100 p-1.5 transition-all hover:border-indigo-300 focus-within:border-indigo-500 focus-within:ring-4 focus-within:ring-indigo-500/20">
                    <input
                        value={targetWord}
                        onChange={(e) => setTargetWord(e.target.value)}
                        className="outline-none px-4 text-sm font-medium text-gray-700 placeholder:text-gray-400 bg-transparent min-w-[120px]"
                        placeholder="Target word..."
                    />
                    <button
                        onClick={handleGenerate}
                        disabled={loading}
                        className="bg-indigo-600 text-white text-xs font-bold px-4 py-2.5 rounded-lg hover:bg-indigo-700 disabled:opacity-50 tracking-wide transition-all shadow-md hover:shadow-lg"
                    >
                        {loading ? "..." : "GENERATE"}
                    </button>
                </div>

                <button
                    onClick={() => setShowIngest(!showIngest)}
                    className="flex items-center gap-2 text-sm text-gray-600 hover:text-primary transition"
                >
                    <Plus size={16} /> Add Context
                </button>
            </div>

            {/* INGEST MODAL / AREA */}
            {showIngest && (
                <div className="w-full mb-8 bg-white p-4 rounded-xl shadow-lg border border-gray-100 animation-fade-in">
                    <h3 className="font-semibold mb-2 flex items-center gap-2"><BookOpen size={18} /> Ingest Learning Material</h3>
                    <textarea
                        className="w-full border rounded-lg p-3 text-sm min-h-[100px] mb-2"
                        placeholder="Paste story, article, or subtitles here..."
                        value={ingestTextVal}
                        onChange={(e) => setIngestTextVal(e.target.value)}
                    />
                    <button
                        onClick={handleIngest}
                        className="bg-secondary text-white px-4 py-2 rounded-lg text-sm font-medium"
                    >
                        Save to Knowledge Base
                    </button>
                </div>
            )}

            {/* CARD CANVAS */}
            {currentCard ? (
                <FlashcardCanvas
                    card={currentCard}
                    feedback={feedback}
                    userAnswer={userVal}
                    onAnswerChange={setUserVal}
                    onSubmit={handleCheck}
                    onNext={handleGenerate}
                    loading={loading}
                />
            ) : (
                <div className="w-full h-64 flex flex-col items-center justify-center text-gray-400 bg-white rounded-2xl border-2 border-dashed border-gray-200">
                    <p>Enter a target word and click Generate</p>
                </div>
            )}
        </div>
    );
}
