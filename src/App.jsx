import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleFileChange = (event) => {
    const file = event.target.files[0];

    if (file) {
      setSelectedFile(file);
      setMessage("");
    }
  };

  const handleProcess = async (action) => {
    if (!selectedFile) {
      setMessage("Please select a file.");
      return;
    }

    if (!password) {
      setMessage("Please enter a password.");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const formData = new FormData();

      // Send file
      formData.append("file", selectedFile);

      // Send password
      formData.append("password", password);

      // Tell backend what operation to perform
      formData.append("action", action);

      // Use the single /api endpoint
      const response = await axios.post("/api", formData, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(
        new Blob([response.data])
      );

      const link = document.createElement("a");

      link.href = url;

      if (action === "encrypt") {
        link.download = `${selectedFile.name}.encrypted`;
      } else {
        link.download = selectedFile.name.replace(".encrypted", "");
      }

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);

      setMessage(
        `File ${
          action === "encrypt" ? "encrypted" : "decrypted"
        } successfully!`
      );

    } catch (error) {
      console.error("API Error:", error);

      // Since responseType is blob, backend errors may arrive as Blob
      if (error.response?.data instanceof Blob) {
        try {
          const errorText = await error.response.data.text();
          const errorData = JSON.parse(errorText);

          setMessage(
            `Error: ${errorData.detail || "Something went wrong."}`
          );
        } catch {
          setMessage("Something went wrong.");
        }
      } else {
        setMessage("Unable to connect to the server.");
      }
    }

    setLoading(false);
  };

  return (
    <div className="app">
      <div className="container">
        <h1>🔐 Secure File</h1>

        <p className="subtitle">
          Encrypt and decrypt your files securely using AES-256 encryption.
        </p>

        <div className="card">
          <label className="file-label">
            {selectedFile ? selectedFile.name : "Choose a file"}

            <input
              type="file"
              onChange={handleFileChange}
            />
          </label>

          {selectedFile && (
            <p className="file-info">
              Selected: {selectedFile.name}
            </p>
          )}

          <input
            type="password"
            placeholder="Enter encryption password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <div className="buttons">
            <button
              onClick={() => handleProcess("encrypt")}
              disabled={loading}
            >
              {loading ? "Processing..." : "Encrypt File"}
            </button>

            <button
              onClick={() => handleProcess("decrypt")}
              disabled={loading}
              className="decrypt-btn"
            >
              {loading ? "Processing..." : "Decrypt File"}
            </button>
          </div>

          {message && (
            <p className="message">{message}</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;