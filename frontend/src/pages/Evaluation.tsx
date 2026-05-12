import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { getEval, listDatasets, runEval } from "@/lib/api";
import type { EvalResult } from "@/lib/types";

export default function Evaluation() {
  const [dataset, setDataset] = useState("mini_news");
  const [runId, setRunId] = useState<string | null>(null);

  const ds = useQuery({ queryKey: ["datasets"], queryFn: listDatasets });
  const result = useQuery<EvalResult>({
    queryKey: ["eval", runId],
    queryFn: () => getEval(runId!),
    enabled: !!runId,
    refetchInterval: (q) => (q.state.data?.status === "done" ? false : 1000),
  });
  const mut = useMutation({
    mutationFn: () => runEval(dataset),
    onSuccess: (id) => setRunId(id),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">ROUGE evaluation</h1>
        <p className="text-muted-foreground">Run the summarizer over a bundled dataset and score it against reference summaries.</p>
      </div>

      <Card>
        <CardContent className="p-6 flex items-end gap-3">
          <div>
            <label className="text-xs text-muted-foreground">Dataset</label>
            <select
              className="block border border-border rounded-md px-2 py-1 text-sm bg-background"
              value={dataset} onChange={(e) => setDataset(e.target.value)}
            >
              {(ds.data ?? []).map(d => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <Button disabled={mut.isPending || !!(result.data && result.data.status === "running")} onClick={() => mut.mutate()}>
            {(result.data?.status === "running" || mut.isPending) ? "Running…" : "Run evaluation"}
          </Button>
        </CardContent>
      </Card>

      {result.data && (
        <Card>
          <CardContent className="p-6 space-y-4">
            {result.data.status !== "done" && <div className="text-sm text-muted-foreground">Status: {result.data.status}</div>}
            {result.data.status === "done" && (
              <>
                <div className="grid grid-cols-3 gap-4">
                  <Stat label="ROUGE-1" value={result.data.rouge1} />
                  <Stat label="ROUGE-2" value={result.data.rouge2} />
                  <Stat label="ROUGE-L" value={result.data.rougeL} />
                </div>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Doc</TableHead>
                      <TableHead className="text-right">R-1</TableHead>
                      <TableHead className="text-right">R-2</TableHead>
                      <TableHead className="text-right">R-L</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(result.data.per_doc ?? []).map(p => (
                      <TableRow key={p.id}>
                        <TableCell>{p.id}</TableCell>
                        <TableCell className="text-right tabular-nums">{p.rouge1.toFixed(3)}</TableCell>
                        <TableCell className="text-right tabular-nums">{p.rouge2.toFixed(3)}</TableCell>
                        <TableCell className="text-right tabular-nums">{p.rougeL.toFixed(3)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number | null }) {
  return (
    <div className="border border-border rounded-md p-4">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="text-2xl font-semibold tabular-nums">{value == null ? "—" : value.toFixed(3)}</div>
    </div>
  );
}
