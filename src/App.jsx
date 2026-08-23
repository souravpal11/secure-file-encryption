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

    const MAX_FILE_SIZE = 4 * 1024 * 1024;

    if (selectedFile.size > MAX_FILE_SIZE) {
      setMessage("File is too large. Please select a file smaller than 4 MB.");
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

      formData.append("file", selectedFile);
      formData.append("password", password);
      formData.append("action", action);

      const response = await axios.post("/api", formData, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));

      const link = document.createElement("a");

      link.href = url;

      // Get original filename from backend
      const contentDisposition = response.headers["content-disposition"];

      let filename;

      if (contentDisposition) {
        const match = contentDisposition.match(/filename="?([^"]+)"?/);

        if (match && match[1]) {
          filename = match[1];
        }
      }

      // Fallback filename
      if (!filename) {
        if (action === "encrypt") {
          filename = `${selectedFile.name}.encrypted`;
        } else {
          filename = "decrypted_file";
        }
      }

      link.download = filename;

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);

      setMessage(
        `File ${
          action === "encrypt" ? "encrypted" : "decrypted"
        } successfully!`,
      );
    } catch (error) {
      console.error("API Error:", error);

      if (error.response?.status === 413) {
        setMessage(
          "Error: File is too large. Maximum supported file size is 4 MB.",
        );
      } else if (error.response?.data instanceof Blob) {
        try {
          const errorText = await error.response.data.text();
          const errorData = JSON.parse(errorText);

          setMessage(`Error: ${errorData.detail || "Something went wrong."}`);
        } catch {
          setMessage("Something went wrong.");
        }
      } else {
        setMessage("Unable to connect to the server.");
      }
    } finally {
      setLoading(false);
    }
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

            <input type="file" onChange={handleFileChange} />
          </label>

          {selectedFile && (
            <p className="file-info">Selected: {selectedFile.name}</p>
          )}

          <input
            type="password"
            placeholder="Enter encryption password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <div className="buttons">
            <button onClick={() => handleProcess("encrypt")} disabled={loading}>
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

          {message && <p className="message">{message}</p>}
        </div>
      </div>
    </div>
  );
}

export default App;
