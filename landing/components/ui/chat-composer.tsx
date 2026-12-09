"use client";

import { useEffect, useId, useLayoutEffect, useRef, useState, useSyncExternalStore } from "react";
import { ArrowUp, AtSign, Check, ChevronDown, FileText, ListChecks, Paperclip, Pencil, RotateCcw, Smile, Square, X } from "lucide-react";

export type ComposerPhase = "answer" | "working" | "approve" | "done";
export interface Attachment { id: string; name: string; size: number }
export interface Draft { text: string; files: Attachment[] }

const contacts = ["Paulo Souza", "Ana Souza"];
const emojis = ["👍", "✅", "✈️", "🙏"];
const limit = 2000;
const subscribeHydration = () => () => {};
const clientReady = () => true;
const serverReady = () => false;
const normalize = (text: string) => text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

interface Props {
  phase: ComposerPhase;
  draft: Draft;
  detailed: boolean;
  onDraft: (draft: Draft) => void;
  onDetail: (value: boolean) => void;
  onEdit: () => void;
  onAction: () => void;
}

export function ChatComposer({ phase, draft, detailed, onDraft, onDetail, onEdit, onAction }: Props) {
  const [menu, setMenu] = useState<"contacts" | "emoji" | "mode" | null>(null);
  const interactive = useSyncExternalStore(subscribeHydration, clientReady, serverReady);
  const [contactIndex, setContactIndex] = useState(0);
  const [caret, setCaret] = useState(0);
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const textarea = useRef<HTMLTextAreaElement>(null);
  const fileInput = useRef<HTMLInputElement>(null);
  const actionButton = useRef<HTMLButtonElement>(null);
  const fileSequence = useRef(0);
  const trigger = useRef<HTMLButtonElement | null>(null);
  const isAnswer = phase === "answer";
  const token = draft.text.slice(0, caret).match(/(?:^|\s)@([^\s@]*)$/u);
  const options = contacts.filter(name => normalize(name).includes(normalize(token?.[1] ?? "")));
  const selected = Math.min(contactIndex, options.length - 1);
  const mentionList = menu === "contacts" && isAnswer;
  const names = {answer: "Responder como equipe", working: "Interromper resposta", approve: "Aprovar lançamento fictício", done: "Rever conversa"};
  const icons = {answer: ArrowUp, working: Square, approve: Check, done: RotateCcw};
  const ActionIcon = icons[phase];
  const canSend = !isAnswer || !!draft.text.trim() || draft.files.length > 0;

  useLayoutEffect(() => {
    const el = textarea.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 116) + "px";
  }, [draft.text, phase]);

  useEffect(() => {
    if (!menu) return;
    const outside = (e: PointerEvent) => {
      if (!form.current?.contains(e.target as Node)) setMenu(null);
    };
    const escape = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setMenu(null);
        (trigger.current ?? textarea.current)?.focus();
      }
    };
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [menu]);

  function insert(value: string, start: number, end: number) {
    const next = (draft.text.slice(0, start) + value + draft.text.slice(end)).slice(0, limit);
    const position = Math.min(start + value.length, next.length);
    onDraft({...draft, text: next});
    setMenu(null);
    requestAnimationFrame(() => {
      textarea.current?.focus();
      textarea.current?.setSelectionRange(position, position);
      setCaret(position);
    });
  }
  function pickContact(name: string) {
    if (token) insert(name, caret - token[1].length - 1, caret);
    else insert(name, 0, draft.text.length);
  }
  function toggle(kind: NonNullable<typeof menu>, button: HTMLButtonElement) {
    trigger.current = button;
    setContactIndex(0);
    setMenu(menu === kind ? null : kind);
    if (kind === menu) return;
    if (kind === "contacts") textarea.current?.focus({preventScroll:true});
    else requestAnimationFrame(() => form.current?.querySelector<HTMLButtonElement>(".composer-popover button")?.focus({preventScroll:true}));
  }

  return <form ref={form} className="cora-composer" inert={!interactive} aria-hidden={!interactive}
    onBlur={e => {if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) setMenu(null);}}
    onSubmit={e => {
    e.preventDefault();
    if (!canSend) return;
    setMenu(null);
    actionButton.current?.focus({preventScroll:true});
    onAction();
  }}>
    {isAnswer && <>
      {draft.files.length > 0 && <ul className="draft-files">{draft.files.map(file => <li key={file.id}>
        <FileText size={15} aria-hidden="true"/><span>{file.name}</span><small>{Math.max(1, Math.round(file.size / 1024))} KB</small>
        <button type="button" aria-label={`Remover ${file.name}`} onClick={() => onDraft({...draft, files: draft.files.filter(f => f.id !== file.id)})}><X size={13}/></button>
      </li>)}</ul>}
      <label className="cora-sr" htmlFor={id}>Mensagem para a Cora</label>
      <textarea id={id} ref={textarea} rows={1} value={draft.text} maxLength={limit} placeholder="Informe o nome de quem comprou…"
        aria-autocomplete="list"
        aria-activedescendant={mentionList && options.length ? id + "-contact-" + selected : undefined}
        aria-controls={mentionList ? id + "-contacts" : undefined}
        onSelect={e => { if (mentionList) setCaret(e.currentTarget.selectionStart); }}
        onChange={e => {
          const {value, selectionStart} = e.currentTarget;
          onDraft({...draft, text:value});
          setCaret(selectionStart);
          setContactIndex(0);
          trigger.current = null;
          setMenu(/(?:^|\s)@[^\s@]*$/u.test(value.slice(0, selectionStart)) ? "contacts" : null);
        }}
        onKeyDown={e => {
          if (e.nativeEvent.isComposing) return;
          if (!e.shiftKey && mentionList && options.length && ["ArrowDown","ArrowUp","Enter","Tab"].includes(e.key)) {
            e.preventDefault();
            if (e.key === "ArrowDown" || e.key === "ArrowUp") setContactIndex((selected + (e.key === "ArrowDown" ? 1 : -1) + options.length) % options.length);
            else pickContact(options[selected]);
          } else if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            form.current?.requestSubmit();
          }
        }}/>
    </>}
    <div className="composer-bar">
      {isAnswer && <div className="composer-tools">
        <button type="button" className="tool-button" title="Anexar arquivo" aria-label="Anexar arquivo" onClick={() => {setMenu(null); fileInput.current?.click();}}><Paperclip size={16}/></button>
        <input hidden multiple ref={fileInput} type="file" onChange={e => {
          const files = Array.from(e.currentTarget.files ?? [], f => ({id: `${id}-file-${fileSequence.current++}`, name:f.name, size:f.size}));
          onDraft({...draft, files:[...draft.files, ...files]});
          e.currentTarget.value = "";
          textarea.current?.focus();
        }}/>
        <button type="button" className="tool-button" title="Contatos da reserva" aria-label="Contatos da reserva" aria-expanded={mentionList} onClick={e => toggle("contacts", e.currentTarget)}><AtSign size={16}/></button>
        <button type="button" className="tool-button" title="Inserir emoji" aria-label="Inserir emoji" aria-expanded={menu === "emoji"} onClick={e => toggle("emoji", e.currentTarget)}><Smile size={16}/></button>
        <button type="button" className="tool-button mode-button" aria-label="Exibição da atividade" aria-expanded={menu === "mode"} onClick={e => toggle("mode", e.currentTarget)}><ListChecks size={15}/>{detailed ? "Detalhada" : "Compacta"}<ChevronDown size={12}/></button>
      </div>}
      {phase === "approve" && <button type="button" className="edit-buyer" onClick={() => {
        onEdit();
        requestAnimationFrame(() => {textarea.current?.focus({preventScroll:true}); textarea.current?.select();});
      }}><Pencil size={14}/>Editar comprador</button>}
      {isAnswer && draft.text.length > limit * .9 && <small className="char-limit">{draft.text.length}/{limit}</small>}
      <button ref={actionButton} className={isAnswer ? "composer-primary icon-only" : "composer-primary"} aria-label={names[phase]} title={names[phase]} disabled={!canSend}>
        <ActionIcon size={17} aria-hidden="true"/>{isAnswer ? null : names[phase]}
      </button>
    </div>
    {isAnswer && menu && <div className="composer-popover">
      {mentionList && <div id={id + "-contacts"} role="listbox" aria-label="Contatos da reserva">
        {options.map((name,i) => <button type="button" role="option" aria-selected={i === selected} id={id + "-contact-" + i} tabIndex={-1} key={name}
          className={i === selected ? "highlight" : undefined} onMouseDown={e => e.preventDefault()}
          onMouseEnter={() => setContactIndex(i)} onClick={() => pickContact(name)}><AtSign size={14}/>{name}</button>)}
        {!options.length && <p>Nenhum contato encontrado.</p>}
      </div>}
      {menu === "emoji" && <div className="emoji-list">{emojis.map(emoji => <button key={emoji} type="button" aria-label={`Inserir ${emoji}`} onClick={() => insert(emoji, textarea.current?.selectionStart ?? draft.text.length, textarea.current?.selectionEnd ?? draft.text.length)}>{emoji}</button>)}</div>}
      {menu === "mode" && <div role="group" aria-label="Exibição da atividade">{[false,true].map(value => <button type="button" key={String(value)} aria-pressed={detailed === value} onClick={() => {onDetail(value);setMenu(null);trigger.current?.focus();}}>{value ? "Detalhada" : "Compacta"}{detailed === value && <Check size={14}/>}</button>)}</div>}
    </div>}
  </form>;
}
