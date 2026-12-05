import { useState } from "react";
import { ChevronLeft, ChevronRight, Download, ExternalLink, FileText, Share2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { companyProfile, shareCompanyProfile } from "@/lib/company-profile";
import preview from "@/lib/company-profile-pages.json";

const notes: Record<string, string> = {
  "file-shared": "Company profile shared.",
  "link-shared": "PDF link shared.",
  copied: "PDF link copied — ready to share.",
  unavailable: "Sharing is unavailable in this browser. You can download the PDF instead.",
};

export function CompanyProfile() {
  const [file, setFile] = useState<File | null>(null);
  const [preparing, setPreparing] = useState(false);
  const [sharing, setSharing] = useState(false);
  const [page, setPage] = useState(0);
  const [note, setNote] = useState("");
  const currentPage = preview.pages[page];

  const prepare = (open: boolean) => {
    if (!open) return;
    setNote("");
    if (file || preparing) return;
    setPreparing(true);
    fetch(companyProfile.url)
      .then(async (response) => {
        if (!response.ok) throw new Error("PDF unavailable");
        const blob = await response.blob();
        setFile(new File([blob], companyProfile.filename, { type: "application/pdf" }));
      })
      .catch(() => setNote("The PDF could not be prepared for sharing. Please try reopening the profile."))
      .finally(() => setPreparing(false));
  };

  const share = async () => {
    setSharing(true);
    setNote("");
    try {
      const result = await shareCompanyProfile(file, new URL(companyProfile.url, window.location.origin).href);
      setNote(notes[result] ?? "");
    } finally {
      setSharing(false);
    }
  };

  const download = async () => {
    // The PDF is ready before the click, preserving iOS user activation.
    // The ordinary same-origin link below remains the universal fallback.
    if (file && matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) {
      try {
        await navigator.share({ files: [file], title: companyProfile.title });
        return;
      } catch (error) {
        if ((error as DOMException).name === "AbortError") return;
      }
    }
    const link = document.createElement("a");
    link.href = companyProfile.url;
    link.download = companyProfile.filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <Dialog onOpenChange={prepare}>
      <DialogTrigger asChild>
        <Button variant="link" className="group mt-6 h-auto justify-start gap-3 p-0 font-semibold no-underline hover:no-underline">
          <span className="grid size-12 shrink-0 place-items-center rounded-full border border-border bg-card text-accent shadow-sm transition-colors group-hover:bg-accent group-hover:text-accent-foreground">
            <FileText className="!size-5" aria-hidden="true" />
          </span>
          Company Profile PDF
        </Button>
      </DialogTrigger>
      <DialogContent className="flex max-h-[calc(100dvh-1.5rem)] w-[calc(100vw-1.5rem)] max-w-3xl flex-col gap-3 overflow-y-auto rounded-2xl p-4 sm:p-6">
        <div className="pr-6">
          <DialogTitle className="text-xl font-bold text-primary">Company Profile</DialogTitle>
          <DialogDescription className="mt-1 text-sm">Shree Rama Ready Mix Concrete</DialogDescription>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button onClick={download} className="btn btn-sm btn-dark"><Download />Download PDF</Button>
          <Button onClick={share} disabled={preparing || sharing} variant="outline" className="btn btn-sm btn-outline"><Share2 />{preparing ? "Preparing…" : sharing ? "Sharing…" : "Share"}</Button>
          <Button asChild variant="outline" className="btn btn-sm btn-outline"><a href={companyProfile.url} target="_blank" rel="noopener noreferrer"><ExternalLink />Open PDF</a></Button>
        </div>
        {note && <p role="status" className="text-sm text-muted-foreground">{note}</p>}
        <div className="flex items-center justify-center gap-4 border-y border-border py-2">
          <Button variant="ghost" size="icon" title="Previous page" aria-label="Previous page" disabled={page === 0} onClick={() => setPage((value) => value - 1)}><ChevronLeft /></Button>
          <span className="min-w-24 text-center text-sm tabular-nums text-muted-foreground">Page {page + 1} of {preview.pageCount}</span>
          <Button variant="ghost" size="icon" title="Next page" aria-label="Next page" disabled={page === preview.pageCount - 1} onClick={() => setPage((value) => value + 1)}><ChevronRight /></Button>
        </div>
        {currentPage && <a href={companyProfile.url} target="_blank" rel="noopener noreferrer" aria-label="Open company profile PDF in full size" className="block min-h-0 overflow-y-auto rounded-lg border border-border bg-card"><img key={currentPage.number} src={currentPage.url} alt={`Company profile — page ${currentPage.number}`} width={1061} height={1500} className="h-auto w-full" /></a>}
      </DialogContent>
    </Dialog>
  );
}