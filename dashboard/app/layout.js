import "./globals.css";

export const metadata = {
  title: "mlt-forge — MLT-XML benchmark",
  description: "MLT-XML compiler with a render-in-the-loop oracle.",
};

export default function RootLayout({ children }) {
  return (<html lang="en"><body>{children}</body></html>);
}
