// Leest de berichtenlijst van TikTok Studio (https://www.tiktok.com/tiktokstudio/content) uit.
// Plakken in javascript_tool (Claude in Chrome) op die pagina, in het juiste Chrome-profiel.
// Geeft compacte JSON terug: {account, v:[[id, tijd, duur, views, likes, reacties, titel], ...]}
// Scrolt eerst naar beneden zodat alle berichten geladen zijn (max ~200).
(async () => {
  const wacht = (ms) => new Promise((r) => setTimeout(r, ms));
  await wacht(4000);
  const scroller = [...document.querySelectorAll("*")].find((e) => e.scrollHeight > e.clientHeight + 200 && /auto|scroll/.test(getComputedStyle(e).overflowY)) || document.scrollingElement;
  let vorig = -1;
  for (let i = 0; i < 15; i++) {
    const n = new Set([...document.querySelectorAll('a[href*="/video/"]')].map((a) => a.href)).size;
    if (n === vorig) break;
    vorig = n;
    scroller.scrollTop = scroller.scrollHeight;
    window.scrollTo(0, document.body.scrollHeight);
    await wacht(1500);
  }
  const getal = (s) => {
    s = (s || "").trim().replace(/\s/g, "");
    const m = s.match(/^([\d.,]+)\s*([KkMm])?$/);
    if (!m) return null;
    let v = m[2] ? parseFloat(m[1].replace(",", ".")) : parseInt(m[1].replace(/[.,]/g, ""), 10);
    if (m[2] && /k/i.test(m[2])) v *= 1e3;
    if (m[2] && /m/i.test(m[2])) v *= 1e6;
    return Math.round(v);
  };
  const MAAND = { jan: 0, feb: 1, mrt: 2, mar: 2, apr: 3, mei: 4, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, okt: 9, oct: 9, nov: 10, dec: 11 };
  const datum = (s) => {
    const m = (s || "").toLowerCase().match(/(\d{1,2})\s+([a-z]{3})[a-z]*\.?(?:\s+(\d{4}))?,?\s*(\d{1,2}):(\d{2})/);
    if (!m) return null;
    const nu = new Date();
    let jaar = m[3] ? +m[3] : nu.getFullYear();
    const d = new Date(jaar, MAAND[m[2]] ?? 0, +m[1], +m[4], +m[5]);
    if (!m[3] && d - nu > 7 * 864e5) d.setFullYear(jaar - 1);
    return d.toISOString();
  };
  const videos = [];
  const gezien = new Set();
  for (const a of document.querySelectorAll('a[href*="/video/"]')) {
    const url = a.href.split("?")[0];
    if (gezien.has(url)) continue;
    let rij = a;
    for (let i = 0; i < 12 && rij.parentElement; i++) {
      rij = rij.parentElement;
      const regels = rij.innerText.split("\n").map((x) => x.trim()).filter(Boolean);
      if (regels.filter((x) => getal(x) !== null).length >= 3 && regels.some((x) => datum(x))) break;
    }
    const regels = rij.innerText.split("\n").map((x) => x.trim()).filter(Boolean);
    const nums = regels.map(getal).filter((x) => x !== null);
    const duur = regels.find((x) => /^\d{1,2}:\d{2}$/.test(x)) || "";
    const tijdRegel = regels.find((x) => datum(x));
    const titel = regels.filter((x) => x.length > 12 && !datum(x)).sort((x, y) => y.length - x.length)[0] || "";
    const [mm, ss] = duur.split(":").map(Number);
    const img = rij.querySelector("img[src^='http']");
    gezien.add(url);
    videos.push({
      id: url.split("/video/")[1], url, titel: titel.slice(0, 300), tijd: datum(tijdRegel),
      duur: duur ? mm * 60 + ss : 0, short: true,
      views: nums[nums.length - 3] ?? 0, likes: nums[nums.length - 2] ?? 0, reacties: nums[nums.length - 1] ?? 0,
      thumb: img ? img.src : "",
    });
  }
  const account = (videos[0]?.url.match(/@([^/]+)/) || [])[1] || "";
  // compact: [id, tijd, duur, views, likes, reacties, titel]; het plaatje leent video_cijfers.py van dezelfde YouTube-Short
  const uit = JSON.stringify({ account, v: videos.map((x) => [x.id, x.tijd, x.duur, x.views, x.likes, x.reacties, x.titel.replace(/\s*#\S+/g, "").slice(0, 90)]) });
  window.__tiktok = uit;
  return uit.length > 1800 ? `TE LANG (${uit.length} tekens): lees in stukken met window.__tiktok.slice(0, 1800), .slice(1800, 3600), ...` : uit;
})();
