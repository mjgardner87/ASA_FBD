import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'ASDEFCON Platform',
  description: 'Digital Contract Assembly Platform for Australian Defence',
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
