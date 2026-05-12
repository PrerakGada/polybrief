import { useMemo } from "react";
import type { RelevancePair } from "@/lib/types";

interface Props {
  docs: { id: string; filename: string }[];
  pairs: RelevancePair[];
}

export default function SimilarityHeatmap({ docs, pairs }: Props) {
  const matrix = useMemo(() => {
    const idIndex = Object.fromEntries(docs.map((d, i) => [d.id, i]));
    const n = docs.length;
    const m: { score: number; same: boolean | null }[][] = Array.from({ length: n }, () =>
      Array.from({ length: n }, () => ({ score: 1, same: true })),
    );
    for (const p of pairs) {
      const i = idIndex[p.doc_a], j = idIndex[p.doc_b];
      if (i == null || j == null) continue;
      m[i][j] = { score: p.weighted_score, same: p.final_same };
      m[j][i] = { score: p.weighted_score, same: p.final_same };
    }
    return m;
  }, [docs, pairs]);

  const shade = (score: number) => {
    const clamped = Math.max(0, Math.min(1, score));
    const hue = 200;
    const sat = 80;
    const light = 95 - clamped * 50;
    return `hsl(${hue} ${sat}% ${light}%)`;
  };

  return (
    <div className="overflow-x-auto">
      <table className="border-separate border-spacing-0">
        <thead>
          <tr>
            <th></th>
            {docs.map((d) => (
              <th key={d.id} className="px-2 py-1 text-xs font-normal text-muted-foreground rotate-[-30deg] origin-left whitespace-nowrap">
                {d.filename}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {docs.map((dRow, i) => (
            <tr key={dRow.id}>
              <td className="pr-2 text-xs text-right text-muted-foreground">{dRow.filename}</td>
              {docs.map((dCol, j) => {
                const cell = matrix[i][j];
                return (
                  <td
                    key={dCol.id}
                    title={`${dRow.filename} vs ${dCol.filename}\nweighted=${cell.score.toFixed(3)}${cell.same !== null ? `\nvote: ${cell.same ? "same" : "different"}` : ""}`}
                    className="w-10 h-10 border border-border text-[10px] text-center align-middle"
                    style={{ backgroundColor: shade(cell.score) }}
                  >
                    {i === j ? "" : cell.score.toFixed(2)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
