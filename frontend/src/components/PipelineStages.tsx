import { motion } from "framer-motion";
import { Check, Circle, Loader2, X } from "lucide-react";
import type { Stage } from "@/lib/types";
import { cn } from "@/lib/utils";

const ORDER: Stage["stage"][] = ["parsing", "relevance", "clustering", "summarizing", "indexing"];
const LABELS: Record<Stage["stage"], string> = {
  parsing: "Parsing documents",
  relevance: "Relevance ensemble",
  clustering: "Clustering",
  summarizing: "Summarizing",
  indexing: "Indexing for RAG",
};

export default function PipelineStages({ stages }: { stages: Stage[] }) {
  const byName: Record<string, Stage | undefined> = Object.fromEntries(stages.map(s => [s.stage, s]));
  return (
    <ol className="space-y-3">
      {ORDER.map((name) => {
        const s = byName[name];
        const status = s?.status ?? "pending";
        return (
          <li key={name} className="flex items-start gap-3">
            <StatusIcon status={status} />
            <div className="flex-1">
              <div className={cn("font-medium", status === "running" && "text-primary")}>
                {LABELS[name]}
              </div>
              {s?.detail && <div className="text-sm text-muted-foreground">{s.detail}</div>}
              {status === "running" && (
                <motion.div
                  className="h-1 bg-primary/30 rounded-full overflow-hidden mt-1"
                  initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                >
                  <motion.div
                    className="h-full bg-primary"
                    animate={{ x: ["-100%", "100%"] }}
                    transition={{ repeat: Infinity, duration: 1.4, ease: "easeInOut" }}
                    style={{ width: "40%" }}
                  />
                </motion.div>
              )}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

function StatusIcon({ status }: { status: Stage["status"] }) {
  if (status === "done") return <Check className="h-5 w-5 text-emerald-500 mt-0.5" />;
  if (status === "running") return <Loader2 className="h-5 w-5 text-primary animate-spin mt-0.5" />;
  if (status === "failed") return <X className="h-5 w-5 text-destructive mt-0.5" />;
  return <Circle className="h-5 w-5 text-muted-foreground mt-0.5" />;
}
