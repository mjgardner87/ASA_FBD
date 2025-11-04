import type { Metadata } from 'next';
import { Inter, JetBrains_Mono } from 'next/font/google';
import './globals.css';
import CommandBar from '@/components/CommandBar';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-jetbrains-mono',
  display: 'swap',
});

export const metadata: Metadata = {
  title: 'ASDEFCON Platform',
  description: 'Digital Contract Assembly Platform for Australian Defence',
  keywords: [
    'ASDEFCON',
    'Defence',
    'Contract Management',
    'Digital Platform',
    'Australian Defence',
  ],
  authors: [{ name: 'ASDEFCON Team' }],
  viewport: {
    width: 'device-width',
    initialScale: 1,
    maximumScale: 1,
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="font-sans antialiased">
        <CommandBar />
        {children}
      </body>
    </html>
  );
}
