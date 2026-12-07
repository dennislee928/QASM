import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "QASM — PQC Teaching Lab",
  description:
    "Educational demo for post-quantum cryptography lattice visualization",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-TW">
      <body>{children}</body>
    </html>
  );
}
