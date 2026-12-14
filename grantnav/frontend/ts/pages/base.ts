import { addShowHideAdditionalDataHandler } from '../components/show-hide-additional-data.ts';
import { setModalTriggerHandler } from '../components/modals.ts';

document.querySelectorAll<HTMLElement>('[data-component="show-hide-additional-data-button"]').forEach(addShowHideAdditionalDataHandler);

document.querySelectorAll<HTMLElement>('[data-component="modal-trigger"]').forEach(setModalTriggerHandler);

document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        const links = document.getElementsByTagName('a');
        for (const link of links) {
            if (link.href.startsWith(window.location.origin + document.body.dataset.searchPath)) {
                try {
                    const url = new URL(link.href);
                    url.searchParams.set('a', '1');
                    link.href = url.toString();
                } catch (e) {
                    console.error('Error processing link href:', link.href, e);
                }
            }
        }
    }, 500); // 500 milliseconds delay
});
