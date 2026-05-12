import type { DocStats } from "@/lib/types";
import { Card, CardContent } from "@/components/ui/card";

export default function DocStatsPanel({ stats }: { stats: DocStats[] }) {
  return (
    <Card>
      <CardContent className="p-6">
        <h3 className="font-semibold mb-4">Document statistics</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {stats.map(s => (
            <div key={s.doc_id} className="border border-border rounded-md p-3 text-sm">
              <div className="font-medium truncate">{s.filename}</div>
              <div className="text-xs text-muted-foreground mt-1">
                {s.n_words} words · {s.n_sentences} sentences · {(s.file_size_bytes / 1024).toFixed(0)} KB
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
