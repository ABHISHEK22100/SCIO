"use client";

import { FormEvent, useState } from "react";
import { Sparkles } from "lucide-react";
import { ErrorState, PageHeader } from "@/components/ui";
import { apiPost } from "@/lib/api";

type Reply = {
  answer: string;
  mode: string;
  citations: { id: string; title: string }[];
};

const PROMPTS = [
  "What was the on-time delivery rate?",
  "Which demand model won the holdout?",
  "Why is Health Beauty on the restock list?",
  "What are the limits of the delay model?",
];

export default function CopilotPage() {
  const [question, setQuestion] = useState(PROMPTS[0]);
  const [reply, setReply] = useState<Reply | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function ask(event?: FormEvent, preset?: string) {
    event?.preventDefault();
    const text = (preset ?? question).trim();
    if (!text) return;
    setBusy(true);
    setError(null);
    try {
      const result = await apiPost<Reply>("/api/copilot", { question: text });
      setReply(result);
      setQuestion(text);
    } catch (err) {
      setError(err instanceof Error ? err.message : "The copilot did not answer");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageHeader
        kicker="Works without an API key"
        title="Ask the desk"
        insight="Answers are retrieved from the measured snapshot, model notes, and watchlist. If an LLM key is set, the same notes are passed to that model. Otherwise the reply stays extractive."
      />

      <div className="mb-4 flex flex-wrap gap-2">
        {PROMPTS.map((prompt) => (
          <button key={prompt} type="button" onClick={() => ask(undefined, prompt)} disabled={busy} className="btn btn-secondary">
            {prompt}
          </button>
        ))}
      </div>

      <form onSubmit={ask} className="card p-4">
        <label htmlFor="question" className="inline-flex items-center gap-2 text-sm text-muted">
          <span className="inline-flex h-7 w-7 items-center justify-center rounded-lg bg-purplesoft text-purple">
            <Sparkles size={14} />
          </span>
          Question
        </label>
        <textarea
          id="question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          rows={3}
          className="mt-2 w-full rounded-xl border border-line bg-canvas px-3 py-2 text-sm outline-none"
        />
        <button type="submit" disabled={busy} className="btn mt-3 bg-purple text-white dark:text-ink">
          {busy ? "Looking through the notes…" : "Ask"}
        </button>
      </form>

      {error ? <div className="mt-4"><ErrorState message={error} /></div> : null}

      {reply ? (
        <section className="card mt-4 p-5">
          <p className="text-xs uppercase tracking-[0.14em] text-purple">{reply.mode === "llm" ? "Model reply" : "Extractive reply"}</p>
          <p className="mt-3 text-base leading-7">{reply.answer}</p>
          {reply.citations.length ? (
            <ul className="mt-4 space-y-1 text-sm text-muted">
              {reply.citations.map((citation) => (
                <li key={citation.id}>Source: {citation.title}</li>
              ))}
            </ul>
          ) : null}
        </section>
      ) : null}
    </div>
  );
}
