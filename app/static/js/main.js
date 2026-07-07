(() => {
  const body = document.body;
  const savedTheme = localStorage.getItem("velocity-theme");
  if (savedTheme) body.dataset.theme = savedTheme;

  document.querySelector("[data-theme-toggle]")?.addEventListener("click", () => {
    body.dataset.theme = body.dataset.theme === "light" ? "" : "light";
    localStorage.setItem("velocity-theme", body.dataset.theme || "dark");
  });

  document.querySelector("[data-nav-toggle]")?.addEventListener("click", () => {
    document.querySelector("[data-nav]")?.classList.toggle("open");
  });

  const rotator = document.querySelector("[data-rotator]");
  if (rotator) {
    const values = rotator.dataset.rotator.split("|");
    let index = 0;
    setInterval(() => {
      index = (index + 1) % values.length;
      rotator.animate([{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "translateY(0)" }], { duration: 420 });
      rotator.textContent = values[index];
    }, 2600);
  }

  document.querySelectorAll("[data-slider]").forEach((slider) => {
    const slides = [...slider.querySelectorAll(".ad-slide")];
    if (slides.length < 2) return;
    let index = 0;
    setInterval(() => {
      slides[index].classList.remove("active");
      index = (index + 1) % slides.length;
      slides[index].classList.add("active");
    }, 4200);
  });

  const formatRs = (value) => `Rs ${Number(value || 0).toLocaleString("en-IN")}`;

  const updateEmi = async () => {
    const principal = document.querySelector("[data-emi-principal]");
    const rate = document.querySelector("[data-emi-rate]");
    const months = document.querySelector("[data-emi-months]");
    const output = document.querySelector("[data-emi-output]");
    if (!principal || !rate || !months || !output) return;
    const response = await fetch(`/api/calculator/emi?principal=${principal.value}&rate=${rate.value}&months=${months.value}`);
    const data = await response.json();
    output.textContent = `${formatRs(data.emi)} / month`;
  };
  document.querySelectorAll("[data-emi-principal], [data-emi-rate], [data-emi-months]").forEach((input) => input.addEventListener("input", updateEmi));
  updateEmi();

  const bindSimpleCalculator = (selector, callback) => {
    const inputs = document.querySelectorAll(selector);
    inputs.forEach((input) => input.addEventListener("input", callback));
    callback();
  };

  bindSimpleCalculator("[data-insurance-price], [data-insurance-engine]", async () => {
    const price = document.querySelector("[data-insurance-price]");
    const engine = document.querySelector("[data-insurance-engine]");
    const output = document.querySelector("[data-insurance-output]");
    if (!price || !engine || !output) return;
    const response = await fetch(`/api/calculator/insurance?price=${price.value}&engine_cc=${engine.value}`);
    const data = await response.json();
    output.textContent = formatRs(data.estimate);
  });

  bindSimpleCalculator("[data-trade-price], [data-trade-age], [data-trade-condition]", async () => {
    const price = document.querySelector("[data-trade-price]");
    const age = document.querySelector("[data-trade-age]");
    const condition = document.querySelector("[data-trade-condition]");
    const output = document.querySelector("[data-trade-output]");
    if (!price || !age || !condition || !output) return;
    const response = await fetch(`/api/calculator/trade-in?price=${price.value}&age=${age.value}&condition=${condition.value}`);
    const data = await response.json();
    output.textContent = formatRs(data.estimate);
  });

  document.querySelectorAll("[data-countdown]").forEach((node) => {
    const end = new Date(node.dataset.countdown).getTime();
    const tick = () => {
      const distance = end - Date.now();
      if (distance <= 0) {
        node.textContent = "Offer ending soon";
        return;
      }
      const days = Math.floor(distance / 86400000);
      const hours = Math.floor((distance % 86400000) / 3600000);
      const minutes = Math.floor((distance % 3600000) / 60000);
      node.textContent = `${days}d ${hours}h ${minutes}m left`;
    };
    tick();
    setInterval(tick, 60000);
  });

  document.querySelectorAll("[data-showroom] article").forEach((card) => {
    card.addEventListener("mousemove", (event) => {
      const bounds = card.getBoundingClientRect();
      const x = ((event.clientX - bounds.left) / bounds.width - 0.5) * 18;
      const y = ((event.clientY - bounds.top) / bounds.height - 0.5) * -18;
      card.style.transform = `rotateY(${x}deg) rotateX(${y}deg)`;
    });
    card.addEventListener("mouseleave", () => {
      card.style.transform = "rotateY(0) rotateX(0)";
    });
  });

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/static/js/service-worker.js").catch(() => {});
  }
})();
