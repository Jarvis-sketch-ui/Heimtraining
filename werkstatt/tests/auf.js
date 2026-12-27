// Für Tests: klappt auf der gerade offenen Seite alles auf, was eingeklappt ist
window.__auf = () => { for (let i = 0; i < 60; i++) { const b = document.querySelector('#view .falt [data-a=faltTog][aria-expanded=false], #view [data-a=pTog][data-k=mehr][aria-expanded=false], #view [data-a=pTog][data-k=smehr][aria-expanded=false]'); if (!b) return i; b.click(); } return -1; };
