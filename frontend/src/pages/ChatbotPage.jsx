import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Bot, ExternalLink, Mic, MicOff, Send, ShieldCheck } from 'lucide-react';
import api from '../services/api';

const INITIAL_SUGGESTIONS = [
  'Which schemes are available for farmers?',
  'விவசாயிகளுக்கு என்னென்ன அரசுத் திட்டங்கள் உள்ளன?',
  'கிராமப்புற பெண்களுக்கு என்ன திட்டங்கள் உள்ளன?',
  'What benefits can an unemployed graduate receive?',
  'கல்லூரி மாணவர்களுக்கு என்ன கல்வி உதவித்தொகை கிடைக்கும்?',
  'What documents are required for housing assistance?',
  'किसानों के लिए कौन सी योजनाएं उपलब्ध हैं?',
];

export default function ChatbotPage() {
  const [chatLang, setChatLang] = useState('auto');
  const [input, setInput] = useState('');
  const [listening, setListening] = useState(false);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text:
        'வணக்கம்! Welcome to the Verified Tamil Nadu & Central Government Scheme RAG Assistant.\n' +
        'Ask me in Tamil (தமிழ்), English, or Hindi (हिन्दी) about schemes for farmers, rural women, college scholarships, unemployed graduates, housing documents, senior pensions, or disability support.\n' +
        'I answer strictly from verified government records and never fabricate rules or subsidy amounts.',
      referenced_schemes: [],
    },
  ]);

  const sendMessage = async (textToSend) => {
    const query = (textToSend ?? input).trim();
    if (!query || loading) return;

    setMessages((prev) => [...prev, { role: 'user', text: query }]);
    setInput('');
    setLoading(true);
    try {
      const res = await api.post('/chatbot/ask', {
        message: query,
        language: chatLang,
        use_profile_context: true,
      });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.data.answer,
          referenced_schemes: res.data.referenced_schemes || [],
          suggestions: res.data.suggested_questions || [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: err.response?.data?.detail || 'Unable to process query right now.',
          referenced_schemes: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const toggleVoiceInput = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert('Voice input requires a browser supporting the Web Speech API (Chrome / Edge).');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = chatLang === 'ta' ? 'ta-IN' : chatLang === 'hi' ? 'hi-IN' : 'en-IN';
    recognition.interimResults = false;
    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);
    recognition.onerror = () => setListening(false);
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInput(transcript);
    };
    recognition.start();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-4">
      <div className="bg-gov-navy text-white rounded-2xl p-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-11 h-11 rounded-xl bg-white/15 flex items-center justify-center">
            <Bot className="w-6 h-6 text-emerald-300" />
          </div>
          <div>
            <h1 className="text-lg sm:text-xl font-extrabold">
              Tamil / English / Hindi Grounded RAG Scheme Assistant
            </h1>
            <p className="text-xs text-blue-200 flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              Zero-Hallucination Retrieval strictly from 70+ Verified Government Scheme Records
            </p>
          </div>
        </div>

        <select
          value={chatLang}
          onChange={(e) => setChatLang(e.target.value)}
          className="rounded-lg bg-gov-blue border border-blue-400/40 text-white px-3 py-1.5 text-xs font-bold"
        >
          <option value="auto">Auto-Detect Language</option>
          <option value="ta">தமிழ் (Tamil Response)</option>
          <option value="en">English Response</option>
          <option value="hi">हिन्दी (Hindi Response)</option>
        </select>
      </div>

      {/* Starter Prompt Chips */}
      <div className="flex flex-wrap gap-2">
        {INITIAL_SUGGESTIONS.map((q, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => sendMessage(q)}
            className="px-3 py-1.5 rounded-full bg-white hover:bg-gov-light border border-slate-200 text-xs font-semibold text-gov-navy transition"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Chat Conversation Stream */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 sm:p-6 space-y-4 min-h-[420px] max-h-[600px] overflow-y-auto">
        {messages.map((m, idx) => (
          <div
            key={idx}
            className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
          >
            <div
              className={`max-w-3xl rounded-2xl px-4 py-3 text-xs sm:text-sm whitespace-pre-line leading-relaxed ${
                m.role === 'user'
                  ? 'bg-gov-navy text-white font-medium'
                  : 'bg-slate-50 border border-slate-200 text-slate-800'
              }`}
            >
              {m.text}
            </div>

            {m.referenced_schemes?.length > 0 && (
              <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-2 w-full max-w-3xl">
                {m.referenced_schemes.map((rs) => (
                  <div
                    key={rs.scheme_code}
                    className="p-2.5 rounded-xl bg-gov-light/70 border border-blue-200 text-xs flex items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <Link
                        to={`/schemes/${rs.id}`}
                        className="font-bold text-gov-navy hover:underline block truncate"
                      >
                        {rs.name_en}
                      </Link>
                      <span className="text-[11px] text-slate-600">
                        {rs.category} • {rs.verification_status}
                        {rs.personal_eligibility_status ? ` • ${rs.personal_eligibility_status}` : ''}
                      </span>
                    </div>
                    <a
                      href={rs.official_url}
                      target="_blank"
                      rel="noreferrer"
                      className="p-1.5 rounded bg-white text-gov-navy border shrink-0"
                      title="Official Portal"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="text-xs text-slate-500 font-semibold animate-pulse">
            Retrieving verified Tamil Nadu & Central scheme records...
          </div>
        )}
      </div>

      {/* Input & Voice Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage();
        }}
        className="bg-white rounded-2xl border border-slate-200 p-3 flex items-center gap-2 shadow-sm"
      >
        <button
          type="button"
          onClick={toggleVoiceInput}
          className={`p-3 rounded-xl border transition ${
            listening
              ? 'bg-rose-600 text-white border-rose-600 animate-pulse'
              : 'bg-slate-50 text-gov-navy border-slate-200 hover:bg-slate-100'
          }`}
          title="Voice Input (Tamil / English / Hindi)"
        >
          {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
        </button>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="கேள்வியை உள்ளிடவும் / Ask about schemes, scholarships, benefits, or required documents..."
          className="flex-1 px-3 py-2.5 text-sm focus:outline-none"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-5 py-3 rounded-xl bg-gov-navy hover:bg-gov-blue disabled:opacity-50 text-white font-bold text-sm inline-flex items-center gap-1.5"
        >
          <Send className="w-4 h-4" /> Send
        </button>
      </form>
    </div>
  );
}
