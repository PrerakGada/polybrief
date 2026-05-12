import type { Summary } from "@/lib/types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function SummaryCard({ summary, filenames }: { summary: Summary; filenames: Record<string, string>; }) {
  const readingMin = Math.max(1, Math.round(summary.word_count / 220));
  return (
    <Card>
      <CardContent className="p-6 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">{summary.label}</h3>
          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <span>{summary.word_count} words</span>
            <span>·</span>
            <span>{readingMin} min read</span>
          </div>
        </div>
        <div className="flex flex-wrap gap-1">
          {summary.members.map(m => (
            <Badge key={m} variant="outline" className="text-xs">{filenames[m] ?? m}</Badge>
          ))}
        </div>
        <p className="text-sm leading-relaxed whitespace-pre-wrap">{summary.abstractive_text}</p>
      </CardContent>
    </Card>
  );
}
