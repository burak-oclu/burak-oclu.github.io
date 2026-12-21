(() => {
  const root = document.documentElement;
  root.classList.add("bo-js");
  const menu = document.getElementById("bo-menu-toggle"),
    nav = document.getElementById("bo-navigation"),
    theme = document.getElementById("bo-theme");
  const mobile = window.matchMedia("(max-width:980px)");
  const close = () => {
    nav?.classList.remove("bo-open");
    menu?.setAttribute("aria-expanded", "false");
    menu?.setAttribute("aria-label", "Open navigation");
  };
  if (menu && nav) {
    close();
    window.addEventListener("pageshow", close);
    menu.addEventListener("click", () => {
      const open = nav.classList.toggle("bo-open");
      menu.setAttribute("aria-expanded", String(open));
      menu.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    });
    nav.addEventListener("click", (e) => {
      if (e.target.closest("a")) close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && nav.classList.contains("bo-open")) {
        close();
        menu.focus();
      }
    });
    document.addEventListener("click", (e) => {
      if (!e.target.closest(".bo-header")) close();
    });
    mobile.addEventListener?.("change", close);
  }
  function setTheme(value) {
    root.dataset.theme = value;
    theme?.setAttribute("aria-label", value === "dark" ? "Switch to light theme" : "Switch to dark theme");
    if (theme) {
      const path = theme.querySelector("path");
      path?.setAttribute(
        "d",
        value === "dark"
          ? "M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M19 5l-2 2M7 17l-2 2M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z"
          : "M20 15.5A8.5 8.5 0 0 1 8.5 4 8.5 8.5 0 1 0 20 15.5Z"
      );
    }
  }
  let saved;
  try {
    saved = localStorage.getItem("burak-theme");
  } catch {}
  setTheme(saved === "dark" ? "dark" : "light");
  theme?.addEventListener("click", () => {
    const value = root.dataset.theme === "dark" ? "light" : "dark";
    setTheme(value);
    try {
      localStorage.setItem("burak-theme", value);
    } catch {}
  });
})();
