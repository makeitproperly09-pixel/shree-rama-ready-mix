import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ContactFab } from "@/components/site/ContactFab";
import { contact, mailHrefFilled } from "@/lib/site";

// The floating mail button opens a compact card showing the email address, an opening note,
// and links pre-filled with the enquiry template so visitors can write with key project details.
describe("Floating mail button", () => {
  it("opens a card showing the email address, opening note, and pre-filled enquiry link", () => {
    render(<ContactFab />);

    fireEvent.click(screen.getByRole("button", { name: "Email us" }));

    const card = screen.getByRole("dialog", { name: "Email us" });
    expect(card.textContent).toContain(contact.email);
    expect(card.textContent).toContain("Planning your next pour?");

    const writeLink = screen.getByRole("link", { name: /Write to us/i });
    expect(writeLink.getAttribute("href")).toBe(mailHrefFilled);
    expect(mailHrefFilled).toContain("mailto:sales@shreeramarmc.com");
    expect(mailHrefFilled).toContain("subject=Enquiry%20-%20Shree%20Rama%20Ready%20Mix%20Concrete");
    // The enquiry template asks for the details the plant needs to quote.
    for (const field of [
      "Site location",
      "Grade needed",
      "Quantity in cubic metres",
      "Pouring date and time",
      "Concrete pump needed",
      "Payment terms",
      "My phone number",
    ]) {
      expect(decodeURIComponent(mailHrefFilled)).toContain(field);
    }
  });

  it("does not print the email address on the page before the mail card is opened", () => {
    render(<ContactFab />);
    expect(document.body.textContent).not.toContain("sales@shreeramarmc.com");
  });

  it("keeps the two published phone numbers in the call card", () => {
    render(<ContactFab />);

    fireEvent.click(screen.getByRole("button", { name: "Call us" }));

    const card = screen.getByRole("dialog", { name: "Choose a number to call" });
    expect(card.textContent).toContain(contact.phones[0]);
    expect(card.textContent).toContain(contact.phones[1]);
  });

  it("places the mail button after the WhatsApp button", () => {
    const { container } = render(<ContactFab />);
    const labels = Array.from(container.querySelectorAll(".fab")).map((el) => el.getAttribute("aria-label"));
    expect(labels).toEqual(["Call us", "WhatsApp us", "Email us"]);
  });
});
