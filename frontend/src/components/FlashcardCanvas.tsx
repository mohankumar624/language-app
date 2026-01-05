"use client";

import { motion } from "framer-motion";
import { Flashcard, Feedback } from "@/lib/api";
import { useState } from "react";
import { CheckCircle2, XCircle, RotateCw } from "lucide-react";

interface FlashcardCanvasProps {
    card: Flashcard;
    feedback: Feedback | null;
    userAnswer: string;
    onAnswerChange: (val: string) => void;
    onSubmit: () => void;
    onNext: () => void;
    loading: boolean;
}

export default function FlashcardCanvas({
    card,
    feedback,
    userAnswer,
    onAnswerChange,
    onSubmit,
    onNext,
    loading
}: FlashcardCanvasProps) {
    const [isFlipped, setIsFlipped] = useState(false);

    // Auto flip when feedback is received
    if (feedback && !isFlipped) {
        setIsFlipped(true);
    }

    // Reset flip when card changes (handled by parent key/effect usually, but basic here)

    return (
        <div className="w-full">
            <div className="relative h-96 w-full perspective-1000 group">
                <motion.div
                    className="w-full h-full relative preserve-3d transition-all duration-500"
                    animate={{ rotateY: isFlipped ? 180 : 0 }}
                >
                    {/* FRONT */}
                    <div className="absolute inset-0 backface-hidden bg-white shadow-xl rounded-2xl p-8 flex flex-col items-center justify-between border border-gray-100">
                        <div className="w-full text-right text-sm text-gray-400 font-semibold tracking-wide uppercase">Cloze Card</div>
                        <div className="text-3xl font-bold text-center text-indigo-950 leading-relaxed">
                            {card.front.text.split("_____").map((part, i, arr) => (
                                <span key={i}>
                                    {part}
                                    {i < arr.length - 1 && (
                                        <span className="inline-block w-32 border-b-4 border-indigo-500 mx-2 bg-indigo-50/50 rounded px-2"></span>
                                    )}
                                </span>
                            ))}
                        </div>
                        {card.front.hint && (
                            <div className="text-sm text-indigo-600 bg-indigo-50 px-4 py-2 rounded-full font-medium shadow-sm">
                                Hint: {card.front.hint}
                            </div>
                        )}
                    </div>

                    {/* BACK */}
                    <div className="absolute inset-0 backface-hidden bg-white shadow-xl rounded-2xl p-8 flex flex-col items-center justify-between border border-gray-100 rotate-y-180">
                        <div className="w-full flex justify-between items-center text-sm">
                            <span className="text-gray-400">Answer</span>
                            {feedback?.is_correct ? (
                                <span className="text-green-600 flex items-center gap-1"><CheckCircle2 size={16} /> Correct</span>
                            ) : (
                                <span className="text-red-500 flex items-center gap-1"><XCircle size={16} /> Incorrect</span>
                            )}
                        </div>

                        <div className="text-center">
                            <div className="text-3xl font-bold text-gray-900 mb-2">{card.back.answer}</div>
                            <div className="text-lg text-gray-500 italic">{card.back.base_form}</div>
                        </div>

                        <div className="w-full bg-gray-50 p-4 rounded-lg text-sm text-gray-700">
                            <p className="font-semibold mb-1">Explanation:</p>
                            <p className="mb-2">{card.back.explanation}</p>
                            {card.back.examples.length > 0 && (
                                <div className="text-xs text-gray-500 border-t pt-2 mt-2">
                                    <p className="font-medium">Context:</p>
                                    <p>"{card.back.examples[0].sentence}"</p>
                                    <p className="italic">({card.back.examples[0].translation})</p>
                                </div>
                            )}
                        </div>
                    </div>
                </motion.div>
            </div>

            {/* LOADING OVERLAY */}
            {loading && (
                <div className="absolute inset-0 z-50 bg-white/50 backdrop-blur-sm rounded-2xl flex items-center justify-center">
                    <div className="flex flex-col items-center gap-2">
                        <RotateCw className="animate-spin text-primary" size={32} />
                        <span className="text-sm font-medium text-gray-600">Generating...</span>
                    </div>
                </div>
            )}

            {/* CONTROLS */}
            <div className="mt-8 space-y-4">
                {!isFlipped ? (
                    <div className="flex gap-2">
                        <input
                            type="text"
                            value={userAnswer}
                            onChange={(e) => onAnswerChange(e.target.value)}
                            placeholder="Type your answer here..."
                            className="flex-1 rounded-xl border-2 border-indigo-100 bg-white px-5 py-4 text-lg font-medium shadow-sm focus:border-indigo-500 focus:ring-4 focus:ring-indigo-500/20 outline-none transition-all placeholder:text-gray-400 text-gray-800"
                            onKeyDown={(e) => e.key === "Enter" && onSubmit()}
                        />
                        <button
                            onClick={onSubmit}
                            disabled={loading || !userAnswer.trim()}
                            className="bg-primary text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-600 disabled:opacity-50 transition"
                        >
                            {loading ? "Checking..." : "Check"}
                        </button>
                    </div>
                ) : (
                    <button
                        onClick={() => {
                            if (loading) return;
                            setIsFlipped(false);
                            onNext();
                        }}
                        disabled={loading}
                        className="w-full bg-secondary text-white px-6 py-3 rounded-lg font-medium hover:bg-emerald-600 flex items-center justify-center gap-2 transition disabled:opacity-70"
                    >
                        {loading ? <RotateCw className="animate-spin" size={20} /> : <RotateCw size={20} />}
                        {loading ? "Generating..." : "Next Card"}
                    </button>
                )}
            </div>
        </div>
    );
}
