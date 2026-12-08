import { ArrowUpRight, MessageCircle } from "lucide-react";
import { CabinToSkyFilmHero } from "@/components/ui/cabin-to-sky-film-hero";
import { ConversaCora } from "@/components/conversa-cora";
import { GaleriaCora } from "@/components/galeria-cora";

const mensagem = "Oi, Guiler! Gostaria de agendar uma demonstração da Cora para minha agência de viagens.";
const whatsapp = "https://wa.me/5511970349947?text=" + encodeURIComponent(mensagem);

export default function Home() {
  return <>
    <main>
      <CabinToSkyFilmHero />
      <section id="conversa" className="demo-layout" aria-labelledby="titulo-demo">
        <div className="demo-copy">
          <p className="demo-label"><MessageCircle size={16} aria-hidden /> Demonstração com dados fictícios</p>
          <h2 id="titulo-demo">Uma tarefa nas <em>mãos da Cora.</em></h2>
          <p className="lede">A reserva está no nome da hóspede. Quem comprou foi outra pessoa. Acompanhe a conversa e decida quando a Cora pode lançar a venda.</p>
          <a className="cta" href={whatsapp}>Solicitar demonstração <ArrowUpRight size={18} aria-hidden /></a>
        </div>
        <ConversaCora />
      </section>
      <GaleriaCora />
    </main>
    <footer><div><span>Cora Confere</span><a href="https://guiler.vercel.app/">Desenvolvido por Guiler</a></div></footer>
  </>;
}
