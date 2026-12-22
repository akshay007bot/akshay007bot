const ICON = {
 truck:`<svg viewBox="0 0 64 40" fill="currentColor"><path d="M2 6h36v22H2z"/><path d="M40 12h12l8 9v7H40z"/><path d="M44 15h7l5 6H44z" fill="#fff" opacity=".85"/><circle cx="13" cy="31" r="6"/><circle cx="50" cy="31" r="6"/><circle cx="13" cy="31" r="2.5" fill="#fff"/><circle cx="50" cy="31" r="2.5" fill="#fff"/></svg>`,
 pin:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z"/></svg>`,
 phone:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>`,
 shield:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5zm-1.2 14.2-3.5-3.5 1.4-1.4 2.1 2.1 4.9-4.9 1.4 1.4z"/></svg>`,
 rupee:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 3h12v2h-3.3c.6.7 1 1.5 1.2 2.5H18v2h-2.1c-.4 2.6-2.5 4.5-5.4 4.8L16.7 21h-2.8l-6-6.6V12.5H10c1.7 0 2.9-.9 3.3-3H6v-2h7.1C12.6 6 11.5 5 10 5H6z"/></svg>`,
 clock:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 10.4 3.5 2.1-.8 1.3L11 13V7h2z"/></svg>`,
 star:`<svg viewBox="0 0 24 24" fill="currentColor"><path d="m12 2 3 6.9 7.5.7-5.7 5 1.7 7.4L12 18.3 5.5 22l1.7-7.4-5.7-5 7.5-.7z"/></svg>`,
 crane:`<svg viewBox="0 0 200 260" fill="none" stroke="currentColor" stroke-width="4"><path d="M40 260V30M30 260h20M40 30h150M40 30 10 50h30M60 30l-20 30M80 30l-20 30M100 30l-20 30M120 30l-20 30M140 30l-20 30M160 30l-20 30M40 10v20M40 10l150 20M40 10 10 50"/><path d="M170 30v80"/><rect x="155" y="110" width="30" height="20" fill="currentColor"/></svg>`,
};
document.querySelectorAll('[data-i]').forEach(e=>e.innerHTML=ICON[e.dataset.i]);
