import React, { useState } from "react";
import { LANGUAGES, speechCode, translateText } from "../translate";

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

export default function CallTranslator() {
  const [mine, setMine] = useState("English");
  const [theirs, setTheirs] = useState("Hindi");
  const [ready, setReady] = useState(false);
  const [text, setText] = useState("");
  const [fromMe, setFromMe] = useState(true);
  const [result, setResult] = useState("");
  const source = fromMe ? mine : theirs;
  const target = fromMe ? theirs : mine;

  const choose = (label, value, set) => (
    <label>{label}{" "}
      <select value={value} onChange={(e) => set(e.target.value)}>
        {Object.keys(LANGUAGES).map((l) => <option key={l}>{l}</option>)}
      </select>
    </label>
  );

  if (!ready) {
    return (
      <div className="call-translator">
        <h3>Choose languages before you talk</h3>
        <div>{choose("My language", mine, setMine)}</div>
        <div>{choose("Other person’s language", theirs, setTheirs)}</div>
        <button type="button" onClick={() => setReady(true)}>Start talking</button>
      </div>
    );
  }

  const listen = () => {
    const mic = new Recognition();
    mic.lang = speechCode(source);
    mic.onresult = (e) => setText(e.results[0][0].transcript);
    mic.onerror = () => setResult("Could not hear. Allow the microphone and try again.");
    mic.start();
  };
  const translate = async () => {
    if (!text.trim()) return;
    setResult("Translating...");
    try {
      setResult(await translateText(text, target));
    } catch {
      setResult("Could not translate. Check your internet connection.");
    }
  };
  const speak = () => {
    const speech = new SpeechSynthesisUtterance(result);
    speech.lang = speechCode(target);
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(speech);
  };
  const turn = (me) => { setFromMe(me); setText(""); setResult(""); };

  return (
    <div className="call-translator">
      <h3>{source} → {target}</h3>
      <div>
        <button type="button" disabled={fromMe} onClick={() => turn(true)}>I am talking</button>
        <button type="button" disabled={!fromMe} onClick={() => turn(false)}>Other person is talking</button>
      </div>
      <textarea rows="2" value={text} onChange={(e) => setText(e.target.value)} placeholder={`Type or speak in ${source}`} />
      <div>
        {Recognition && <button type="button" onClick={listen}>Speak</button>}
        <button type="button" onClick={translate}>Translate</button>
        <button type="button" onClick={speak} disabled={!result}>Listen</button>
        <button type="button" onClick={() => setReady(false)}>Change languages</button>
      </div>
      {result && <p aria-live="polite">{result}</p>}
    </div>
  );
}