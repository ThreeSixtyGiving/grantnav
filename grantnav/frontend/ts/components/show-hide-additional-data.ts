/**
 * Setup click handler for show/hide additional data buttons.
 * @param {HTMLElement} el - Button/anchor element to which to add the click handler.
 */
export function addShowHideAdditionalDataHandler(el: HTMLElement): void {
    el.addEventListener('click', (event: MouseEvent) => {
        const btn = event.currentTarget as HTMLButtonElement;
        const section = document.getElementById('additional-data-section');
        if (section) {
            if (section.style.display == 'none') {
                section.style.display = 'inline';
                btn.innerHTML = 'Hide Additional Data';
            } else {
                section.style.display = 'none';
                btn.innerHTML = 'Hide Additional Data';
            }
        }
  });
}
