import type { RelevancePair } from "@/lib/types";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";

interface Props { pairs: RelevancePair[]; filenames: Record<string, string>; }

export default function MethodBreakdownTable({ pairs, filenames }: Props) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Pair</TableHead>
          <TableHead className="text-right">M1 (BERT)</TableHead>
          <TableHead className="text-right">M2 (TF-IDF)</TableHead>
          <TableHead className="text-right">M3 (LDA)</TableHead>
          <TableHead className="text-right">Votes</TableHead>
          <TableHead>Decision</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {pairs.map((p, i) => (
          <TableRow key={i}>
            <TableCell className="text-sm">
              <div className="truncate max-w-[18rem]">{filenames[p.doc_a]} ↔ {filenames[p.doc_b]}</div>
            </TableCell>
            <TableCell className="text-right tabular-nums">{p.m1_score.toFixed(3)}</TableCell>
            <TableCell className="text-right tabular-nums">{p.m2_score.toFixed(3)}</TableCell>
            <TableCell className="text-right tabular-nums">{p.m3_score.toFixed(3)}</TableCell>
            <TableCell className="text-right tabular-nums">{p.votes_same}/3</TableCell>
            <TableCell>
              <Badge variant={p.final_same ? "default" : "secondary"}>
                {p.final_same ? "Same topic" : "Different"}
              </Badge>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
