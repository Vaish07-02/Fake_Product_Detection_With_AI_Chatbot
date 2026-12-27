import person from "../Images/home-person.jpg";
import magnifier from "../Images/home-magnifier.jpg";
import scam from "../Images/home-scam.jpg";
import reviewsArt from "../Images/home-reviews.png";
import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../Styles/HomePage.css";

const HomePage = () => {
  const navigate = useNavigate();

  return (
    <main className="home">
      <section className="home-hero">
        <div className="hero-copy">
          <div className="hero-eyebrow"><span /> CHECK REVIEWS. RESEARCH WEBSITES.</div>
          <h1>AI Driven Reviews Monitoring <em>using ML</em> and <em>Price Negotiating System</em></h1>
          <p>Spot suspicious review patterns and inspect unfamiliar reviews before you buy. Explore products, with clear explanations of what the information can support.</p>
          <div className="hero-trust"><span>✓</span> Make more informed decisions before you buy.</div>
        </div>
        <div className="hero-visual"><img className="art-main" src={person} alt="Review trust score dashboard" />
          <img src={reviewsArt} alt="Fake reviews illustration" />
          <img src={magnifier} alt="Magnifying glass over fake reviews" /></div>
        <div className="hero-bottom-wave" />
      </section>
      <section className="feature-strip" aria-label="Platform features">
        <div><b>◎</b><span><strong>Review analysis</strong><small>Spot suspicious review patterns</small></span></div>
        <div><b>🛡</b><span><strong>Fraud awareness</strong><small>Make safer online decisions</small></span></div>
        <div><b>▥</b><span><strong>Clear insights</strong><small>Understand the results</small></span></div>
      </section>
      <section className="scam-banner">
        <img src={scam} alt="Scam warning" />
        <div><h2>Don’t fall for a scam</h2><p>Misleading reviews can push you towards a poor purchase. Check the reviews, compare sellers and think twice about offers that look too good.</p></div>
      </section>
    </main>
  );
};
export default HomePage;
