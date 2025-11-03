// frontend/src/components/PCOSForm.jsx
import React, { useState } from "react";
import api from "../api"; // your axios instance or use fetch

const FEATURE_LIST = [
  "Age","Weight","Height","BMI","Cycle","Hip","Waist","Waist:HipRatio",
  "WeightGain","HairGrowth","SkinDarkening","HairLoss","Acne"
];

const BINARY_FIELDS = new Set([
  "WeightGain","HairGrowth","SkinDarkening","HairLoss","Acne"
]);

export default function PCOSForm() {
  const initial = FEATURE_LIST.reduce((acc, f) => ({ ...acc, [f]: "" }), {});
  const [form, setForm] = useState(initial);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const onChange = (e) => {
    const name = e.target.name;
    const val = e.target.value;
    setForm(prev => ({ ...prev, [name]: val }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Build payload with numeric conversions
      const payload = {};
      for (const f of FEATURE_LIST) {
        let v = form[f];
        if (v === "" || v === null) {
          payload[f] = null; // backend will fill with median
          continue;
        }
        if (BINARY_FIELDS.has(f)) {
          // allow user to enter 0/1 or yes/no
          if (v === "Yes" || v === "yes") payload[f] = 1;
          else if (v === "No" || v === "no") payload[f] = 0;
          else payload[f] = Number(v);
        } else {
          payload[f] = Number(v);
        }
      }

      // Use axios instance 'api' or fetch
      const res = await api.post("/predict", payload);
      setResult(res.data);
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || err.message || "Prediction error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mt-4">
      <h3>PCOS Prediction</h3>
      <form onSubmit={handleSubmit} className="row g-3">
        {FEATURE_LIST.map((f) => (
          <div className="col-md-4" key={f}>
            <label className="form-label">{f}</label>
            {BINARY_FIELDS.has(f) ? (
              <select name={f} value={form[f]} onChange={onChange} className="form-select" required>
                <option value="">Select</option>
                <option value="1">Yes</option>
                <option value="0">No</option>
              </select>
            ) : (
              <input
                name={f}
                type="number"
                step="any"
                className="form-control"
                value={form[f]}
                onChange={onChange}
                required
              />
            )}
          </div>
        ))}

        <div className="col-12">
          <button className="btn btn-primary" disabled={loading}>
            {loading ? "Predicting..." : "Predict PCOS"}
          </button>
        </div>
      </form>

      {result && (
        <div className="mt-4 alert alert-info">
          <strong>Prediction:</strong> {result.prediction === 1 ? "PCOS Likely" : "No PCOS"} <br />
          <strong>Probability (PCOS):</strong> {(result.probability * 100).toFixed(2)} %
        </div>
      )}
    </div>
  );
}
