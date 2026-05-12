import { useEffect } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { getJob } from "@/lib/api";
import PipelineStages from "@/components/PipelineStages";

export default function JobPipeline() {
  const { id = "" } = useParams();
  const nav = useNavigate();
  const q = useQuery({
    queryKey: ["job", id],
    queryFn: () => getJob(id),
    refetchInterval: (query) => (query.state.data?.status === "ready" || query.state.data?.status === "failed" ? false : 500),
  });

  useEffect(() => {
    if (q.data?.status === "ready") nav(`/jobs/${id}/results`, { replace: true });
  }, [q.data?.status, id, nav]);

  if (q.isLoading) return <div>Loading…</div>;
  if (q.isError) return <div className="text-destructive">{(q.error as Error).message}</div>;
  const job = q.data!;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Processing {job.n_docs} document{job.n_docs !== 1 && "s"}</h1>
          <div className="text-sm text-muted-foreground">Job {job.id}</div>
        </div>
        {job.status === "failed" && (
          <Button asChild variant="outline"><Link to="/">Start over</Link></Button>
        )}
      </div>
      <Card><CardContent className="p-6"><PipelineStages stages={job.stages} /></CardContent></Card>
      {job.status === "failed" && (
        <div className="text-sm text-destructive">{job.error ?? "pipeline failed"}</div>
      )}
    </div>
  );
}
