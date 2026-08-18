import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "VERIDIAN — AI Information Verification & Intelligence",
  description: "Evidence, traced. Information, understood. Enterprise research workstation for claim decomposition, source provenance, evidence retrieval, and grounded synthesis.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased min-h-screen">
        {children}
      </body>
    </html>
  );
}
