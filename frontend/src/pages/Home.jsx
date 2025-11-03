import React from "react";

function Home() {
  return (
    <div className="container mt-5">
      <h1 className="text-center text-primary mb-4">Welcome to HerHealth</h1>
      <p className="lead text-center">
        Our platform helps in the early detection of <strong>PCOS (Polycystic Ovary Syndrome)</strong>
        through a simple quiz-based system.  
        By answering health-related questions, women can get an early indication
        if they may be at risk of PCOS, helping them seek timely medical advice.
      </p>

      <div className="row mt-5">
        <div className="col-md-6">
          <img 
            src="https://img.freepik.com/free-vector/women-s-health-concept-illustration_114360-14928.jpg" 
            alt="PCOS Awareness" 
            className="img-fluid rounded shadow"
          />
        </div>
        <div className="col-md-6 d-flex align-items-center">
          <ul className="list-group list-group-flush fs-5">
            <li className="list-group-item">✅ Symptom-based quiz</li>
            <li className="list-group-item">✅ Early PCOS detection</li>
            <li className="list-group-item">✅ Awareness & guidance</li>
            <li className="list-group-item">✅ Privacy-focused</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Home;
