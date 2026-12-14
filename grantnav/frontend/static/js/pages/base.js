// grantnav/frontend/ts/components/show-hide-additional-data.ts
function addShowHideAdditionalDataHandler(el) {
  el.addEventListener("click", (event) => {
    const btn = event.currentTarget;
    const section = document.getElementById("additional-data-section");
    if (section) {
      if (section.style.display == "none") {
        section.style.display = "inline";
        btn.innerHTML = "Hide Additional Data";
      } else {
        section.style.display = "none";
        btn.innerHTML = "Hide Additional Data";
      }
    }
  });
}

// grantnav/frontend/ts/components/modals.ts
function setModalTriggerHandler(el) {
  el.addEventListener("click", (event) => {
    const target = event.currentTarget.dataset.id;
    if (!target) return;
    const modal = document.getElementById(target);
    if (!modal) return;
    const body = document.getElementsByTagName("body");
    if (modal.hasAttribute("aria-hidden")) {
      modal.removeAttribute("aria-hidden");
      modal.classList.add("modal--shown");
      body[0].classList.add("modal--shown");
    } else {
      modal.setAttribute("aria-hidden", "");
      modal.classList.remove("modal--shown");
      body[0].classList.remove("modal--shown");
    }
  });
}

// grantnav/frontend/ts/pages/base.ts
document.querySelectorAll('[data-component="show-hide-additional-data-button"]').forEach(addShowHideAdditionalDataHandler);
document.querySelectorAll('[data-component="modal-trigger"]').forEach(setModalTriggerHandler);
document.addEventListener("DOMContentLoaded", () => {
  setTimeout(() => {
    const links = document.getElementsByTagName("a");
    for (const link of links) {
      if (link.href.startsWith(window.location.origin + document.body.dataset.searchPath)) {
        try {
          const url = new URL(link.href);
          url.searchParams.set("a", "1");
          link.href = url.toString();
        } catch (e) {
          console.error("Error processing link href:", link.href, e);
        }
      }
    }
  }, 500);
});
