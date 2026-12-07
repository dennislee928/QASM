import type { Metadata } from "next";
import "./globals.css";
import { I18nProvider } from "@/lib/i18n/I18nProvider";

export const metadata: Metadata = {
  title: "QASM — PQC Teaching Lab",
  description:
    "Educational demo for post-quantum cryptography: lattice visualization, LWE lab, quiz / 後量子密碼學教學示範",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-TW">
      <body>
        <I18nProvider>{children}</I18nProvider>
      </body>
    </html>
  );
}
