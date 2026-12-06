/* ==========================================================================
   NextZ5 — site interactions
   No dependencies. Every enhancement degrades gracefully without JS.
   ========================================================================== */
(function () {
  "use strict";

  const root = document.documentElement;
  const $ = (sel, ctx) => (ctx || document).querySelector(sel);
  const $$ = (sel, ctx) => Array.from((ctx || document).querySelectorAll(sel));

  /* ---------- Theme ---------- */
  const themeBtn = $("[data-theme-toggle]");
  const themeMeta = $('meta[name="theme-color"]');

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    if (themeBtn) {
      const light = theme === "light";
      themeBtn.setAttribute("aria-label", light ? "切换到深色模式" : "切换到浅色模式");
      themeBtn.setAttribute("title", light ? "切换到深色模式" : "切换到浅色模式");
    }
    if (themeMeta) themeMeta.setAttribute("content", theme === "light" ? "#f7f4ef" : "#0a0b0d");
  }

  if (themeBtn) {
    applyTheme(root.getAttribute("data-theme") || "dark");
    themeBtn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      applyTheme(next);
      try {
        localStorage.setItem("nextz5-theme", next);
      } catch (err) {
        /* private mode — theme still applies for this page */
      }
    });
  }

  /* ---------- Mobile navigation ---------- */
  const navToggle = $("[data-nav-toggle]");
  const nav = $("#main-nav");

  function closeNav() {
    if (!nav || !navToggle) return;
    nav.classList.remove("is-open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "打开菜单");
  }

  if (navToggle && nav) {
    navToggle.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "关闭菜单" : "打开菜单");
    });

    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) closeNav();
    });

    document.addEventListener("click", (event) => {
      if (!nav.classList.contains("is-open")) return;
      if (event.target.closest("#main-nav") || event.target.closest("[data-nav-toggle]")) return;
      closeNav();
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeNav();
    });
  }

  /* ---------- Header state + scroll progress ---------- */
  const header = $(".site-header");
  const progress = $(".scroll-progress");
  let ticking = false;

  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const y = window.scrollY || window.pageYOffset;
      if (header) header.classList.toggle("is-scrolled", y > 8);
      if (progress) {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        progress.style.setProperty("--scroll", max > 0 ? `${Math.min(100, (y / max) * 100)}%` : "0%");
      }
      ticking = false;
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* ---------- Reveal on scroll ---------- */
  const revealItems = $$(".reveal");
  if (revealItems.length && "IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-in");
          revealObserver.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-in"));
  }

  /* ---------- Scroll spy for document TOC ---------- */
  const tocLinks = $$("[data-toc-link]");
  const docSections = $$("[data-doc-section]");

  if (tocLinks.length && docSections.length && "IntersectionObserver" in window) {
    const visible = new Map();
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          visible.set(entry.target.id, entry.isIntersecting ? entry.intersectionRatio : 0);
        });
        let current = "";
        let score = 0;
        visible.forEach((ratio, id) => {
          if (ratio > score) {
            score = ratio;
            current = id;
          }
        });
        if (!current) return;
        tocLinks.forEach((link) => {
          const active = link.getAttribute("href") === `#${current}`;
          link.classList.toggle("is-active", active);
          if (active) link.setAttribute("aria-current", "true");
          else link.removeAttribute("aria-current");
        });
      },
      { rootMargin: "-18% 0px -64% 0px", threshold: [0.05, 0.25, 0.5, 1] }
    );
    docSections.forEach((section) => spy.observe(section));
  }

  /* ---------- Copy buttons ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise((resolve, reject) => {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      try {
        const ok = document.execCommand("copy");
        document.body.removeChild(area);
        ok ? resolve() : reject(new Error("copy failed"));
      } catch (err) {
        document.body.removeChild(area);
        reject(err);
      }
    });
  }

  $$("[data-copy]").forEach((button) => {
    button.addEventListener("click", () => {
      const block = button.closest(".code-block, .terminal");
      const source = block && block.querySelector("pre, .terminal-body");
      if (!source) return;
      copyText(source.innerText.replace(/\n$/, ""))
        .then(() => {
          const label = button.querySelector("span");
          const old = label ? label.textContent : "";
          button.classList.add("is-copied");
          if (label) label.textContent = "已复制";
          window.setTimeout(() => {
            button.classList.remove("is-copied");
            if (label) label.textContent = old || "复制";
          }, 1600);
        })
        .catch(() => {
          const label = button.querySelector("span");
          if (label) label.textContent = "复制失败";
        });
    });
  });

  /* ---------- Persistent checklists ---------- */
  $$("[data-checklist]").forEach((list) => {
    const key = `nextz5:checklist:${list.getAttribute("data-checklist")}`;
    const boxes = $$('input[type="checkbox"][data-check]', list);
    const bar = $(".checklist-bar span", list);
    const count = $(".checklist-count", list);
    let saved = [];
    try {
      saved = JSON.parse(localStorage.getItem(key) || "[]");
    } catch (err) {
      saved = [];
    }

    const save = () => {
      const checked = boxes.filter((box) => box.checked).map((box) => box.getAttribute("data-check"));
      try {
        localStorage.setItem(key, JSON.stringify(checked));
      } catch (err) {
        /* ignore quota / private mode */
      }
    };

    const sync = () => {
      const done = boxes.filter((box) => box.checked).length;
      const total = boxes.length;
      boxes.forEach((box) => {
        const label = box.closest(".check");
        if (label) label.classList.toggle("is-done", box.checked);
      });
      if (bar) bar.style.setProperty("--p", total ? `${(done / total) * 100}%` : "0%");
      if (count) count.textContent = `${String(done).padStart(2, "0")} / ${String(total).padStart(2, "0")}`;
    };

    boxes.forEach((box) => {
      box.checked = saved.includes(box.getAttribute("data-check"));
      box.addEventListener("change", () => {
        sync();
        save();
      });
    });
    sync();
  });

  /* ---------- Feature filters ---------- */
  const filterButtons = $$("[data-filter]");
  const featureCards = $$("[data-cat]");
  if (filterButtons.length && featureCards.length) {
    filterButtons.forEach((button) => {
      button.addEventListener("click", () => {
        const filter = button.getAttribute("data-filter");
        filterButtons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
        featureCards.forEach((card) => {
          card.hidden = filter !== "all" && card.getAttribute("data-cat") !== filter;
        });
      });
    });
  }

  /* ---------- FAQ: keep one answer open ---------- */
  const faqItems = $$(".faq-item");
  faqItems.forEach((item) => {
    item.addEventListener("toggle", () => {
      if (!item.open) return;
      faqItems.forEach((other) => {
        if (other !== item) other.open = false;
      });
    });
  });

  /* ---------- Footer year ---------- */
  $$("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });

/* ---------- Doc rail (guide/docs pages) ---------- */
  const railToggle = $("[data-rail-toggle]");
  const railClose = $("[data-rail-close]");
  function setRail(open) {
    document.body.classList.toggle("rail-open", open);
    if (railToggle) railToggle.setAttribute("aria-expanded", String(open));
  }
  if (railToggle) railToggle.addEventListener("click", () => setRail(!document.body.classList.contains("rail-open")));
  if (railClose) railClose.addEventListener("click", () => setRail(false));
  $$(".doc-rail a").forEach((a) => a.addEventListener("click", () => setRail(false)));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") setRail(false);
  });

  /* ---------- Docs search filter (no full-text index needed) ---------- */
  const searchInputs = $$("[data-doc-search]");
  const docItems = $$("[data-doc-item]");
  const countEl = $("[data-doc-count]");
  function applyDocFilter(query) {
    const q = query.trim().toLowerCase();
    let visible = 0;
    docItems.forEach((item) => {
      const hit = !q || item.textContent.toLowerCase().includes(q);
      item.hidden = !hit;
      if (hit) visible += 1;
    });
    if (countEl) countEl.textContent = q ? `匹配 ${visible} 篇` : `共 ${docItems.length} 篇文档`;
  }
  searchInputs.forEach((input) => {
    input.addEventListener("input", () => {
      const value = input.value;
      searchInputs.forEach((other) => { if (other !== input) other.value = value; });
      applyDocFilter(value);
    });
  });

  /* ---------- Scrollspy for in-page rail links ---------- */
  const sectionLinks = $$(".doc-rail a[data-section]");
  if (sectionLinks.length && "IntersectionObserver" in window) {
    const map = new Map();
    sectionLinks.forEach((a) => {
      const el = document.getElementById(a.getAttribute("data-section"));
      if (el) map.set(el, a);
    });
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const link = map.get(entry.target);
        if (!link) return;
        sectionLinks.forEach((a) => a.classList.remove("is-current"));
        link.classList.add("is-current");
      });
    }, { rootMargin: "-30% 0px -60% 0px", threshold: 0 });
    map.forEach((_, el) => observer.observe(el));
  }
})();
