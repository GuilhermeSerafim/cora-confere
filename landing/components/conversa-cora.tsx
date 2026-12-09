"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import Image from "next/image";
import { BookOpen, CheckCheck, ClipboardCheck, FileText, Hotel, UserRoundCheck } from "lucide-react";
import { ChatComposer, type ComposerPhase, type Draft } from "@/components/ui/chat-composer";
import { StreamingText, ThinkingState, type ToolStep } from "@/components/ui/ai-thinking-and-tool-calls";
import "./conversa-cora.css";

const exampleReply = "Paulo Souza comprou. Ana é a hóspede.";
const reservation = [
  ["Hóspede", "Ana Souza"], ["Hospedagem", "Hotel Aurora"],
  ["Período", "10 a 13 de janeiro · 3 diárias"], ["Total", "R$ 840"],
];

interface Turn {
  id: number;
  message: Draft;
  kind: "review" | "register" | "clarify";
  buyer: string;
  steps: ToolStep[];
  completed: number;
  stopped: boolean;
  detailed: boolean;
}

function readBuyer(message: string) {
  const text = message.replace(/[👍✅✈️🙏]/gu, "").trim();
  // This local example accepts a name or the short reply suggested in the composer.
  const name = text.replace(/^(?:(?:o comprador|a compradora|quem comprou)\s*(?:é|foi|:)\s*|foi\s+)/iu, "")
    .replace(/\s+comprou[.!]?(?:\s+Ana é a hóspede[.!]?)?$/iu, "").replace(/[.!]$/, "").trim();
  if (/^(não|sim|oi|olá|quero|aprovar|pode|cancelar|quem|qual|preciso|anexo|reserva)\b/iu.test(name)) return "";
  return /^[\p{L}][\p{L}\p{M}'’-]*(?:\s+[\p{L}][\p{L}\p{M}'’-]*){0,6}$/u.test(name) ? name.replace(/\s+/g," ") : "";
}

function toolSteps(kind: Turn["kind"], buyer: string): ToolStep[] {
  if (kind === "review") return [
    {label:"Consultar reserva", detail:"Hotel Aurora · Ana Souza · 10 a 13 de janeiro.", icon:Hotel},
    {label:"Conferir comprador", detail:`Comprador: ${buyer}. Hóspede: Ana Souza. Total: R$ 840.`, icon:UserRoundCheck},
  ];
  if (kind === "register") return [
    {label:"Conferir aprovação", detail:`A equipe aprovou o lançamento de R$ 840 em nome de ${buyer}.`, icon:ClipboardCheck},
    {label:"Registrar venda", detail:"Venda 1047 preparada na demonstração local do CRM.", icon:BookOpen},
  ];
  return [];
}

function TurnMessages({ turn }: {turn: Turn}) {
  const done = !turn.stopped && turn.completed === turn.steps.length;
  return <>
    <div className="bubble team"><small>Equipe da agência</small>
      {turn.message.text && <p>{turn.message.text}</p>}
      {turn.message.files.map(file => <span className="sent-file" key={file.id}><FileText size={13} aria-hidden="true"/>{file.name}</span>)}
    </div>
    {turn.steps.length > 0 && <ThinkingState steps={turn.steps} completed={turn.completed} stopped={turn.stopped} detailed={turn.detailed}
      workingLabel={turn.kind === "review" ? "Conferindo a reserva…" : "Lançando a venda…"}/>}
    {done && turn.kind === "clarify" && <div className="bubble"><small>Cora</small>
      <p>{turn.message.files.length ? "O anexo acompanha a mensagem. " : ""}Para conferir esta reserva, envie o nome do comprador ou escolha um contato usando @.</p>
    </div>}
    {done && turn.kind === "review" && <div className="bubble"><small>Cora</small>
      <dl>{[["Comprador",turn.buyer], ...reservation].map(([field,value]) =>
        <div key={field}><dt>{field}</dt><dd>{value}</dd></div>)}</dl><StreamingText text="Posso lançar assim?"/>
    </div>}
    {done && turn.kind === "register" && <div className="receipt"><strong><CheckCheck size={17} aria-hidden="true"/>Venda 1047</strong>
      <StreamingText text={`Lançamento no seu CRM. ${turn.buyer} consta como comprador e Ana Souza como hóspede.`}/>
    </div>}
  </>;
}

export function ConversaCora() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState<Draft>({text: exampleReply, files: []});
  const [editing, setEditing] = useState(false);
  const [detailed, setDetailed] = useState(false);
  const log = useRef<HTMLDivElement>(null);
  const follow = useRef(true);
  const nextId = useRef(0);
  const last = turns.at(-1);
  const working = last && !last.stopped && last.completed < last.steps.length;
  const savedBuyer = turns.findLast(turn => turn.kind === "review" && !turn.stopped && turn.completed === turn.steps.length)?.buyer;
  const phase: ComposerPhase = working ? "working" : last?.kind === "register" && !last.stopped ? "done" : savedBuyer && !editing ? "approve" : "answer";

  useEffect(() => {
    if (!working || !last) return;
    const delay = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 120 : 850;
    const timer = window.setTimeout(() => {
      setTurns(current => current.map(turn => turn.id === last.id && !turn.stopped && turn.completed === last.completed
        ? {...turn, completed: turn.completed + 1} : turn));
    }, delay);
    return () => window.clearTimeout(timer);
  }, [working, last]);

  useLayoutEffect(() => {
    if (log.current && follow.current) log.current.scrollTop = log.current.scrollHeight;
  }, [turns]);

  function handleAction() {
    follow.current = true;
    if (phase === "done") {
      setTurns([]);
      setDraft({text: exampleReply, files: []});
      setEditing(false);
      return;
    }
    if (phase === "working" && last) {
      setTurns(current => current.map(turn => turn.id === last.id ? {...turn, stopped: true} : turn));
      if (last.kind === "review") {
        setDraft(last.message);
        setEditing(true);
      }
      return;
    }
    const registering = phase === "approve";
    const buyer = registering ? savedBuyer! : readBuyer(draft.text);
    const kind = registering ? "register" : buyer ? "review" : "clarify";
    const turn: Turn = {
      id: nextId.current++, kind, buyer, steps: toolSteps(kind, buyer), completed: 0, stopped: false, detailed,
      message: registering ? {text:"Pode lançar.", files:[]} : draft,
    };
    setTurns(current => [...current, turn]);
    setEditing(!buyer);
    setDraft({text:"", files:[]});
  }

  return <div className="conversation">
    <div className="chat-head">
      <Image src="/marca/camafeu-alado.svg" width={40} height={40} alt="" unoptimized />
      <strong>Cora Confere</strong>
      <span className="cora-presence"><i aria-hidden="true" />{working ? "Em atividade" : "Disponível"}</span>
    </div>
    <div className="thread" role="log" aria-label="Conversa com a Cora" aria-live="polite" ref={log}
      onScroll={e => {const el = e.currentTarget; follow.current = el.scrollHeight - el.clientHeight - el.scrollTop < 36;}}>
      <div className="bubble team"><small>Equipe da agência</small><p>Cora, prepara a reserva da Ana Souza no Hotel Aurora. São três diárias, de 10 a 13 de janeiro, por R$ 840.</p></div>
      <div className="bubble"><small>Cora</small><p>Ana é a hóspede. Quem deve constar como comprador?</p></div>
      {turns.map(turn => <TurnMessages key={turn.id} turn={turn}/>)}
    </div>
    <ChatComposer phase={phase} draft={draft} detailed={detailed} onDraft={setDraft} onDetail={setDetailed}
      onEdit={() => { setDraft({text:savedBuyer ?? "", files:[]}); setEditing(true); }} onAction={handleAction}/>
  </div>;
}
