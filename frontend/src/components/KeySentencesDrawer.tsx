import type { Summary } from "@/lib/types";
import { Drawer, DrawerContent, DrawerHeader, DrawerTitle, DrawerTrigger } from "@/components/ui/drawer";
import { Button } from "@/components/ui/button";

export default function KeySentencesDrawer({ summaries }: { summaries: Summary[] }) {
  return (
    <Drawer>
      <DrawerTrigger asChild>
        <Button variant="outline" size="sm">View extracted key sentences</Button>
      </DrawerTrigger>
      <DrawerContent>
        <DrawerHeader>
          <DrawerTitle>Sentences selected by TextRank (before BART rewrite)</DrawerTitle>
        </DrawerHeader>
        <div className="px-6 pb-6 space-y-6 max-h-[60vh] overflow-y-auto">
          {summaries.map(s => (
            <div key={s.cluster_id} className="space-y-2">
              <div className="font-medium">{s.label}</div>
              <ul className="list-disc list-inside text-sm space-y-1 text-muted-foreground">
                {s.extractive_sentences.map((sent, i) => <li key={i}>{sent}</li>)}
              </ul>
            </div>
          ))}
        </div>
      </DrawerContent>
    </Drawer>
  );
}
