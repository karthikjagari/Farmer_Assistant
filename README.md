# Farmer Assistance Platform 🌾

A comprehensive multilingual platform that enables farmers to get expert agricultural advice through text, images, voice, and video queries. The platform supports multiple regional languages and connects farmers with verified agricultural experts.

## 🌟 Features

### For Farmers
- **Multilingual Support**: Ask questions in Hindi, Tamil, Telugu, Bengali, Marathi, and more
- **Multiple Input Methods**: Submit queries via text, images, voice recordings, or videos
- **Expert Network**: Connect with verified agricultural experts from your district
- **Real-time Updates**: Track query status and get notifications
- **Query History**: Access all previous queries and expert responses
- **Weather & Market Info**: Get real-time weather updates and crop prices

### For Experts
- **Query Management**: View and respond to assigned queries
- **Mobile-Friendly**: Respond via handheld devices
- **Expertise Areas**: Specialize in specific topics and districts
- **Response Tracking**: Monitor query resolution status

### For Administrators
- **User Management**: Manage farmers and experts
- **Topic Management**: Create and manage query topics dynamically
- **Expert Assignment**: Assign experts to specific districts and topics
- **System Analytics**: Monitor platform usage and performance

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git

### Installation

1. **Navigate to the project folder**
   ```bash
   cd farmer_assistant
   ```
   
   Note: The main project folder is named `farmer_assistant`. If you see a folder named `files`, you can rename it using the provided script.

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example environment file
   cp env_example.txt .env
   
   # Edit .env with your configuration
   # At minimum, set SECRET_KEY and email credentials
   ```

5. **Initialize the database**
   ```bash
   python app.py
   ```
   The database will be created automatically on first run.

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and go to `http://localhost:5000`

## 📁 Project Structure

```
farmer-assistance-platform/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment configuration example
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Homepage
│   ├── register.html     # Registration page
│   ├── login.html        # Login page
│   ├── farmer_dashboard.html    # Farmer dashboard
│   ├── expert_dashboard.html    # Expert dashboard
│   ├── admin_dashboard.html     # Admin dashboard
│   └── submit_query.html        # Query submission
├── uploads/              # File uploads (created automatically)
└── farmer_assistance.db  # SQLite database (created automatically)
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `env_example.txt`:

```bash
# Required
SECRET_KEY=your-super-secret-key
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Optional (defaults provided)
FLASK_ENV=development
DEBUG=True
DATABASE_URL=sqlite:///farmer_assistance.db
```

### Email Configuration

For OTP verification, you need to set up email credentials:

1. **Gmail Setup**:
   - Enable 2-factor authentication
   - Generate an App Password
   - Use the App Password in `MAIL_PASSWORD`

2. **Other Email Providers**:
   - Update `MAIL_SERVER`, `MAIL_PORT` accordingly
   - Configure SMTP settings

## 👥 User Types

### 1. Farmers
- Register with district and language preferences
- Submit queries in multiple formats
- Receive expert advice
- Track query history

### 2. Agricultural Experts
- Verified professionals
- Respond to assigned queries
- Specialize in specific topics/areas
- Mobile-friendly interface

### 3. Administrators
- Manage users and topics
- Assign expert areas
- Monitor system performance
- Handle user verification

## 🌐 Supported Languages

- English (en)
- Hindi (hi) - हिंदी
- Tamil (ta) - தமிழ்
- Telugu (te) - తెలుగు
- Bengali (bn) - বাংলা
- Marathi (mr) - मराठी
- Gujarati (gu) - ગુજરાતી
- Kannada (kn) - ಕನ್ನಡ
- Malayalam (ml) - മലയാളം
- Punjabi (pa) - ਪੰਜਾਬੀ

## 📱 Features in Detail

### Query Submission
- **Text Queries**: Detailed text descriptions
- **Image Upload**: Photos of crop issues, soil conditions
- **Voice Recording**: Audio queries for convenience
- **Video Upload**: Video demonstrations of problems

### Expert Assignment
- **District-based**: Experts assigned to farmer's district
- **Topic Matching**: Experts matched by expertise area
- **Load Balancing**: Prevents expert overload
- **Response Tracking**: Ensures timely responses

### Security Features
- **OTP Verification**: Email-based account verification
- **Password Hashing**: Secure password storage
- **Session Management**: Secure user sessions
- **File Upload Security**: Validated file types and sizes

## 🛠️ Development

### Adding New Features

1. **Database Models**: Add new models in `app.py`
2. **Routes**: Add new routes in `app.py`
3. **Templates**: Create new HTML templates
4. **JavaScript**: Add client-side functionality

### Database Migrations

The application uses SQLAlchemy with automatic table creation. For production:

```bash
# Install Flask-Migrate
pip install Flask-Migrate

# Initialize migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### Testing

```bash
# Install testing dependencies
pip install pytest pytest-flask

# Run tests
pytest
```

## 🚀 Deployment

### Production Setup

1. **Environment Variables**:
   ```bash
   FLASK_ENV=production
   DEBUG=False
   SECRET_KEY=your-production-secret-key
   ```

2. **Database**: Use PostgreSQL or MySQL for production
   ```bash
   DATABASE_URL=postgresql://user:password@localhost/farmer_assistance
   ```

3. **Web Server**: Use Gunicorn with Nginx
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

4. **File Storage**: Use cloud storage (AWS S3, Google Cloud Storage)
5. **Email Service**: Use transactional email services (SendGrid, Mailgun)

### Netlify (Serverless) Deployment

See `NETLIFY_DEPLOYMENT.md` for the full step-by-step guide. High-level steps:

1. Install & login to Netlify CLI.
2. Run `netlify init` to create/link a site.
3. Set the required environment variables (`SECRET_KEY`, `DATABASE_URL`, etc.) in the Netlify dashboard.
4. Deploy with `netlify deploy --build --prod`.
5. Hit `/api/init-db` once (with the `INIT_DB_KEY`) to bootstrap tables, admin user, and sample topics.

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Email: jktechverse1@gmail.com
- Phone: +91 7995360259

## 🙏 Acknowledgments

- Flask community for the excellent web framework
- Bootstrap for the responsive UI components
- Font Awesome for the beautiful icons
- All contributors and testers

---

**Made with ❤️ for farmers worldwide**
