import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Cora Confere | Agente de IA para agências de viagens",
  description: "Conheça a Cora, acompanhe uma tarefa da sua agência de viagens e solicite uma demonstração.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pt-BR"><body>{children}</body></html>;
}
