"use client";

import { useId, useState } from "react";
import { Check, ChevronDown, LoaderCircle, type LucideIcon } from "lucide-react";

export interface ToolStep {
  label: string;
  detail: string;
  icon: LucideIcon;
}

export function StreamingText({ text }: {text: string}) {
  return <p>{text.split(" ").map((word, i) =>
    <span key={i} className="reply-word" style={{animationDelay: `${Math.min(i * 40, 850)}ms`}}>{i > 0 ? " " : ""}{word}</span>
  )}</p>;
}

export function ThinkingState({ steps, completed, stopped, detailed, workingLabel }: {
  steps: ToolStep[];
  completed: number;
  stopped: boolean;
  detailed: boolean;
  workingLabel: string;
}) {
  const [manualOpen, setManualOpen] = useState<boolean | null>(null);
  const listId = useId();
  const running = !stopped && completed < steps.length;
  const expanded = manualOpen ?? (running || detailed);
  const title = stopped ? "Atividade interrompida" : running ? workingLabel : `${completed} etapas concluídas`;
  const visible = stopped ? completed : Math.min(completed + 1, steps.length);

  if (stopped && !completed) return <p className="cora-activity">Atividade interrompida</p>;

  return <div className="cora-activity" data-working={running}>
    <button type="button" className="activity-heading" aria-controls={listId} aria-expanded={expanded}
      onClick={() => setManualOpen(!expanded)}>
      {running ? <span className="pixel-loader" aria-hidden="true">{Array.from({length: 9}, (_, i) =>
        <i key={i} style={{animationDelay: `${i * 85}ms`}} />)}</span> : <ChevronDown size={15} className="activity-chevron" aria-hidden="true" />}
      <span>{title}</span>
    </button>
    <ol id={listId} hidden={!expanded} className="activity-rail">
      {steps.slice(0, visible).map(({label, detail, icon: Icon}, index) => (
        <li key={label}>
          {index < completed ? <details>
            <summary><Icon size={15} aria-hidden="true" /><span>{label}</span><Check size={13} aria-label="Concluída" /></summary>
            <p>{detail}</p>
          </details> : <div className="activity-row"><Icon size={15} aria-hidden="true" /><span>{label}</span><LoaderCircle size={13} className="activity-spin" aria-hidden="true" /></div>}
        </li>
      ))}
    </ol>
  </div>;
}
