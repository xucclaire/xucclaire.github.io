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
