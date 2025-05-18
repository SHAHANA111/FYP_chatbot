const express = require('express');
const nodemailer = require('nodemailer');
const router = express.Router();

router.post('/', async (req, res) => {
  const { name, email, message, rating } = req.body;
   console.log("Received feedback:", req.body);

  // Setup email transporter (using Gmail for this example)
  const transporter = nodemailer.createTransport({
    service: 'gmail',
    auth: {
      user: process.env.EMAIL_USER,  // Use your Gmail address
      pass: process.env.EMAIL_PASS   // Use your Gmail app password
    }
  });

  // Set up email options
  const mailOptions = {
    from: email,
    to: 'fypasn@gmail.com',
    subject: `Feedback from ${name}`,
    text: `Name: ${name}\nEmail: ${email}\nRating: ${rating}\nMessage: ${message}`,
  };

  try {
    await transporter.sendMail(mailOptions);
    res.status(200).json({ message: 'Feedback submitted successfully!' });
  } catch (error) {
    console.error('Error sending feedback email:', error);
    res.status(500).json({ error: 'Failed to send feedback. Please try again later.' });
  }
});

module.exports = router;
