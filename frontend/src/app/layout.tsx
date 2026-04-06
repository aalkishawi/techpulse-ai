import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "@/styles/globals.css";
import { Providers } from "@/components/providers";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "TechPulse AI - Fortress NetGuard",
    template: "%s | TechPulse AI",
  },
  description:
    "Autonomous technology intelligence platform by Fortress NetGuard. Monitor breakthroughs, analyze trends, and generate content at scale.",
  keywords: [
    "technology intelligence",
    "AI analysis",
    "content generation",
    "tech monitoring",
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`dark ${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="min-h-screen bg-navy-950 font-sans antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
