import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { getResult } from "@/lib/api";
import SimilarityHeatmap from "@/components/SimilarityHeatmap";
import MethodBreakdownTable from "@/components/MethodBreakdownTable";
import SummaryCard from "@/components/SummaryCard";
import KeySentencesDrawer from "@/components/KeySentencesDrawer";
import DocStatsPanel from "@/components/DocStatsPanel";

export default function Results() {
  const { id = "" } = useParams();
  const q = useQuery({ queryKey: ["result", id], queryFn: () => getResult(id) });

  if (q.isLoading) return <div>Loading…</div>;
  if (q.isError) return <div className="text-destructive">{(q.error as Error).message}</div>;
  const r = q.data!;
  const docs = r.job.documents.map(d => ({ id: d.id, filename: d.filename }));
  const filenames = Object.fromEntries(r.job.documents.map(d => [d.id, d.filename]));
  const heading = r.job.n_clusters <= 1
    ? "All documents share a topic — combined summary"
    : `${r.job.n_clusters} distinct topics detected — per-cluster summaries`;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">{heading}</h1>
          <div className="text-sm text-muted-foreground">Job {r.job.id} · {r.job.n_docs} documents</div>
        </div>
        <div className="flex items-center gap-2">
          <KeySentencesDrawer summaries={r.summaries} />
          <Button asChild><Link to={`/jobs/${id}/chat`}>Ask questions →</Link></Button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {r.summaries.map(s => <SummaryCard key={s.cluster_id} summary={s} filenames={filenames} />)}
      </div>

      {r.pairs.length > 0 && (
        <Tabs defaultValue="heatmap">
          <TabsList>
            <TabsTrigger value="heatmap">Similarity heatmap</TabsTrigger>
            <TabsTrigger value="table">Per-method breakdown</TabsTrigger>
          </TabsList>
          <TabsContent value="heatmap">
            <Card><CardContent className="p-6"><SimilarityHeatmap docs={docs} pairs={r.pairs} /></CardContent></Card>
          </TabsContent>
          <TabsContent value="table">
            <Card><CardContent className="p-6"><MethodBreakdownTable pairs={r.pairs} filenames={filenames} /></CardContent></Card>
          </TabsContent>
        </Tabs>
      )}

      <DocStatsPanel stats={r.doc_stats} />
    </div>
  );
}
