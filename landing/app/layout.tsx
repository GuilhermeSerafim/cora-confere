import type { Metadata } from "next";
import "./globals.css";

const title = "Cora Confere | Agente de IA para agências de viagens";
const description = "Conheça a Cora, acompanhe uma tarefa da sua agência de viagens e solicite uma demonstração.";
const deploymentHost = process.env.VERCEL_PROJECT_PRODUCTION_URL || process.env.VERCEL_URL;
const localPort = process.env.PORT || (process.env.NODE_ENV === "development" ? "3000" : "4173");
const siteUrl = new URL(process.env.SITE_URL || (deploymentHost ? `https://${deploymentHost}` : `http://127.0.0.1:${localPort}`));
const socialImage = {
  url: new URL("/marca/cora-confere-social.jpg", siteUrl),
  alt: "Cora Confere, agente de IA para agências de viagens. Pela janela da cabine, vê-se o céu sobre as nuvens.",
  width: 1200,
  height: 630,
  type: "image/jpeg",
};

export const metadata: Metadata = {
  metadataBase: siteUrl,
  title,
  description,
  openGraph: {
    type: "website",
    siteName: "Cora Confere",
    locale: "pt_BR",
    url: siteUrl,
    title,
    description,
    images: [socialImage],
  },
  twitter: {
    card: "summary_large_image",
    title,
    description,
    images: [socialImage],
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pt-BR"><body>{children}</body></html>;
}
