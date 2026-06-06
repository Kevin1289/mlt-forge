"use client";

import { useState } from "react";

function Candidate({ c }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="candidate">
      <div className="head" onClick={() => setOpen((o) => !o)}>
        <span className={`pill ${c.passed ? "pass" : "fail"}`}>{c.passed ? "PASS" : "FAIL"}</span>
        <span className="name">{c.name}</span>
        {c.failure_class && <span className="pill cat">{c.failure_class}</span>}
        <span className="muted" style={{ marginLeft: "auto", fontSize: 12 }}>{open ? "▾" : "▸"} MLT XML</span>
      </div>
      {c.description && <div className="why">{c.description}</div>}
      {open && c.mlt_xml && <pre>{c.mlt_xml}</pre>}
      {open && <div className="detailtext">verifier: {c.detail}</div>}
    </div>
  );
}

export default function TaskDetail({ task }) {
  if (!task) return <div className="card muted">Select a task.</div>;
  const video = task.assets?.video;
  return (
    <div className="card">
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 6 }}>
        <span className="pill cat">{task.category}</span>
        <span className="pill cat">{task.difficulty}</span>
      </div>
      <h2 style={{ marginTop: 0 }}>{task.id}</h2>
      <p style={{ marginTop: 0 }}>{task.prompt}</p>
      <p className="sub">golden render: <code>{task.golden_summary}</code></p>

      {video && (
        <div className="video" style={{ marginBottom: 12 }}>
          <video src={video} controls loop muted autoPlay playsInline />
        </div>
      )}

      <h3 style={{ fontSize: 14, marginBottom: 4 }}>Candidates</h3>
      {task.candidates.map((c) => <Candidate key={c.name} c={c} />)}
    </div>
  );
}
