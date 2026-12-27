import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import "../Styles/Login.css";
import banner from "../Images/auth-banner.jpg";
import { Field, Recaptcha } from "./AuthParts";

export default function LoginPage() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState(() => ({
    email: localStorage.getItem("rememberedEmail") || "",
    password: ""
  }));
  const [remember, setRemember] = useState(() => Boolean(localStorage.getItem("rememberedEmail")));
  const [captcha, setCaptcha] = useState("");
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  // Owner credentials - hardcoded
  const OWNER_EMAIL = "4su22ad058@sdmit.in";
  const OWNER_PASSWORD = "admin123";

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    setErrors((prev) => ({ ...prev, [name]: "", form: "" }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const next = {};
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) next.email = "Enter a valid email address.";
    if (formData.password.length < 6) next.password = "Password must be at least 6 characters.";
    if (!captcha) next.form = "Tick \u201cI\u2019m not a robot\u201d to continue.";
    setErrors(next);
    if (Object.keys(next).length) return;

    if (formData.email !== OWNER_EMAIL || formData.password !== OWNER_PASSWORD) {
      setErrors({ form: "Incorrect email or password." });
      return;
    }

    setLoading(true);
    if (remember) localStorage.setItem("rememberedEmail", formData.email);
    else localStorage.removeItem("rememberedEmail");
    localStorage.setItem("isAuthenticated", "true");
    localStorage.setItem("userName", "Owner");
    localStorage.setItem("userEmail", OWNER_EMAIL);
    localStorage.setItem("isOwner", "true");
    navigate("/");
  };

  return (
    <main className="auth-page">
      <div className="auth-hero"><img src={banner} alt="AI Fake Review Detection System using Machine Learning" /></div>
      <div className="auth-card">
        <form onSubmit={handleSubmit} noValidate>
          <Field label="Email Address" id="email" type="email" autoComplete="email"
            value={formData.email} onChange={handleChange} error={errors.email} />
          <Field label="Password" id="password" type="password" autoComplete="current-password"
            value={formData.password} onChange={handleChange} error={errors.password} />
          <Recaptcha onChange={setCaptcha} />
          <label className="auth-check">
            <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
            Remember Me
          </label>
          {errors.form && <p className="auth-error" role="alert">{errors.form}</p>}
          <button className="auth-submit" type="submit" disabled={loading}>Log In</button>
        </form>
        <p className="auth-switch">New here? <Link to="/signup">Register</Link></p>
      </div>
    </main>
  );
}
