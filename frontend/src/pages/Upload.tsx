import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { Upload as UploadIcon, FileText, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { uploadJob } from "@/lib/api";
import { cn } from "@/lib/utils";

const ACCEPT = ".pdf,.docx,.txt";

export default function Upload() {
  const [files, setFiles] = useState<File[]>([]);
  const [dragOver, setDragOver] = useState(false);
  const nav = useNavigate();

  const mut = useMutation({
    mutationFn: uploadJob,
    onSuccess: (id) => nav(`/jobs/${id}`),
  });

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const dropped = Array.from(e.dataTransfer.files);
    setFiles((f) => [...f, ...dropped]);
  }, []);

  const remove = (idx: number) => setFiles((f) => f.filter((_, i) => i !== idx));
  const totalBytes = files.reduce((a, f) => a + f.size, 0);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Summarize documents</h1>
        <p className="text-muted-foreground mt-1">
          Upload PDFs, Word, or text files. PolyBrief detects whether they share a topic and produces one combined summary or per-cluster summaries.
        </p>
      </div>

      <Card
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
        className={cn("border-dashed border-2 transition-colors", dragOver && "border-primary bg-accent/30")}
      >
        <CardContent className="flex flex-col items-center py-12 gap-3">
          <UploadIcon className="h-10 w-10 text-muted-foreground" />
          <div className="text-center">
            <div className="font-medium">Drag and drop files here</div>
            <div className="text-sm text-muted-foreground">or</div>
          </div>
          <label className="inline-block">
            <input
              type="file" accept={ACCEPT} multiple className="hidden"
              onChange={(e) => setFiles((f) => [...f, ...Array.from(e.target.files ?? [])])}
            />
            <span className="inline-flex items-center justify-center rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:opacity-90 cursor-pointer">Browse</span>
          </label>
          <div className="text-xs text-muted-foreground">PDF, DOCX, TXT · max 50MB per file · 200MB total</div>
        </CardContent>
      </Card>

      {files.length > 0 && (
        <Card>
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <div className="font-medium">{files.length} file{files.length !== 1 && "s"} · {(totalBytes / 1024 / 1024).toFixed(1)} MB</div>
              <Button variant="ghost" size="sm" onClick={() => setFiles([])}>Clear</Button>
            </div>
            <div className="divide-y divide-border">
              {files.map((f, i) => (
                <div key={i} className="flex items-center justify-between py-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <FileText className="h-4 w-4 text-muted-foreground shrink-0" />
                    <span className="truncate text-sm">{f.name}</span>
                    <span className="text-xs text-muted-foreground shrink-0">({(f.size / 1024).toFixed(0)} KB)</span>
                  </div>
                  <Button variant="ghost" size="icon" onClick={() => remove(i)} aria-label="remove">
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      <div className="flex items-center gap-3">
        <Button disabled={files.length === 0 || mut.isPending} onClick={() => mut.mutate(files)}>
          {mut.isPending ? "Uploading..." : "Analyze"}
        </Button>
        {mut.isError && <span className="text-sm text-destructive">{(mut.error as Error).message}</span>}
      </div>
    </div>
  );
}
