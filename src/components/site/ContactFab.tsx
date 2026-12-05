import { useEffect, useRef, useState } from "react";
import { ArrowRight, Phone, X } from "lucide-react";
import { contact, mailHrefFilled, telHref, waHref } from "@/lib/site";
import { MailMark } from "./MailMark";
import { WhatsAppMark } from "./WhatsAppMark";

type Panel = "wa" | "call" | "mail" | null;

// Floating enquiry trio: each button opens a compact card — Call and WhatsApp list both
// numbers, and Mail shows the email address with an opening prompt and pre-filled enquiry link.
export function ContactFab() {
  const [open, setOpen] = useState<Panel>(null);
  const root = useRef<HTMLDivElement>(null);
  const toggle = (p: Panel) => setOpen((o) => (o === p ? null : p));

  // Escape and any click outside the buttons closes whatever card is open.
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(null);
    };
    const onDown = (e: MouseEvent) => {
      if (!root.current?.contains(e.target as Node)) setOpen(null);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onDown);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onDown);
    };
  }, [open]);

  return (
    <div ref={root} className="fixed bottom-4 right-4 z-40 flex flex-col items-end gap-4 sm:bottom-6 sm:right-6">
      {open && (
        <div
          role="dialog"
          aria-label={open === "wa" ? "Choose a WhatsApp number" : open === "call" ? "Choose a number to call" : "Email us"}
          className="fab-panel"
        >
          <div className="mb-2 flex items-center justify-between gap-6">
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">
              {open === "wa" ? "WhatsApp us" : open === "call" ? "Call us" : "Email us"}
            </p>
            <button type="button" onClick={() => setOpen(null)} aria-label="Close" className="text-muted-foreground hover:text-primary">
              <X className="size-4" />
            </button>
          </div>
          {open === "mail" ? (
            <div>
              <a href={mailHrefFilled} className="fab-option text-sm font-semibold tracking-normal">
                <span className="icon-chip icon-chip-mail shrink-0">
                  <MailMark className="size-4" />
                </span>
                <span className="truncate">{contact.email}</span>
              </a>
              <div className="mt-2.5 rounded-xl border border-border/70 bg-sky-soft p-3">
                <p className="font-display text-sm font-bold leading-snug text-primary">
                  Planning your next pour?
                </p>
                <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                  Write to us for a quick quote, mix design and dispatch plan — key project details open ready to fill in.
                </p>
                <a href={mailHrefFilled} className="btn btn-accent btn-sm mt-3 w-full">
                  Write to us
                  <ArrowRight className="size-3.5" />
                </a>
              </div>
            </div>
          ) : (
            <ul className="grid gap-1">
              {contact.phones.map((p) => (
                <li key={p}>
                  <a
                    href={open === "wa" ? waHref(undefined, p) : telHref(p)}
                    {...(open === "wa" ? { target: "_blank", rel: "noopener noreferrer" } : {})}
                    className="fab-option"
                  >
                    <span className={`icon-chip ${open === "wa" ? "icon-chip-wa" : "icon-chip-call"}`}>
                      {open === "wa" ? <WhatsAppMark className="size-3.5" /> : <Phone className="size-3.5" strokeWidth={2.25} />}
                    </span>
                    <span>{p}</span>
                  </a>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      <button type="button" onClick={() => toggle("call")} aria-expanded={open === "call"} aria-label="Call us" title="Call now" className="fab fab-call">
        <Phone className="size-6 shrink-0" strokeWidth={2.25} />
      </button>
      <button
        type="button"
        onClick={() => toggle("wa")}
        aria-expanded={open === "wa"}
        aria-label="WhatsApp us"
        title="WhatsApp us"
        className="fab fab-whatsapp"
      >
        <WhatsAppMark className="size-6 shrink-0" />
      </button>
      <button
        type="button"
        onClick={() => toggle("mail")}
        aria-expanded={open === "mail"}
        aria-label="Email us"
        title="Email us"
        className="fab fab-mail"
      >
        <MailMark className="size-7.5 shrink-0" />
      </button>
    </div>
  );
}
