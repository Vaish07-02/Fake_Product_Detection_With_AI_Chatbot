import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import "../Styles/Login.css";
import banner from "../Images/auth-banner.jpg";
import { Field, Recaptcha } from "./AuthParts";

const SignUpPage = () => {
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "", confirmPassword: "" });
  const [captcha, setCaptcha] = useState("");
  const [error, setError] = useState("");
  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSignup = (e) => {
    e.preventDefault();
    if (form.password !== form.confirmPassword) return setError("Passwords do not match.");
    if (!captcha) return setError("Tick “I’m not a robot” to continue.");
    setError("");
    alert("Account created successfully!");
    navigate("/login");
  };

  const field = (id, label, type, autoComplete, extra) => (
    <Field id={id} label={label} type={type} autoComplete={autoComplete}
      value={form[id]} onChange={update} required {...extra} />
  );

  return (
    <main className="auth-page">
      <div className="auth-hero"><img src={banner} alt="AI Fake Review Detection System using Machine Learning" /></div>
      <div className="auth-card">
        <form onSubmit={handleSignup}>
          {field("name", "Full Name", "text", "name")}
          {field("email", "Email Address", "email", "email")}
          {field("password", "Password", "password", "new-password", { minLength: 6 })}
          {field("confirmPassword", "Confirm Password", "password", "new-password", { minLength: 6 })}
          <Recaptcha onChange={setCaptcha} />
          {error && <p className="auth-error" role="alert">{error}</p>}
          <button className="auth-submit" type="submit">Register</button>
        </form>
        <p className="auth-switch">Already have an account? <Link to="/login">Log In</Link></p>
      </div>
    </main>
  );
};
export default SignUpPage;
