import React, { useEffect } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import "../Styles/Navbar.css";
import logo from "../Images/fake-review-logo.png";

const Navbar = () => {
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    window.googleTranslateElementInit = () => {
      if (window.google?.translate?.TranslateElement && document.getElementById("google_translate_element")) {
        new window.google.translate.TranslateElement({ pageLanguage: "en", layout: window.google.translate.TranslateElement.InlineLayout.SIMPLE }, "google_translate_element");
      }
    };
    if (!document.getElementById("google-translate-script")) {
      const script = document.createElement("script");
      script.id = "google-translate-script";
      script.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
      script.async = true;
      document.body.appendChild(script);
    } else if (window.google?.translate) window.googleTranslateElementInit();
  }, []);

  const handleLogout = () => {
    ["isAuthenticated", "userName", "userEmail", "isOwner"].forEach((key) => localStorage.removeItem(key));
    navigate("/login");
  };

  const userName = localStorage.getItem("userName") || "User";
  const links = [["Home", "/"], ["Detect", "/detect"], ["Chatbot", "/chatbotpage"], ["About", "/about"], ["Contact", "/contact"]];

  return (
    <header className="navbar">
      <Link to="/" className="brand-link" aria-label="Fake Review Detector home"><img src={logo} alt="Fake Review Detector" className="brand-logo" /></Link>
      <nav className="nav-links" aria-label="Main navigation">
        {links.map(([label, path]) => <Link key={path} className={location.pathname === path ? "active" : ""} to={path}>{label}</Link>)}
      </nav>
      <div className="nav-actions">
        <div className="translate-wrap"><div id="google_translate_element" /></div>
        <span className="user-name" title={userName}><span className="user-avatar">♟</span><span>{userName}</span></span>
        <button className="logout-btn" onClick={handleLogout}>Logout</button>
      </div>
    </header>
  );
};
export default Navbar;
