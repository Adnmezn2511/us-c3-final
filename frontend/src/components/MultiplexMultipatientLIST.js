import React, { useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

function MultiplexMultipatientLIST() {
    useEffect(() => {
        document.title = "GM | Multipatient Graph List";
    }, []);

    const navigate = useNavigate();
    const location = useLocation();

  const { graphData } = location.state || {};
  const graphList = Array.isArray(graphData) ? graphData : [];

  const openGraphInNewTab = (graph, index) => {
    const newWindow = window.open("", "_blank");

    if (!newWindow) {
      console.error("Impossible d'ouvrir un nouvel onglet.");
      return;
    }

    const title = graph?.layout?.title?.text || `Graph ${index + 1}`;

    newWindow.document.write(
      `<html><head><title>${title}</title><script src="https://cdn.plot.ly/plotly-latest.min.js"></script></head><body>`
    );
    newWindow.document.write(
      '<div id="plotly-container" style="width: 100%; height: 100vh;"></div>'
    );
    newWindow.document.write(`
      <script>
        const plotData = ${JSON.stringify(graph)};
        Plotly.newPlot('plotly-container', plotData.data, plotData.layout);
      </script>
    `);
    newWindow.document.write("</body></html>");
    newWindow.document.close();
  };

  if (!graphList.length) {
    return (
      <div className="multipatient-list-container">
        <div className="mml-container">
          <h2 className="mml-title">No graph available</h2>
          <p>Launch the multipatient random walk first.</p>
          <button
            type="button"
            className="mml-button"
            onClick={() => navigate("/multiplex/multipatient")}
          >
            Back to parameters
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="algo-options-container">
      <div className="mml-container">
        <h2 className="mml-title">Generated graphs</h2>

        <ul style={{ listStyle: "none", padding: 0, margin: "1rem 0" }}>
          {graphList.map((graph, index) => {
            const graphTitle = graph?.layout?.title?.text || `Graph ${index + 1}`;

            return (
              <li
                key={index}
                className="mml-graph-line"
              >
                <span>{graphTitle}</span>
                <button
                  type="button"
                  className="mml-button"
                  onClick={() => openGraphInNewTab(graph, index)}
                >
                  Open
                </button>
              </li>
            );
          })}
        </ul>

        <Link to="/multiplex/multipatient" className="mmma-change-couche">
          <i className="fas fa-chevron-left fa-xs"></i>
          <i className="fas fa-chevron-left fa-xs"></i>
          <i className="fas fa-chevron-left fa-xs"></i>
        </Link>
      </div>
    </div>
  );
}

export default MultiplexMultipatientLIST;
