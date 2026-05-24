const path = require('path');
const axios = require('axios');
const express = require('express');
require('dotenv').config();

const app = express();
const PORT = process.env.FRONTEND_PORT || 3000;
const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:5000';

app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

app.get('/', (req, res) => {
  res.render('index', {
    status: null,
    message: null,
    formData: {}
  });
});

app.post('/submit', async (req, res) => {
  const payload = {
    itemName: req.body.itemName,
    itemId: req.body.itemId,
    itemUuid: req.body.itemUuid,
    itemHash: req.body.itemHash
  };

  try {
    const response = await axios.post(`${BACKEND_URL}/api/items`, payload, {
      headers: { 'Content-Type': 'application/json' },
      timeout: 10000
    });

    res.render('index', {
      status: 'success',
      message: response.data.message || 'Item saved successfully.',
      formData: {}
    });
  } catch (error) {
    const backendMessage = error.response?.data?.error || error.message;

    res.status(error.response?.status || 500).render('index', {
      status: 'error',
      message: `Could not save item: ${backendMessage}`,
      formData: payload
    });
  }
});

app.listen(PORT, () => {
  console.log(`Frontend running at http://localhost:${PORT}`);
});
