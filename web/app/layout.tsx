import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Complex People Population Model",
  description: "This isn't your grandma's census data map.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
