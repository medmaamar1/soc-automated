import '../styles/globals.css';
import Layout from '../components/shared/Layout';

export const metadata = {
  title: 'SOC Automated Platform',
  description: 'AI-Powered Security Operations Center',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="body-font">
        <Layout>{children}</Layout>
      </body>
    </html>
  );
}
