import { describe, expect, it, vi } from "vitest";
import { companyProfile, shareCompanyProfile } from "@/lib/company-profile";

const url = `https://www.shreeramareadymixconcrete.com${companyProfile.url}`;
const file = new File(["%PDF-1.4"], companyProfile.filename, { type: "application/pdf" });

describe("company profile delivery", () => {
  it("shares the PDF itself in full quality when file sharing is supported", async () => {
    const share = vi.fn(async (_data: ShareData) => {});
    expect(await shareCompanyProfile(file, url, { share, canShare: () => true })).toBe("file-shared");
    expect(share).toHaveBeenCalledWith({ files: [file], title: companyProfile.title, text: "Our company profile" });
    expect(share.mock.calls[0]?.[0].files?.[0]?.type).toBe("application/pdf");
  });
  it("shares a direct PDF link when the device cannot share files", async () => {
    const share = vi.fn(async (_data: ShareData) => {});
    expect(await shareCompanyProfile(file, url, { share, canShare: () => false })).toBe("link-shared");
    expect(share.mock.calls[0]?.[0].url).toBe(url);
  });
  it("copies a direct PDF link on browsers without a share menu", async () => {
    const writeText = vi.fn(async (_text: string) => {});
    expect(await shareCompanyProfile(file, url, { clipboard: { writeText } })).toBe("copied");
    expect(writeText).toHaveBeenCalledWith(url);
  });
  it("does not fall back or download after a cancelled share", async () => {
    const share = vi.fn(async () => { throw new DOMException("Cancelled", "AbortError"); });
    const writeText = vi.fn(async (_text: string) => {});
    expect(await shareCompanyProfile(file, url, { share, canShare: () => true, clipboard: { writeText } })).toBe("cancelled");
    expect(share).toHaveBeenCalledTimes(1);
    expect(writeText).not.toHaveBeenCalled();
  });
  it("falls back to a direct PDF link when file sharing is rejected", async () => {
    const share = vi.fn<(data: ShareData) => Promise<void>>();
    share.mockRejectedValueOnce(new DOMException("Unsupported", "NotAllowedError")).mockResolvedValueOnce();
    expect(await shareCompanyProfile(file, url, { share, canShare: () => true })).toBe("link-shared");
    expect(share.mock.calls[1]?.[0].url).toBe(url);
  });
});