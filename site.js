const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
document.getElementById("year").textContent = new Date().getFullYear();

// Art tabs
const tabs = document.querySelectorAll('[role="tab"]');
tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", on);
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
  });
});

// Art carousels
document.querySelectorAll(".carousel").forEach((carousel) => {
  const track = carousel.querySelector(".car-track");
  const prev = carousel.querySelector(".prev");
  const next = carousel.querySelector(".next");
  const update = () => {
    const max = track.scrollWidth - track.clientWidth;
    const atStart = track.scrollLeft <= 2;
    const atEnd = track.scrollLeft >= max - 2;
    carousel.classList.toggle("scrollable", max > 2);
    carousel.classList.toggle("at-start", atStart);
    carousel.classList.toggle("at-end", atEnd);
    prev.disabled = atStart;
    next.disabled = atEnd;
  };
  const step = (dir) =>
    track.scrollBy({ left: dir * track.clientWidth * 0.8, behavior: reduceMotion ? "auto" : "smooth" });
  prev.addEventListener("click", () => step(-1));
  next.addEventListener("click", () => step(1));
  track.addEventListener("scroll", update, { passive: true });
  new ResizeObserver(update).observe(track); // also runs when a hidden tab is shown
});

// Lightbox
const box = document.getElementById("lightbox");
document.querySelectorAll(".art-item").forEach((a) => {
  a.addEventListener("click", (e) => {
    e.preventDefault();
    const img = box.querySelector("img");
    img.src = a.href;
    img.alt = a.querySelector("img").alt;
    box.showModal();
  });
});
box.addEventListener("click", () => box.close());

// Move the nav to a side rail once the hero scrolls out of view
const hero = document.getElementById("home");
if (hero) {
  new IntersectionObserver(([entry]) => {
    document.body.classList.toggle("rail-on", !entry.isIntersecting);
  }, { rootMargin: "-120px 0px 0px 0px" }).observe(hero);

  // Highlight the section currently in the middle of the screen
  const navLinks = document.querySelectorAll('.site-header nav a, .rail a');
  const spy = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      navLinks.forEach((a) => {
        const on = a.getAttribute("href") === "#" + entry.target.id;
        on ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
      });
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  document.querySelectorAll("main > section[id]").forEach((s) => spy.observe(s));
}
