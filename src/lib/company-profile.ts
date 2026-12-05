export const companyProfile = {
  url: "/downloads/Shree-Rama-Company-Profile.pdf",
  filename: "Shree-Rama-Company-Profile.pdf",
  title: "Shree Rama Ready Mix Concrete — Company Profile",
};

type Capabilities = {
  share?: Navigator["share"];
  canShare?: Navigator["canShare"];
  clipboard?: Pick<Clipboard, "writeText">;
};

export async function shareCompanyProfile(file: File | null, url: string, capabilities: Capabilities = navigator) {
  const details = { title: companyProfile.title, text: "Our company profile" };
  if (file && capabilities.share && capabilities.canShare?.({ files: [file] })) {
    try {
      await capabilities.share({ ...details, files: [file] });
      return "file-shared";
    } catch (error) {
      if ((error as DOMException).name === "AbortError") return "cancelled";
    }
  }
  if (capabilities.share) {
    try {
      await capabilities.share({ ...details, url });
      return "link-shared";
    } catch (error) {
      if ((error as DOMException).name === "AbortError") return "cancelled";
    }
  }
  try {
    if (!capabilities.clipboard?.writeText) return "unavailable";
    await capabilities.clipboard.writeText(url);
    return "copied";
  } catch {
    return "unavailable";
  }
}