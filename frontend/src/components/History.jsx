import React, { useEffect, useState } from "react";
import { deleteGraph, downloadZip, getHistory } from "../apiService";
import "../css/History.css";

function GraphHistoryTable() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const data = await getHistory();
        console.log(JSON.stringify(data));
        setHistory(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  const formatDate = (dateString) => {
    try {
      return new Date(dateString).toLocaleString("en-GB", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      });
    } catch (e) {
      return "Invalid date";
    }
  };

  const handleDownload = async (id) => {
    try {
      await downloadZip(id);
    } catch (err) {
      console.error(`Download failed: ${err.message}`);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this entry?")) {
      return;
    }
    try {
      await deleteGraph(id);
      // Mise à jour de l'état après suppression
      setHistory((prev) => prev.filter((entry) => entry.id !== id));
    } catch (err) {
      setError(err.message);
    }
  };

  const handleViewInNewTab = (graphJson) => {
    // Ouvrir une nouvelle fenêtre pour afficher le graphique
    const newWindow = window.open("", "_blank");

    if (newWindow) {
      newWindow.document.write(
        '<html><head><title>Graph</title><script src="https://cdn.plot.ly/plotly-latest.min.js"></script></head><body>'
      );

      // Insérer un conteneur pour le graphique
      newWindow.document.write(
        '<div id="plotly-container" style="width: 100%; height: 100%;"></div>'
      );

      // Ajouter un script pour afficher le graphique
      newWindow.document.write(`
        <script>
          const plotData = ${JSON.stringify(graphJson)};
          Plotly.newPlot('plotly-container', plotData.data, plotData.layout);
        </script>
      `);

      newWindow.document.write("</body></html>");
      newWindow.document.close();
    } else {
      alert("Please allow popups for this website");
    }
  };

  return (
    <div className="logs-container">
      <h2>Graph History</h2>

      {loading ? (
        <div>Loading...</div>
      ) : error ? (
        <div className="error">Error: {error}</div>
      ) : history && history.length > 0 ? (
        <div className="overflow-x-auto">
          <table className="log">
            <thead>
              <tr>
                <th>ID</th>
                <th>User</th>
                <th>Title</th>
                <th>Date</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {history.map((entry) => (
                <tr key={entry.id}>
                  <td>{entry.id}</td>
                  <td>{entry.user || "Anonymous"}</td>
                  <td>{entry.title}</td>
                  <td>{formatDate(entry.created_at)}</td>
                  <td>
                    <div className="action-buttons">
                      <div
                        className="download-btn"
                        onClick={() => handleDownload(entry.id)}
                      >
                        <i className="fas fa-download"></i>
                      </div>
                      <div
                        className="view-btn"
                        onClick={() => handleViewInNewTab(entry.graph_json)}
                      >
                        <i className="fas fa-eye"></i>
                      </div>
                      <div
                        className="delete-btn"
                        onClick={() => handleDelete(entry.id)}
                      >
                        <i className="fas fa-times"></i>
                      </div>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="no-hist">No history available</div>
      )}
      <div className="no-hist-b-c">
        <p></p>
      </div>
    </div>
  );
}

export default GraphHistoryTable;
