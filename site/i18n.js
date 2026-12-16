// Edition is determined by the document, never by the browser's preference.
// Controllers share one model and choose only presentation strings here.
export const japanese = document.documentElement.lang === "ja";
export const T = (english, japaneseText) => japanese ? japaneseText : english;
