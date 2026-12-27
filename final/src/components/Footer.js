import React from "react";
import { useLocation } from "react-router-dom";

// page: [title, message, three short points, style]
const FOOTERS = {
  "/login": ["Welcome back", "Sign in to check product reviews before you buy.", ["Review checks", "Price negotiation", "Smart shopping"], "dark"],
  "/signup": ["Join us", "Create your account to start shopping with more confidence.", ["Quick form", "Simple steps", "Shop wisely"], "dark"],
  "/": ["Shop with confidence", "Read beyond the star rating.", ["Review analysis", "Fraud awareness", "Clear insights"], "orange"],
  "/detect": ["How to read your results", "A result is an estimate, not proof. Read the reviews before deciding.", ["Real", "Suspicious", "Fake"], "light"],
  "/chatbotpage": ["Bargaining tips", "Start fair, compare options and accept when the price suits you.", ["Compare", "Offer", "Confirm"], "coral"],
  "/about": ["Our project", "AI Driven Reviews Monitoring using ML and Price Negotiating System.", ["Machine learning", "Review monitoring", "Negotiating chatbot"], "cream"],
  "/contact": ["We’d like to hear from you", "Questions or feedback about the project are welcome.", ["fakereviews@support.com", "Bengaluru, India"], "brown"],
};

export default function Footer() {
  const { pathname } = useLocation();
  const [title, message, points, style] = FOOTERS[pathname] || FOOTERS["/"];
  return (
    <footer className={`site-footer footer-${style}`}>
      <div>
        <strong>{title}</strong>
        <p>{message}</p>
      </div>
      <ul>{points.map((point) => <li key={point}>{point}</li>)}</ul>
      <small>© {new Date().getFullYear()} Fake Product Reviews Detector</small>
    </footer>
  );
}
