import React, { useEffect, useRef, useState } from "react";

// Google's public TEST key: always passes. Set REACT_APP_RECAPTCHA_SITE_KEY for a real one.
const SITE_KEY =
  process.env.REACT_APP_RECAPTCHA_SITE_KEY || "6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI";

export function Recaptcha({ onChange }) {
  const box = useRef(null);
  const latest = useRef(onChange);
  latest.current = onChange;

  useEffect(() => {
    const host = box.current;
    let timer;
    const render = () => {
      if (window.grecaptcha?.render) {
        const slot = document.createElement("div");
        host.replaceChildren(slot);
        window.grecaptcha.render(slot, {
          sitekey: SITE_KEY,
          callback: (token) => latest.current(token),
          "expired-callback": () => latest.current(""),
        });
      } else {
        timer = setTimeout(render, 200);
      }
    };
    if (!document.getElementById("recaptcha-script")) {
      const script = document.createElement("script");
      script.id = "recaptcha-script";
      script.src = "https://www.google.com/recaptcha/api.js?render=explicit";
      script.async = true;
      document.body.appendChild(script);
    }
    render();
    return () => {
      clearTimeout(timer);
      host.replaceChildren();
    };
  }, []);

  return <div className="auth-captcha" ref={box} />;
}

export function Field({ label, id, error, type = "text", ...props }) {
  const [show, setShow] = useState(false);
  const isPassword = type === "password";
  return (
    <div className="auth-field">
      <label htmlFor={id}>{label}</label>
      <div className="auth-input">
        <input id={id} name={id} type={isPassword && show ? "text" : type}
          aria-invalid={Boolean(error)} {...props} />
        {isPassword && (
          <button type="button" className="auth-eye" onClick={() => setShow(!show)}
            aria-label={show ? "Hide password" : "Show password"} aria-pressed={show}>
            <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
              <path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z" fill="none" stroke="currentColor" strokeWidth="2" />
              <circle cx="12" cy="12" r="3.5" fill="currentColor" />
              {show && <path d="M3 21L21 3" stroke="currentColor" strokeWidth="2" />}
            </svg>
          </button>
        )}
      </div>
      {error && <span className="auth-error">{error}</span>}
    </div>
  );
}
