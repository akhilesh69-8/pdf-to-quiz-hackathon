import React, { useRef, useState } from 'react';
import { motion, useScroll } from 'framer-motion';
import { UploadCloud, FileText, CheckCircle, BrainCircuit, Play, Loader2 } from 'lucide-react';

export default function App() {
    const containerRef = useRef(null);
    const { scrollYProgress } = useScroll({
        target: containerRef,
        offset: ["start start", "end end"]
    });

    const [loading, setLoading] = useState(false);
    const [quizData, setQuizData] = useState(null);
    const [error, setError] = useState(null);
    const [userAnswers, setUserAnswers] = useState({});
    const [submitted, setSubmitted] = useState(false);
    const [score, setScore] = useState(0);

    const handleFileUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        setLoading(true);
        setError(null);
        setQuizData(null);
        setSubmitted(false);
        setUserAnswers({});

        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch("http://localhost:8000/api/generate", {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || "Failed to generate quiz");
            }

            const data = await response.json();
            setQuizData(data);

            // Scroll to quiz section
            setTimeout(() => {
                document.getElementById('quiz-section')?.scrollIntoView({ behavior: 'smooth' });
            }, 500);

        } catch (err) {
            setError(err.message || "An error occurred while uploading. Ensure backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const handleOptionSelect = (qIndex, option) => {
        if (submitted) return;
        setUserAnswers(prev => ({ ...prev, [qIndex]: option }));
    };

    const handleQuizSubmit = () => {
        let currentScore = 0;
        quizData.forEach((q, i) => {
            if (userAnswers[i] === q.answer) {
                currentScore++;
            }
        });
        setScore(currentScore);
        setSubmitted(true);
    };

    return (
        <div ref={containerRef} className="min-h-screen bg-black text-white selection:bg-white selection:text-black">
            {/* --- HERO SECTION --- */}
            <section className="relative min-h-screen flex flex-col items-center justify-center overflow-hidden px-6">
                {/* Auth Buttons */}
                <div className="absolute top-6 right-6 z-50 flex gap-4">
                    <button className="bg-white text-black px-6 py-2 rounded-full font-medium hover:scale-105 transition-transform shadow-[0_0_15px_rgba(255,255,255,0.3)]">
                        Log In
                    </button>
                    <button className="bg-white text-black px-6 py-2 rounded-full font-medium hover:scale-105 transition-transform shadow-[0_0_15px_rgba(255,255,255,0.3)]">
                        Sign Up
                    </button>
                </div>

                {/* Floating Elements */}
                <div className="absolute inset-0 pointer-events-none">
                    <motion.div
                        initial={{ opacity: 0, y: 50 }}
                        animate={{ opacity: 0.3, y: 0 }}
                        transition={{ duration: 1 }}
                        className="absolute top-[20%] left-[10%] text-4xl text-white/30 animate-float"
                    >
                        E=mc²
                    </motion.div>
                    <motion.div
                        initial={{ opacity: 0, y: -50 }}
                        animate={{ opacity: 0.3, y: 0 }}
                        transition={{ duration: 1, delay: 0.2 }}
                        className="absolute top-[30%] right-[15%] text-6xl text-white/30 animate-float-delayed"
                    >
                        ∫
                    </motion.div>
                </div>

                {/* Hero Content */}
                <div className="z-10 flex flex-col items-center max-w-4xl text-center space-y-8">
                    <motion.h1
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        className="text-5xl md:text-7xl font-bold tracking-tight leading-tight"
                    >
                        Turn Your <span className="text-transparent bg-clip-text bg-gradient-to-r from-gray-200 to-gray-500">Document</span> into <br className="hidden md:block" /> Smart Questions Instantly
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.2, ease: "easeOut" }}
                        className="text-lg md:text-xl text-gray-400 max-w-2xl font-light"
                    >
                        Upload your class notes, research papers, or documentation. Our AI analyzes the content and generates a comprehensive interactive quiz in seconds.
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.4, ease: "easeOut" }}
                        className="w-full max-w-md mt-8"
                    >
                        {loading ? (
                            <div className="flex flex-col items-center justify-center w-full h-48 bg-white/5 text-white rounded-2xl border border-white/10">
                                <Loader2 className="w-12 h-12 mb-4 animate-spin text-white/80" />
                                <span className="text-xl font-medium">Processing Document...</span>
                                <span className="text-sm text-white/60 mt-2">AI is generating your quiz</span>
                            </div>
                        ) : (
                            <motion.label
                                whileHover={{ scale: 1.02, boxShadow: "0 0 40px rgba(255,255,255,0.15)" }}
                                whileTap={{ scale: 0.98 }}
                                className="group cursor-pointer flex flex-col items-center justify-center w-full h-48 bg-white text-black rounded-2xl transition-all duration-300 relative overflow-hidden"
                            >
                                <div className="absolute inset-0 border-2 border-dashed border-transparent group-hover:border-gray-300 rounded-2xl m-2 transition-all duration-300"></div>
                                <UploadCloud className="w-12 h-12 mb-4 text-black/80" />
                                <span className="text-xl font-medium">Upload a Document</span>
                                <span className="text-sm text-black/60 mt-2">PDF, DOCX, TXT (Click to browse)</span>
                                <input type="file" className="hidden" accept=".pdf,.docx,.txt" onChange={handleFileUpload} />
                            </motion.label>
                        )}
                        {error && (
                            <div className="mt-4 p-4 bg-red-500/20 border border-red-500/50 rounded-xl text-red-200 text-sm">
                                {error}
                            </div>
                        )}
                    </motion.div>
                </div>
            </section>

            {/* --- QUIZ SECTION --- */}
            {quizData && (
                <section id="quiz-section" className="min-h-screen py-24 px-6 flex flex-col items-center relative">
                    <div className="absolute top-0 left-0 w-full h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent"></div>

                    <div className="max-w-4xl w-full">
                        <div className="text-center mb-16">
                            <h2 className="text-4xl font-bold mb-4">Your Interactive Quiz</h2>
                            <p className="text-gray-400">Test your knowledge based on the uploaded document.</p>
                        </div>

                        <div className="space-y-8">
                            {quizData.map((q, i) => (
                                <div key={i} className="bg-white/5 border border-white/10 p-6 md:p-8 rounded-2xl">
                                    <h3 className="text-xl font-medium mb-6">{i + 1}. {q.question}</h3>
                                    <div className="space-y-3">
                                        {q.options.map((opt, optIdx) => {
                                            const isSelected = userAnswers[i] === opt;
                                            let optionClass = "border-white/10 hover:bg-white/5 bg-transparent";

                                            if (submitted) {
                                                if (opt === q.answer) {
                                                    optionClass = "border-green-500 bg-green-500/20 text-green-100";
                                                } else if (isSelected && opt !== q.answer) {
                                                    optionClass = "border-red-500 bg-red-500/20 text-red-100";
                                                } else {
                                                    optionClass = "border-white/10 opacity-50 bg-transparent";
                                                }
                                            } else if (isSelected) {
                                                optionClass = "border-white bg-white text-black font-medium";
                                            }

                                            return (
                                                <button
                                                    key={optIdx}
                                                    onClick={() => handleOptionSelect(i, opt)}
                                                    disabled={submitted}
                                                    className={`w-full text-left p-4 rounded-xl border transition-all duration-300 ${optionClass}`}
                                                >
                                                    {opt}
                                                </button>
                                            );
                                        })}
                                    </div>

                                    {submitted && userAnswers[i] !== q.answer && (
                                        <div className="mt-4 p-4 bg-white/5 rounded-xl border border-white/10">
                                            <span className="text-green-400 font-medium">Correct Answer: </span>
                                            <span className="text-gray-300">{q.answer}</span>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>

                        {!submitted ? (
                            <div className="mt-12 flex justify-center">
                                <button
                                    onClick={handleQuizSubmit}
                                    disabled={Object.keys(userAnswers).length < quizData.length}
                                    className="px-8 py-4 bg-white text-black rounded-xl font-bold text-lg disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105 transition-transform"
                                >
                                    Submit Answers
                                </button>
                            </div>
                        ) : (
                            <div className="mt-12 p-8 bg-white/5 border border-white/10 rounded-2xl text-center">
                                <h3 className="text-3xl font-bold mb-4">Quiz Complete!</h3>
                                <div className="text-6xl font-bold mb-4">
                                    {score} <span className="text-2xl text-gray-400">/ {quizData.length}</span>
                                </div>
                                <p className="text-gray-400 text-lg">
                                    You scored {Math.round((score / quizData.length) * 100)}%
                                </p>
                                <button
                                    onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
                                    className="mt-6 px-6 py-3 bg-white/10 hover:bg-white/20 rounded-xl transition-colors text-white"
                                >
                                    Upload Another Document
                                </button>
                            </div>
                        )}
                    </div>
                </section>
            )}

            {/* Footer */}
            <footer className="py-8 text-center text-gray-500 font-light border-t border-white/10 mt-24">
                <p>© {new Date().getFullYear()} PDF to Questions Generator. Built for the Hackathon.</p>
            </footer>
        </div>
    );
}

