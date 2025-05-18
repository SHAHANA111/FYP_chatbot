const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const dotenv = require('dotenv');
const nodemailer = require('nodemailer');  // Import nodemailer
const authRoutes = require('./routes/auth');
const feedbackRoutes = require('./routes/feedback');  // New feedback route

dotenv.config();
const app = express();

app.use(cors());
app.use(express.json());

app.use('/api/auth', authRoutes);  // Authentication routes
app.use('/api/feedback', feedbackRoutes);  // Feedback route

mongoose.connect(process.env.MONGO_URI)
  .then(() => {
    app.listen(process.env.PORT, () => {
      console.log(`Auth server running on port ${process.env.PORT}`);
    });
  })
  .catch(err => console.error('MongoDB connection failed:', err));
