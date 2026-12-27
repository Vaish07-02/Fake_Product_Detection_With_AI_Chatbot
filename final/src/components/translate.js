const CODES = ("en hi kn ta te ml mr bn gu pa or as ur ne si sa kok mai sd ar fa he tr ru uk pl cs sk hu ro bg el sr hr sl lt lv et fi sv no da is nl de fr es pt it ca ga cy " +
  "zh-CN zh-TW ja ko th vi id ms tl my km lo mn ka hy az kk uz ps am sw so ha yo ig zu af sq mk mt").split(" ");
const names = new Intl.DisplayNames(["en"], { type: "language" });

export const LANGUAGES = Object.fromEntries(CODES.map((c) => [names.of(c), c]));
const INDIAN = ["en", "hi", "kn", "ta", "te", "ml", "mr", "bn", "gu", "pa", "ur"];
export const speechCode = (name) => (INDIAN.includes(LANGUAGES[name]) ? `${LANGUAGES[name]}-IN` : LANGUAGES[name]);

// Asks Google's free web endpoint from the browser, then falls back to your backend.
export async function translateText(text, language) {
  const code = LANGUAGES[language];
  try {
    const res = await fetch("https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=auto&tl=" +
      code + "&q=" + encodeURIComponent(text));
    const data = await res.json();
    return data[0].map((part) => part[0]).join("");
  } catch (err) {
    console.warn("Direct translation failed, trying backend", err);
  }
  const res = await fetch("http://127.0.0.1:8000/translate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, target_code: code }),
  });
  const data = await res.json();
  if (data.error) throw new Error(data.error);
  return data.translated_text;
}