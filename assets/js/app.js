/* 站点交互：导航、画廊筛选、灯箱、资料索引、呼吸引导 */
(function () {
  const G = window.GALLERY_DATA || [];
  const A = window.ARCHIVE_DATA || { summary: {}, categories: [] };

  const CATS = [
    { key: "crochet", name: "钩针编织", desc: "衣物、披肩、玩偶与小饰品，一针一线织出柔软日常" },
    { key: "knots", name: "中国结艺", desc: "基础结、盘长、盘扣、双钱结与五彩绳的吉祥纹理" },
    { key: "crossstitch", name: "十字绣", desc: "花鸟、生肖、人物与挂钟图纸，方格里的慢时光" },
    { key: "beads", name: "串珠作品", desc: "一颗颗珠子串起的小动物与立体摆件" },
    { key: "ribbon", name: "丝带绣针法", desc: "丝带起落之间，让花瓣拥有立体的光泽" },
    { key: "contest", name: "参赛作品", desc: "徐汇华泾杯参赛作品与创作素材" },
    { key: "course", name: "在线课程", desc: "《冰花结饰品》课程建设与分步图解" },
    { key: "tangram", name: "趣味七巧板", desc: "七块几何，拼出无穷想象" },
    { key: "exchange", name: "交流留影", desc: "德国弗莱辛中学来访 · 琵琶结编织交流" }
  ];
  const CAT_MAP = Object.fromEntries(CATS.map(c => [c.key, c]));

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  // 展示层脱敏：不公开个人姓名，原始路径只显示到目录层
  function cleanLabel(s) {
    return esc(String(s || "").replace(/黄浦区\s*周群香|周群香/g, "参赛作品"));
  }
  function sourceDir(s) {
    const parts = String(s || "").split("/");
    return parts.slice(0, Math.min(2, parts.length)).join(" / ");
  }

  /* 移动导航 */
  const menuBtn = document.querySelector(".menu-btn");
  const navLinks = document.querySelector(".nav-links");
  if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", () => navLinks.classList.toggle("show"));
    navLinks.querySelectorAll("a").forEach(a => a.addEventListener("click", () => navLinks.classList.remove("show")));
  }

  /* 首页分类卡片 */
  document.querySelectorAll("[data-categories]").forEach(box => {
    const limit = parseInt(box.dataset.limit || "0", 10);
    const list = limit ? CATS.slice(0, limit) : CATS;
    box.innerHTML = list.map(c => {
      const items = G.filter(x => x.category === c.key);
      const cover = items[0];
      return `<a class="cat-card" href="gallery.html#${c.key}">
        <div class="thumb">${cover ? `<img src="${cover.thumb}" alt="${esc(c.name)}" loading="lazy">` : ""}
          <span class="count">${items.length} 件</span></div>
        <div class="body"><h3>${esc(c.name)}</h3><p>${esc(c.desc)}</p><span class="more">查看作品 →</span></div>
      </a>`;
    }).join("");
  });

  /* 灯箱 */
  const lb = document.getElementById("lightbox");
  let lbItems = [], lbIndex = 0;
  function showLightbox(items, idx) {
    lbItems = items; lbIndex = idx;
    renderLightbox();
    lb.classList.add("open");
    document.body.style.overflow = "hidden";
  }
  function renderLightbox() {
    const d = lbItems[lbIndex];
    if (!d) return;
    const img = lb.querySelector(".lb-img");
    img.src = d.full;
    img.alt = d.title;
    lb.querySelector(".lb-title").textContent = cleanLabel(d.title);
    lb.querySelector(".lb-path").textContent = `${d.categoryName}${d.group ? " / " + cleanLabel(d.group) : ""}  ·  原始目录：${sourceDir(d.source)}`;
    lb.querySelector(".lb-count").textContent = `${lbIndex + 1} / ${lbItems.length}`;
  }
  function closeLightbox() {
    lb.classList.remove("open");
    document.body.style.overflow = "";
    lb.querySelector(".lb-img").src = "";
  }
  if (lb) {
    lb.querySelector(".lb-close").addEventListener("click", closeLightbox);
    lb.querySelector(".lb-prev").addEventListener("click", () => { lbIndex = (lbIndex - 1 + lbItems.length) % lbItems.length; renderLightbox(); });
    lb.querySelector(".lb-next").addEventListener("click", () => { lbIndex = (lbIndex + 1) % lbItems.length; renderLightbox(); });
    lb.addEventListener("click", e => { if (e.target === lb) closeLightbox(); });
    document.addEventListener("keydown", e => {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") closeLightbox();
      if (e.key === "ArrowLeft") { lbIndex = (lbIndex - 1 + lbItems.length) % lbItems.length; renderLightbox(); }
      if (e.key === "ArrowRight") { lbIndex = (lbIndex + 1) % lbItems.length; renderLightbox(); }
    });
  }

  function renderWorks(box, items) {
    if (!items.length) {
      box.innerHTML = `<div class="empty">没有找到匹配的作品，换个关键词或分类试试吧。</div>`;
      return;
    }
    box.innerHTML = items.map((d, i) => `<figure class="work" data-idx="${i}" tabindex="0" role="button" aria-label="查看 ${cleanLabel(d.title)}">
      <img src="${d.thumb}" alt="${cleanLabel(d.title)}" loading="lazy">
      <figcaption class="meta"><b>${cleanLabel(d.title)}</b><span>${esc(d.categoryName)}${d.group ? " · " + cleanLabel(d.group) : ""}</span></figcaption>
    </figure>`).join("");
    box.querySelectorAll(".work").forEach(el => {
      const open = () => showLightbox(items, parseInt(el.dataset.idx, 10));
      el.addEventListener("click", open);
      el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
    });
  }

  /* 画廊容器 */
  document.querySelectorAll("[data-gallery]").forEach(box => {
    const only = box.dataset.cats ? box.dataset.cats.split(",") : null;
    const limit = parseInt(box.dataset.limit || "0", 10);
    let base = only ? G.filter(x => only.includes(x.category)) : G.slice();
    if (limit) {
      // 按分类轮转抽样，保证多样性
      const byCat = {};
      base.forEach(x => (byCat[x.category] = byCat[x.category] || []).push(x));
      base = [];
      const maxLen = Math.max(0, ...Object.values(byCat).map(v => v.length));
      for (let i = 0; i < maxLen && base.length < limit; i++)
        Object.keys(byCat).forEach(k => { if (i < byCat[k].length && base.length < limit) base.push(byCat[k][i]); });
    }
    renderWorks(box, base);

    /* 关联的筛选栏与搜索框 */
    const filterBox = document.querySelector(`[data-filters="${box.id}"]`);
    const searchInput = document.querySelector(`[data-search="${box.id}"]`);
    let activeCat = "all";
    function apply() {
      const kw = (searchInput ? searchInput.value : "").trim().toLowerCase();
      let items = base.filter(d => (activeCat === "all" || d.category === activeCat) &&
        (!kw || (d.title + d.categoryName + d.group + d.source).toLowerCase().includes(kw)));
      renderWorks(box, items);
      const counter = document.querySelector(`[data-counter="${box.id}"]`);
      if (counter) counter.textContent = `显示 ${items.length} / ${base.length} 件`;
    }
    if (filterBox) {
      const available = only || CATS.map(c => c.key);
      filterBox.innerHTML = [`<button class="chip active" data-cat="all">全部</button>`]
        .concat(available.map(k => `<button class="chip" data-cat="${k}">${esc(CAT_MAP[k].name)}</button>`)).join("");
      filterBox.querySelectorAll(".chip").forEach(btn => btn.addEventListener("click", () => {
        filterBox.querySelectorAll(".chip").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeCat = btn.dataset.cat;
        apply();
      }));
    }
    if (searchInput) searchInput.addEventListener("input", apply);
  });

  /* 资料索引 */
  document.querySelectorAll("[data-archive]").forEach(box => {
    const search = document.querySelector("[data-archive-search]");
    function draw() {
      const kw = (search ? search.value : "").trim().toLowerCase();
      const list = A.categories.filter(c => !kw ||
        (c.folder + c.title + c.desc + c.subfolders.map(s => s.name).join(" ")).toLowerCase().includes(kw));
      if (!list.length) { box.innerHTML = `<div class="empty">没有匹配的资料目录。</div>`; return; }
      box.innerHTML = list.map((c, i) => `<div class="archive-item${i === 0 && kw ? " open" : ""}">
        <div class="archive-head">
          <div class="archive-title"><div><h3>${esc(c.title)}</h3><p>${esc(c.desc)}</p></div></div>
          <div class="archive-metrics">
            <span><b>${c.files.toLocaleString()}</b> 个文件</span>
            <span>图片 <b>${c.images.toLocaleString()}</b></span>
            <span>视频 <b>${c.videos}</b></span>
            <span><b>${esc(c.size)}</b></span>
            <span style="color:var(--clay)">▾</span>
          </div>
        </div>
        <div class="archive-body">
          <div class="folder-tags">${c.subfolders.map(s => `<span class="folder-tag">${esc(s.name)} <b>${s.count}</b></span>`).join("")}</div>
          <div class="ext-line">主要格式：${c.topExts.join(" · ")}　|　文档 ${c.docs} 份　|　原始目录：${esc(c.folder)}/</div>
        </div>
      </div>`).join("");
      box.querySelectorAll(".archive-head").forEach(h => h.addEventListener("click", () => h.parentElement.classList.toggle("open")));
    }
    if (search) search.addEventListener("input", draw);
    draw();
  });

  /* 瑜伽呼吸节奏引导 */
  const breathBtn = document.getElementById("breath-toggle");
  const breathCore = document.getElementById("breath-core");
  const breathRing = document.querySelector(".breath-ring");
  if (breathBtn && breathCore && breathRing) {
    const modes = [
      { label: "吸气…", sub: "4 秒 · 缓缓填满", ms: 4000, cls: "inhale" },
      { label: "屏息…", sub: "4 秒 · 安静停留", ms: 4000, cls: "hold" },
      { label: "呼气…", sub: "6 秒 · 慢慢放松", ms: 6000, cls: "exhale" }
    ];
    let timer = null, running = false;
    function setStep(i) {
      const m = modes[i];
      breathCore.innerHTML = `${m.label}<small>${m.sub}</small>`;
      breathRing.classList.remove("inhale", "hold", "exhale");
      // 强制重排以重新触发 CSS 动画
      void breathRing.offsetWidth;
      breathRing.classList.add(m.cls);
      timer = setTimeout(() => setStep((i + 1) % modes.length), m.ms);
    }
    breathBtn.addEventListener("click", () => {
      running = !running;
      breathBtn.textContent = running ? "暂停引导" : "跟随呼吸";
      if (running) setStep(0);
      else {
        clearTimeout(timer);
        breathRing.classList.remove("inhale", "hold", "exhale");
        breathCore.innerHTML = "吸 呼<small>一呼一吸，回到当下</small>";
      }
    });
  }

  /* 瑜伽课程视频 */
  const Y = window.YOGA_DATA || [];
  const grid = document.getElementById("yoga-video-grid");
  const filterBox = document.getElementById("yoga-filters");
  const modal = document.getElementById("video-modal");
  const player = document.getElementById("yoga-player");
  if (grid && modal && player && Y.length) {
    let current = [], playIdx = 0;
    function draw() {
      let kind = "all";
      const active = filterBox && filterBox.querySelector(".chip.active");
      if (active) kind = active.dataset.kind;
      current = Y.filter(d => kind === "all" || d.kind === kind);
      grid.innerHTML = current.map((d, i) => `<article class="yoga-video" data-idx="${i}" tabindex="0" role="button" aria-label="播放 ${esc(d.title)}">
        <div class="cover">
          <img src="${d.poster}" alt="${esc(d.title)}" loading="lazy">
          <span class="badge">${esc(d.kind)}</span>
          <span class="play">▶</span>
        </div>
        <div class="body"><h3>${esc(d.title)}</h3><p>约 ${d.durationMin} 分钟 · ${d.sizeMB} MB${d.parts > 1 ? " · 第 " + d.part + "/" + d.parts + " 段" : ""}</p></div>
      </article>`).join("");
      grid.querySelectorAll(".yoga-video").forEach(el => {
        const open = () => play(parseInt(el.dataset.idx, 10));
        el.addEventListener("click", open);
        el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
      });
      const counter = document.getElementById("yoga-count");
      if (counter) counter.textContent = `${current.length} 段视频`;
    }
    function play(i) {
      if (!current.length) return;
      playIdx = (i + current.length) % current.length;
      const d = current[playIdx];
      document.getElementById("video-title").textContent = d.title;
      document.getElementById("video-meta").textContent = `${d.kind} · 约 ${d.durationMin} 分钟 · ${d.sizeMB} MB`;
      document.getElementById("video-counter").textContent = `${playIdx + 1} / ${current.length}`;
      player.src = d.file;
      modal.classList.add("open");
      modal.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      player.play().catch(() => {});
    }
    function close() {
      player.pause();
      player.removeAttribute("src");
      modal.classList.remove("open");
      modal.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
    }
    if (filterBox) filterBox.querySelectorAll(".chip").forEach(btn => btn.addEventListener("click", () => {
      filterBox.querySelectorAll(".chip").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      draw();
    }));
    document.getElementById("video-close").addEventListener("click", close);
    document.getElementById("video-prev").addEventListener("click", () => play(playIdx - 1));
    document.getElementById("video-next").addEventListener("click", () => play(playIdx + 1));
    modal.addEventListener("click", e => { if (e.target === modal) close(); });
    document.addEventListener("keydown", e => {
      if (!modal.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") play(playIdx - 1);
      if (e.key === "ArrowRight") play(playIdx + 1);
    });
    draw();
  }
})();
