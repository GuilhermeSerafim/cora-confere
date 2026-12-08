import { AirplaneWindowGallery, type WindowItem } from "./ui/airplane-window-gallery";

const caso: WindowItem[] = [
  {src:"/janelas/hotel.jpg", title:"Pedido", alt:"Hotel cercado de jardins e piscina.", caption:"Ana Souza · Hotel Aurora · 10 a 13 de janeiro."},
  {src:"/janelas/quarto.jpg", title:"Revisão", alt:"Quarto de hotel com cama preparada.", caption:"A equipe identifica Paulo como comprador e Ana como hóspede."},
  {src:"/janelas/recepcao.jpg", title:"Venda conferida", alt:"Interior de uma acomodação de hotel.", caption:"Após a aprovação, a venda fictícia 1047 reúne as três diárias e o total de R$ 840."},
];

export function GaleriaCora() {
  return <section id="galeria" className="gallery-section" aria-labelledby="gallery-heading">
    <div className="section-inner"><h2 id="gallery-heading">Uma reserva, <em>três perspectivas.</em></h2>
    <p className="gallery-intro">Abra as janelas para rever o caso.</p>
    <AirplaneWindowGallery items={caso} windows={3} autoplay={false} className="cora-windows" /></div>
  </section>;
}
