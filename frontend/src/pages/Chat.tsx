import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Send } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { chat, getJob, listGenerators, listMessages } from "@/lib/api";
import CitationBadge from "@/components/CitationBadge";

export default function Chat() {
  const { id = "" } = useParams();
  const [question, setQuestion] = useState("");
  const [generator, setGenerator] = useState("flan-t5");
  const scrollRef = useRef<HTMLDivElement>(null);

  const job = useQuery({ queryKey: ["job", id], queryFn: () => getJob(id) });
  const gens = useQuery({ queryKey: ["generators"], queryFn: listGenerators });
  const msgs = useQuery({ queryKey: ["messages", id], queryFn: () => listMessages(id) });
  const filenames = Object.fromEntries((job.data?.documents ?? []).map(d => [d.id, d.filename]));

  const mut = useMutation({
    mutationFn: ({ q, g }: { q: string; g: string }) => chat(id, q, g),
    onSuccess: () => { setQuestion(""); msgs.refetch(); },
  });

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [msgs.data]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Chat with your documents</h1>
        <select
          className="border border-border rounded-md px-2 py-1 text-sm bg-background"
          value={generator}
          onChange={(e) => setGenerator(e.target.value)}
        >
          {(gens.data ?? []).map(g => (
            <option key={g.id} value={g.id} disabled={!g.available}>
              {g.label}{g.available ? "" : " (unavailable)"}
            </option>
          ))}
        </select>
      </div>

      <Card>
        <CardContent ref={scrollRef as any} className="p-4 space-y-4 max-h-[60vh] overflow-y-auto">
          {(msgs.data ?? []).map((m: any) => (
            <div key={m.id} className={m.role === "user" ? "text-right" : ""}>
              <div className={`inline-block max-w-[80%] rounded-lg px-3 py-2 text-sm ${m.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
                <div className="whitespace-pre-wrap">{m.content}</div>
                {m.role === "assistant" && Array.isArray(m.citations) && m.citations.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {m.citations.map((c: any, i: number) => <CitationBadge key={i} c={c} filenames={filenames} />)}
                  </div>
                )}
              </div>
            </div>
          ))}
          {mut.isPending && <div className="text-sm text-muted-foreground">Thinking…</div>}
        </CardContent>
      </Card>

      <form
        className="flex items-center gap-2"
        onSubmit={(e) => { e.preventDefault(); if (question.trim()) mut.mutate({ q: question.trim(), g: generator }); }}
      >
        <Input
          placeholder="Ask a question about your documents…"
          value={question} onChange={(e) => setQuestion(e.target.value)}
          disabled={mut.isPending}
        />
        <Button type="submit" disabled={mut.isPending || !question.trim()}><Send className="h-4 w-4" /></Button>
      </form>
    </div>
  );
}
