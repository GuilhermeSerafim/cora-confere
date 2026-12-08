"use client";

import { useState } from "react";
import { ArrowRight, RotateCcw } from "lucide-react";

const actions = ["Responder como equipe", "Aprovar lançamento fictício", "Rever conversa"];

export function ConversaCora() {
  const [step, setStep] = useState(0);
  return <div className="conversation">
    <div className="chat-head"><span className="monogram" aria-hidden>C</span><strong>Cora Confere</strong></div>
    <div className="thread">
      <div className="bubble team"><small>Equipe da agência</small><p>Cora, prepara a reserva da Ana Souza no Hotel Aurora. São três diárias, de 10 a 13 de janeiro, por R$ 840.</p></div>
      <div className="bubble"><small>Cora</small><p>Ana é a hóspede. Quem deve constar como comprador?</p></div>
      <div aria-live="polite" aria-relevant="additions">
        {step >= 1 && <>
          <div className="bubble team"><small>Equipe da agência</small><p>Paulo Souza comprou. Ana é a hóspede.</p></div>
          <div className="bubble"><small>Cora</small><dl>{[
            ["Comprador","Paulo Souza"], ["Hóspede","Ana Souza"], ["Hospedagem","Hotel Aurora"], ["Período","10 a 13 de janeiro · 3 diárias"], ["Total","R$ 840"],
          ].map(([field,value])=><div key={field}><dt>{field}</dt><dd>{value}</dd></div>)}</dl><p>Posso lançar assim?</p></div>
        </>}
        {step === 2 && <div className="receipt"><strong>Venda fictícia 1047</strong><p>Lançamento simulado no PaxPro. Paulo Souza consta como comprador e Ana Souza como hóspede.</p></div>}
      </div>
    </div>
    <button className="chat-action" onClick={() => setStep((step + 1) % actions.length)}>{actions[step]}{step === 2 ? <RotateCcw size={16}/> : <ArrowRight size={16}/>}</button>
  </div>;
}
