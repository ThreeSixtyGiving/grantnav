/**
 * Setup trigger handler for modal.
 * @param {HTMLElement} el - Modal element in the DOM.
 */
export function setModalTriggerHandler(el: HTMLElement): void {
    el.addEventListener('click', (event: MouseEvent) => {
        const target: string|undefined = (event.currentTarget as HTMLElement).dataset.id;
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
    });
};
