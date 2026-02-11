export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui", margin: 20 }}>
        <h2>Sports Live + Predictions (Hobby MVP)</h2>
        <div style={{ opacity: 0.7, marginBottom: 14 }}>
          For entertainment & informational purposes only.
        </div>
        {children}
      </body>
    </html>
  );
}
