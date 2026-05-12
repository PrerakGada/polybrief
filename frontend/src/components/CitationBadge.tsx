import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import type { ChatCitation } from "@/lib/types";

export default function CitationBadge({ c, filenames }: { c: ChatCitation; filenames: Record<string, string>; }) {
  const [open, setOpen] = useState(false);
  return (
    <TooltipProvider>
      <Tooltip open={open} onOpenChange={setOpen}>
        <TooltipTrigger asChild>
          <Badge variant="secondary" className="cursor-pointer mr-1">
            [{filenames[c.doc_id] ?? c.doc_id}{c.page != null ? `, p.${c.page}` : ""}]
          </Badge>
        </TooltipTrigger>
        <TooltipContent className="max-w-md text-xs">
          {c.chunk_text}
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
