const express = require("express");
const path = require("path");
const app = express();
const PORT = 3000;

// Serve static files (HTML pages)
app.use(express.static(path.join(__dirname, "pages")));

// Example endpoint that calls the backend
app.get("/api/test-backend", async (req, res) => {
  try {
    const response = await fetch("http://backend:8000/");
    const data = await response.text();
    res.send(`Backend says: ${data}`);
  } catch (err) {
    console.error(err);
    res.status(500).send("Could not connect to backend");
  }
});

app.listen(PORT, () => console.log(`Frontend running on port ${PORT}`));
