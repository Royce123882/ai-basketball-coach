import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'AI Basketball Coach - Game Film Explainer',
  description: 'Get coach-like feedback on your basketball game footage. Upload your videos and receive structured analysis on decision-making, positioning, and shot selection.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <div className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100">
          <nav className="bg-white shadow-sm border-b border-gray-200">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div className="flex justify-between h-16">
                <div className="flex items-center">
                  <a href="/" className="flex items-center gap-2">
                    <span className="text-2xl">🏀</span>
                    <span className="font-bold text-xl text-gray-900">
                      AI Basketball Coach
                    </span>
                  </a>
                </div>
                <div className="flex items-center gap-4">
                  <a
                    href="/upload"
                    className="text-gray-600 hover:text-gray-900 font-medium"
                  >
                    Upload
                  </a>
                </div>
              </div>
            </div>
          </nav>
          <main>{children}</main>
        </div>
      </body>
    </html>
  );
}
