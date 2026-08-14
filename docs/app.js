(() => {
  "use strict";

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Reveal-on-scroll, with an immediate fallback for older browsers.
  const revealItems = [...document.querySelectorAll(".reveal")];
  if ("IntersectionObserver" in window && !reduceMotion) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -5% 0px" });
    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }

  function fitCanvas(canvas) {
    const rect = canvas.getBoundingClientRect();
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round(rect.width * ratio));
    const height = Math.max(1, Math.round(rect.height * ratio));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    return { ctx, width: rect.width, height: rect.height, ratio };
  }

  function cubicPoint(p0, p1, p2, p3, t) {
    const m = 1 - t;
    return {
      x: m ** 3 * p0.x + 3 * m ** 2 * t * p1.x + 3 * m * t ** 2 * p2.x + t ** 3 * p3.x,
      y: m ** 3 * p0.y + 3 * m ** 2 * t * p1.y + 3 * m * t ** 2 * p2.y + t ** 3 * p3.y,
    };
  }

  function drawCurve(ctx, p0, p1, p2, p3) {
    ctx.beginPath();
    ctx.moveTo(p0.x, p0.y);
    ctx.bezierCurveTo(p1.x, p1.y, p2.x, p2.y, p3.x, p3.y);
    ctx.stroke();
  }

  // Hero animation: one source fans through the free spectrum into 12 channels.
  const heroCanvas = document.getElementById("heroCanvas");
  if (heroCanvas) {
    let heroTime = 0;
    const heroNodes = 12;

    const renderHero = () => {
      const { ctx, width, height } = fitCanvas(heroCanvas);
      ctx.clearRect(0, 0, width, height);
      const source = { x: width * 0.22, y: height * 0.62 };
      const center = { x: width * 0.78, y: height * 0.51 };
      const radiusX = Math.min(width * 0.24, 185);
      const radiusY = Math.min(height * 0.38, 225);

      // Faint spectral rings.
      ctx.save();
      ctx.strokeStyle = "rgba(255,255,255,.055)";
      ctx.lineWidth = 1;
      [0.44, 0.68, 0.92].forEach((scale) => {
        ctx.beginPath();
        ctx.ellipse(center.x, center.y, radiusX * scale, radiusY * scale, 0, 0, Math.PI * 2);
        ctx.stroke();
      });
      ctx.restore();

      const nodes = [];
      for (let i = 0; i < heroNodes; i += 1) {
        const theta = -Math.PI * 0.72 + (i / (heroNodes - 1)) * Math.PI * 1.44;
        nodes.push({
          x: center.x + Math.cos(theta) * radiusX,
          y: center.y + Math.sin(theta) * radiusY,
          theta,
        });
      }

      nodes.forEach((node, index) => {
        const p1 = { x: source.x + width * 0.18, y: source.y + (node.y - source.y) * 0.08 };
        const p2 = { x: node.x - width * 0.16, y: node.y };
        const gradient = ctx.createLinearGradient(source.x, source.y, node.x, node.y);
        gradient.addColorStop(0, "rgba(168,156,255,.18)");
        gradient.addColorStop(0.56, "rgba(113,183,255,.30)");
        gradient.addColorStop(1, "rgba(114,215,198,.58)");
        ctx.strokeStyle = gradient;
        ctx.lineWidth = 1.4;
        drawCurve(ctx, source, p1, p2, node);

        if (!reduceMotion) {
          const particleT = (heroTime * (0.00011 + index * 0.0000025) + index / heroNodes) % 1;
          const point = cubicPoint(source, p1, p2, node, particleT);
          ctx.beginPath();
          ctx.fillStyle = index % 3 === 0 ? "#a89cff" : index % 3 === 1 ? "#71b7ff" : "#72d7c6";
          ctx.shadowColor = ctx.fillStyle;
          ctx.shadowBlur = 12;
          ctx.arc(point.x, point.y, 2.5, 0, Math.PI * 2);
          ctx.fill();
          ctx.shadowBlur = 0;
        }
      });

      // Source.
      const sourcePulse = reduceMotion ? 1 : 1 + Math.sin(heroTime * 0.002) * 0.12;
      ctx.beginPath();
      ctx.fillStyle = "rgba(168,156,255,.13)";
      ctx.arc(source.x, source.y, 31 * sourcePulse, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.fillStyle = "#a89cff";
      ctx.shadowColor = "#a89cff";
      ctx.shadowBlur = 22;
      ctx.arc(source.x, source.y, 10, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.beginPath();
      ctx.fillStyle = "#12101d";
      ctx.arc(source.x, source.y, 3.3, 0, Math.PI * 2);
      ctx.fill();

      // Channel nodes.
      nodes.forEach((node, index) => {
        const pulse = reduceMotion ? 1 : 1 + Math.sin(heroTime * 0.0025 + index * 0.7) * 0.11;
        ctx.beginPath();
        ctx.fillStyle = "rgba(114,215,198,.12)";
        ctx.arc(node.x, node.y, 12 * pulse, 0, Math.PI * 2);
        ctx.fill();
        ctx.beginPath();
        ctx.fillStyle = "#f6f3ff";
        ctx.arc(node.x, node.y, 4.5, 0, Math.PI * 2);
        ctx.fill();
      });

      heroTime += 16.7;
      if (!reduceMotion) requestAnimationFrame(renderHero);
    };

    renderHero();
    if (reduceMotion) window.addEventListener("resize", renderHero, { passive: true });
  }

  // Interactive spectral-sector visualizer.
  const reachabilityCanvas = document.getElementById("reachabilityCanvas");
  const modeSlider = document.getElementById("modeSlider");
  const modeOutput = document.getElementById("modeOutput");
  const sectorCount = document.getElementById("sectorCount");
  const rankCount = document.getElementById("rankCount");
  const resetOverlap = document.getElementById("resetOverlap");
  const spectrumButtons = [...document.querySelectorAll("[data-spectrum]")];

  if (reachabilityCanvas && modeSlider && modeOutput && sectorCount && rankCount) {
    const state = {
      modes: Number(modeSlider.value),
      spectrum: "simple",
      active: Array(Number(modeSlider.value)).fill(true),
      nodePositions: [],
      time: 0,
    };

    function sectorFor(index) {
      if (state.spectrum === "simple") return index;
      const groupCount = Math.min(4, Math.max(2, Math.round(state.modes / 3.2)));
      return Math.min(groupCount - 1, Math.floor(index * groupCount / state.modes));
    }

    function activeSectors() {
      const sectors = new Set();
      state.active.forEach((isActive, index) => {
        if (isActive) sectors.add(sectorFor(index));
      });
      return sectors;
    }

    function updateResult() {
      const count = activeSectors().size;
      modeOutput.textContent = String(state.modes);
      sectorCount.textContent = String(count);
      rankCount.textContent = String(count);
    }

    function drawReachability() {
      const { ctx, width, height } = fitCanvas(reachabilityCanvas);
      ctx.clearRect(0, 0, width, height);
      const stageHeight = height;
      const source = { x: width * 0.16, y: stageHeight * 0.52 };
      const xStart = width * 0.49;
      const xEnd = width * 0.88;
      const top = stageHeight * 0.12;
      const bottom = stageHeight * 0.88;
      const sectors = activeSectors();
      state.nodePositions = [];

      // Background grid.
      ctx.save();
      ctx.strokeStyle = "rgba(255,255,255,.045)";
      ctx.lineWidth = 1;
      for (let x = 40; x < width; x += 46) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, stageHeight); ctx.stroke();
      }
      for (let y = 34; y < stageHeight; y += 46) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
      }
      ctx.restore();

      // Sector bands in the degenerate view.
      if (state.spectrum === "degenerate") {
        const groupCount = Math.min(4, Math.max(2, Math.round(state.modes / 3.2)));
        for (let group = 0; group < groupCount; group += 1) {
          const indices = [...Array(state.modes).keys()].filter((i) => sectorFor(i) === group);
          if (!indices.length) continue;
          const firstY = top + (indices[0] / Math.max(1, state.modes - 1)) * (bottom - top);
          const lastY = top + (indices[indices.length - 1] / Math.max(1, state.modes - 1)) * (bottom - top);
          const y = firstY - 17;
          const h = Math.max(34, lastY - firstY + 34);
          ctx.fillStyle = group % 2 === 0 ? "rgba(168,156,255,.055)" : "rgba(114,215,198,.045)";
          ctx.strokeStyle = group % 2 === 0 ? "rgba(168,156,255,.18)" : "rgba(114,215,198,.16)";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.roundRect(xStart - 36, y, xEnd - xStart + 95, h, 15);
          ctx.fill(); ctx.stroke();
          ctx.fillStyle = "rgba(255,255,255,.35)";
          ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
          ctx.fillText(`ν${group + 1}`, xEnd + 31, y + h / 2 + 3);
        }
      }

      // Nodes and source-to-node curves.
      for (let index = 0; index < state.modes; index += 1) {
        const y = top + (index / Math.max(1, state.modes - 1)) * (bottom - top);
        const wave = Math.sin(index * 1.72 + state.modes * 0.31) * Math.min(40, width * 0.05);
        const node = { x: (index % 2 === 0 ? xEnd : xEnd - 20) + wave * 0.25, y, index };
        state.nodePositions.push(node);
        const p1 = { x: source.x + width * 0.18, y: source.y };
        const p2 = { x: xStart, y };

        ctx.strokeStyle = state.active[index] ? "rgba(113,183,255,.30)" : "rgba(255,255,255,.045)";
        ctx.lineWidth = state.active[index] ? 1.5 : 1;
        drawCurve(ctx, source, p1, p2, node);

        if (state.active[index] && !reduceMotion) {
          const t = (state.time * (0.00012 + (index % 3) * 0.000018) + index / state.modes) % 1;
          const point = cubicPoint(source, p1, p2, node, t);
          ctx.beginPath();
          ctx.fillStyle = index % 2 ? "#72d7c6" : "#a89cff";
          ctx.shadowColor = ctx.fillStyle;
          ctx.shadowBlur = 9;
          ctx.arc(point.x, point.y, 2.4, 0, Math.PI * 2);
          ctx.fill();
          ctx.shadowBlur = 0;
        }
      }

      // Source node.
      ctx.beginPath();
      ctx.fillStyle = "rgba(168,156,255,.12)";
      ctx.arc(source.x, source.y, 33, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.fillStyle = "#a89cff";
      ctx.shadowColor = "#a89cff";
      ctx.shadowBlur = 20;
      ctx.arc(source.x, source.y, 11, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = "rgba(255,255,255,.56)";
      ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.fillText("rank 1", source.x - 20, source.y + 53);

      // Mode nodes.
      state.nodePositions.forEach((node) => {
        const active = state.active[node.index];
        const sector = sectorFor(node.index);
        const sectorIsActive = sectors.has(sector);
        ctx.beginPath();
        ctx.fillStyle = active ? "rgba(114,215,198,.16)" : "rgba(255,255,255,.035)";
        ctx.arc(node.x, node.y, active ? 11 : 9, 0, Math.PI * 2);
        ctx.fill();
        ctx.beginPath();
        ctx.fillStyle = active ? (sectorIsActive ? "#f6f3ff" : "#aaa5b9") : "#4f4b5e";
        ctx.arc(node.x, node.y, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = active ? "rgba(255,255,255,.48)" : "rgba(255,255,255,.18)";
        ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
        ctx.fillText(`ω${node.index + 1}`, node.x - 34, node.y + 3);
      });

      ctx.fillStyle = "rgba(255,255,255,.32)";
      ctx.font = "10px ui-sans-serif, system-ui, sans-serif";
      ctx.fillText("click nodes to toggle overlap", width * 0.56, stageHeight - 17);

      state.time += 16.7;
      if (!reduceMotion) requestAnimationFrame(drawReachability);
    }

    modeSlider.addEventListener("input", () => {
      state.modes = Number(modeSlider.value);
      state.active = Array(state.modes).fill(true);
      updateResult();
      if (reduceMotion) drawReachability();
    });

    spectrumButtons.forEach((button) => {
      button.addEventListener("click", () => {
        state.spectrum = button.dataset.spectrum || "simple";
        spectrumButtons.forEach((item) => item.classList.toggle("active", item === button));
        updateResult();
        if (reduceMotion) drawReachability();
      });
    });

    resetOverlap?.addEventListener("click", () => {
      state.active = Array(state.modes).fill(true);
      updateResult();
      if (reduceMotion) drawReachability();
    });

    reachabilityCanvas.addEventListener("click", (event) => {
      const rect = reachabilityCanvas.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      let nearest = null;
      let distance = Infinity;
      state.nodePositions.forEach((node) => {
        const d = Math.hypot(node.x - x, node.y - y);
        if (d < distance) { nearest = node; distance = d; }
      });
      if (nearest && distance < 23) {
        state.active[nearest.index] = !state.active[nearest.index];
        updateResult();
        if (reduceMotion) drawReachability();
      }
    });

    updateResult();
    drawReachability();
    if (reduceMotion) window.addEventListener("resize", drawReachability, { passive: true });
  }

  // Copy helpers.
  document.querySelectorAll("[data-copy]").forEach((button) => {
    button.addEventListener("click", async () => {
      const value = button.getAttribute("data-copy") || "";
      const original = button.textContent;
      try {
        await navigator.clipboard.writeText(value);
        button.textContent = "Copied ✓";
      } catch {
        const area = document.createElement("textarea");
        area.value = value;
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        document.execCommand("copy");
        area.remove();
        button.textContent = "Copied ✓";
      }
      window.setTimeout(() => { button.textContent = original; }, 1800);
    });
  });
})();
