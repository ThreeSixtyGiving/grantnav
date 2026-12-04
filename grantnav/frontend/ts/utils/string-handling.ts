/**
 * Truncate a string beyond a specified length.
 * @param {string} s - A string to truncate.
 * @param {number} len - Length to truncate beyond.
 * @returns {string}
 */
export function truncate(s: string, len: number): string {
    if (s.length > len) {
        return s.substring(0, len) + '...';
    } else {
        return s;
    }
}
