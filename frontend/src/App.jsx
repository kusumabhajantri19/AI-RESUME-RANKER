import React, { useState } from "react";

function App() {
  const [jobDescription, setJobDescription] = useState("");
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setData(null);

    const formData = new FormData();
    formData.append("job_description", jobDescription);
    for (let i = 0; i < files.length; i++) {
      formData.append("resumes", files[i]);
    }

    try {
      const res = await fetch("http://127.0.0.1:8000/analyze-api/", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error("Server error: " + res.status);
      const json = await res.json();
      setData(json);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadLink = function (filename) {
    return "http://127.0.0.1:8000/download/" + filename + "/";
  };

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h1>📊 AI Resume Ranker (React)</h1>

      <form onSubmit={handleSubmit} style={{ marginBottom: 30 }}>
        <div style={{ marginBottom: 10 }}>
          <textarea
            placeholder="Paste job description here..."
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            rows={5}
            style={{ width: "100%" }}
          />
        </div>
        <div style={{ marginBottom: 10 }}>
          <input
            type="file"
            multiple
            accept="application/pdf"
            onChange={(e) => setFiles(e.target.files)}
          />
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "Analyzing..." : "Analyze"}
        </button>
      </form>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {data && (
        <div>
          <h2>📈 Ranking Chart</h2>
          <img
            src={"http://127.0.0.1:8000" + data.chart_path}
            alt="Ranking Chart"
            style={{ maxWidth: "100%" }}
          />

          <h2>📄 Resume Comparison</h2>
          <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
            <thead>
              <tr>
                <th>Name</th>
                <th>Score</th>
                <th>Matched</th>
                <th>Missing</th>
                <th>Status</th>
                <th>Improved Resume</th>
                <th>Email Status</th>
              </tr>
            </thead>
            <tbody>
              {data.results.map((r, i) => (
                <tr key={i} style={{ background: r.score >= 70 ? "#e8f5e9" : "#fdecea" }}>
                  <td>{r.name}</td>
                  <td>{r.score}%</td>
                  <td>{r.matched.join(", ") || "None"}</td>
                  <td>{r.missing.join(", ") || "None"}</td>
                  <td>{r.score >= 70 ? "✅ Selected" : "❌ Not Selected"}</td>
                  <td>
                    {r.improved_filename
                      ? React.createElement(
                          "a",
                          { href: downloadLink(r.improved_filename), target: "_blank", rel: "noreferrer" },
                          "Download"
                        )
                      : "-"}
                  </td>
                  <td>{r.email_status.sent ? "Sent ✅" : "Failed ❌"}</td>
                </tr>
              ))}
            </tbody>
          </table>

          {data.youtube_links && data.youtube_links.length > 0 && (
            <div>
              <h2>🎥 YouTube Recommendations</h2>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 15 }}>
                {data.youtube_links.map((link, i) => (
                  <iframe
                    key={i}
                    width="350"
                    height="200"
                    src={link}
                    title={"video-" + i}
                    frameBorder="0"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                  ></iframe>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default App;