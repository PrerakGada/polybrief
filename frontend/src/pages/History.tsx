import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { deleteJob, listJobs } from "@/lib/api";

export default function History() {
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ["jobs"], queryFn: listJobs });
  const del = useMutation({
    mutationFn: deleteJob,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["jobs"] }),
  });

  if (q.isLoading) return <div>Loading…</div>;
  const jobs = q.data ?? [];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">History</h1>
      {jobs.length === 0 && <div className="text-muted-foreground">No jobs yet — upload some documents to get started.</div>}
      <div className="grid gap-3">
        {jobs.map(j => (
          <Card key={j.id}>
            <CardContent className="p-4 flex items-center justify-between">
              <div className="space-y-1">
                <div className="font-medium">{j.documents.map(d => d.filename).slice(0, 3).join(", ") || j.id}</div>
                <div className="text-xs text-muted-foreground">
                  {j.n_docs} docs · {j.n_clusters} cluster{j.n_clusters !== 1 && "s"} · {new Date(j.created_at).toLocaleString()}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={j.status === "ready" ? "default" : j.status === "failed" ? "destructive" : "secondary"}>{j.status}</Badge>
                {j.status === "ready" && <Button asChild size="sm" variant="outline"><Link to={`/jobs/${j.id}/results`}>Open</Link></Button>}
                {j.status !== "ready" && j.status !== "failed" && <Button asChild size="sm" variant="outline"><Link to={`/jobs/${j.id}`}>View</Link></Button>}
                <Button size="icon" variant="ghost" onClick={() => del.mutate(j.id)}><Trash2 className="h-4 w-4" /></Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
