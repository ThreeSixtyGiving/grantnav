/**
 * Setup trigger handlers for modals.
 */
export function setModalTriggerHandlers(): void {
    document.querySelectorAll<HTMLElement>('.modal__trigger').forEach(function (el: HTMLElement) {
        el.onclick = function () {
            const target: string|null = el.getAttribute('data-id');
            if (!target) return;

            const modal = document.getElementById(target);
            if (!modal) return;

            const body: HTMLCollection = document.getElementsByTagName('body');

            if (modal.hasAttribute('aria-hidden')) {
                modal.removeAttribute('aria-hidden');
                modal.classList.add('modal--shown');
                body[0].classList.add('modal--shown');
            } else {
                modal.setAttribute('aria-hidden', '');
                modal.classList.remove('modal--shown');
                body[0].classList.remove('modal--shown');
            }
        };
    });
}

