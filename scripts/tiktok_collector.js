// TikTok collector — tempel di DevTools Console (tab tiktok.com), SEBELUM scroll.
// 1. Buka halaman profil (mis. https://www.tiktok.com/@kacaurus) atau hasil search.
// 2. Paste seluruh file ini ke Console, Enter.
// 3. Jalankan: await __scroll(8)   -> scroll otomatis 8x, data video ketangkap dari API TikTok.
//    (Pindah profil lewat klik link di halaman biar data nggak hilang; kalau reload, paste ulang — data tetap aman di localStorage.)
// 4. Opsional: await __subs(ids)   -> ambil transkrip ber-timestamp (subtitle ASR) buat id tertentu.
//    Contoh: await __subs(__topBottom('kacaurus', 5))
// 5. __export()                    -> download tiktok_data.json (dipakai scripts/analisis.py)

(() => {
  const KEY = "__tt_items";
  window.__items = Object.assign(JSON.parse(localStorage.getItem(KEY) || "{}"), window.__items || {});
  const save = () => localStorage.setItem(KEY, JSON.stringify(window.__items));

  window.__grab = (j) => {
    try {
      const arr = (j.data || []).map((d) => d.item).filter(Boolean)
        .concat(j.itemList || []).concat(j.item_list || []);
      for (const it of arr) {
        if (!it || !it.id) continue;
        const s = it.stats || {}, v = it.statsV2 || {};
        const subs = it.video?.subtitleInfos || [];
        const prev = window.__items[it.id] || {};
        window.__items[it.id] = {
          id: it.id, author: it.author?.uniqueId, followers: it.authorStats?.followerCount,
          desc: it.desc, create: it.createTime, dur: it.video?.duration,
          play: +(v.playCount || s.playCount || 0), like: +(v.diggCount || s.diggCount || 0),
          comment: +(v.commentCount || s.commentCount || 0), share: +(v.shareCount || s.shareCount || 0),
          save: +(v.collectCount || s.collectCount || 0), music: it.music?.title,
          sub: (subs.find((x) => x.LanguageCodeName?.startsWith("ind")) || subs[0])?.Url,
          transcript: prev.transcript,
        };
      }
      save();
    } catch (e) {}
  };

  const RX = /api\/(search|post\/item_list|creator\/item_list|recommend)/;
  if (!window.__hooked) {
    window.__hooked = true;
    const of = window.fetch;
    window.fetch = async (...a) => {
      const r = await of(...a);
      try { const u = String(a[0]?.url || a[0] || ""); if (RX.test(u)) r.clone().json().then(window.__grab).catch(() => {}); } catch (e) {}
      return r;
    };
    const oo = XMLHttpRequest.prototype.open, os = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.open = function (m, u) { this.__u = u; return oo.apply(this, arguments); };
    XMLHttpRequest.prototype.send = function () {
      this.addEventListener("load", () => { if (RX.test(this.__u || "")) { try { window.__grab(JSON.parse(this.responseText)); } catch (e) {} } });
      return os.apply(this, arguments);
    };
  }

  window.__scroll = async (n = 8) => {
    for (let i = 0; i < n; i++) { window.scrollTo(0, document.body.scrollHeight); await new Promise((r) => setTimeout(r, 2500)); }
    save(); return Object.keys(window.__items).length;
  };

  window.__topBottom = (author, k = 5) => {
    const now = Date.now() / 1000;
    const v = Object.values(window.__items)
      .filter((i) => i.author === author && i.dur > 0 && now - i.create > 3 * 86400)
      .sort((a, b) => b.play - a.play);
    return [...v.slice(0, k), ...v.slice(-k)].map((i) => i.id);
  };

  window.__subs = async (ids) => {
    let ok = 0;
    for (const id of ids) {
      const it = window.__items[id]; if (!it?.sub || it.transcript) continue;
      try {
        const t = await (await fetch(it.sub)).text();
        it.transcript = t.split(/\n\n+/).map((b) => {
          const m = b.match(/(\d\d):(\d\d):(\d\d)\.\d+ -->[^\n]*\n([\s\S]*)/);
          return m ? `${+m[1] * 3600 + +m[2] * 60 + +m[3]}: ${m[4].replace(/\n/g, " ")}` : null;
        }).filter(Boolean).join("\n");
        ok++;
      } catch (e) {}
    }
    save(); return ok;
  };

  window.__export = () => {
    const blob = new Blob([JSON.stringify(Object.values(window.__items), null, 1)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "tiktok_data.json"; a.click();
    return Object.keys(window.__items).length;
  };

  console.log("Collector siap. Data tersimpan:", Object.keys(window.__items).length, "video. Jalankan: await __scroll(8)");
})();
