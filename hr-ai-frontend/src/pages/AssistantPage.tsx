import { useState, useRef, useEffect } from "react";
import { useMutation } from "@tanstack/react-query";
import { Send, Bot, User, Loader2 } from "lucide-react";
import { api, apiErrorMessage } from "../api/client";
import { Button } from "../components/ui/Button";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
}

export default function AssistantPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "Hello! I am your HR AI Assistant. Ask me anything about company policies, leave rules, or HR procedures." }
  ]);
  const [input, setInput] = useState("");
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const ask = useMutation({
    mutationFn: async (question: string) => {
      const res = await api.post("/ai/ask", { question });
      return res.data;
    },
    onSuccess: (data) => {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer, sources: data.sources }
      ]);
    },
    onError: (err) => {
      setError(apiErrorMessage(err));
    }
  });

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || ask.isPending) return;

    const userMsg = input.trim();
    setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
    setInput("");
    setError("");
    ask.mutate(userMsg);
  };

  return (
    <div className="flex h-[calc(100vh-8rem)] flex-col">
      <div className="mb-4">
        <h1 className="text-xl font-semibold text-ink-900">HR AI Assistant</h1>
        <p className="text-sm text-ink-500">Powered by your company policies.</p>
      </div>

      <div className="flex-1 overflow-y-auto rounded-lg border border-ink-200 bg-white p-4 shadow-sm">
        <div className="mx-auto max-w-3xl space-y-6">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex gap-3 ${msg.role === "user" ? "flex-row-reverse" : ""}`}>
              <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${msg.role === "user" ? "bg-brand-600 text-white" : "bg-brand-100 text-brand-700"}`}>
                {msg.role === "user" ? <User size={16} /> : <Bot size={16} />}
              </div>
              <div className={`flex max-w-[80%] flex-col gap-1 ${msg.role === "user" ? "items-end" : "items-start"}`}>
                <div className={`rounded-lg px-4 py-2.5 text-sm ${msg.role === "user" ? "bg-brand-600 text-white" : "bg-ink-50 text-ink-800"}`}>
                  {msg.content}
                </div>
                {msg.sources && msg.sources.length > 0 && (
                  <p className="text-[11px] text-ink-400">Sources: {msg.sources.join(", ")}</p>
                )}
              </div>
            </div>
          ))}
          {ask.isPending && (
            <div className="flex gap-3">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-100 text-brand-700">
                <Bot size={16} />
              </div>
              <div className="rounded-lg bg-ink-50 px-4 py-2.5 text-sm text-ink-500 flex items-center gap-2">
                <Loader2 size={14} className="animate-spin" /> Thinking...
              </div>
            </div>
          )}
          {error && (
            <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      <form onSubmit={handleSend} className="mt-4 flex gap-2">
        <input
          className="input flex-1"
          placeholder="e.g., How many annual leave days do I get?"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={ask.isPending}
        />
        <Button type="submit" disabled={!input.trim() || ask.isPending}>
          <Send size={16} /> Send
        </Button>
      </form>
    </div>
  );
}