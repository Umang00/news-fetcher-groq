# News Fetcher with Groq Function Calling

A modern web application that fetches news articles using the Guardian API with intelligent natural language processing powered by Groq AI.

## 🚀 Features

- **Natural Language Search**: Ask for news in plain English (e.g., "Show me tech news from the US")
- **Filter-Based Search**: Use topic, country, and category filters for precise results
- **Guardian API Integration**: Full compliance with latest Guardian API specifications
- **Intelligent Fallback**: Automatic fallback to direct API when Groq fails
- **Rich Metadata**: Articles include author, thumbnail, rating, and publication details
- **Real-time Updates**: Auto-triggered searches as you type
- **Responsive Design**: Modern, mobile-friendly interface

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **APIs**: Guardian API, Groq AI
- **Styling**: Custom CSS with Font Awesome icons
- **Deployment**: Ready for Vercel, Heroku, or any Python hosting

## 📋 Prerequisites

- Python 3.8+
- Guardian API key (free at [open-platform.theguardian.com](https://open-platform.theguardian.com/))
- Groq API key (optional, for natural language processing)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd news-fetcher
```

### 2. Install Dependencies
```bash
pip install flask requests python-dotenv
```

### 3. Environment Setup
Create a `.env` file:
```env
GUARDIAN_API_KEY=your_guardian_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the Application
```bash
python app.py
```

### 5. Open in Browser
Navigate to `http://localhost:5000`

## 📖 Usage

### Natural Language Search
- Type queries like "Show me technology news" or "Latest sports updates"
- The app uses Groq AI to understand your intent
- Falls back to Guardian API if Groq is unavailable

### Filter-Based Search
- Use the **Topic** field for specific subjects (e.g., "technology", "sports")
- Select **Country** for location-based news
- Choose **Category** for news type (Business, Technology, etc.)
- Adjust **Articles** count (5, 10, or 20)

### Example Queries
- "Show me tech news from the US"
- "Latest business updates from India"
- "AI and artificial intelligence news"
- "Sports news from UK"

## 🔧 API Configuration

### Guardian API
1. Visit [open-platform.theguardian.com](https://open-platform.theguardian.com/)
2. Sign up for a free account
3. Generate an API key
4. Add to your `.env` file

### Groq API (Optional)
1. Visit [console.groq.com](https://console.groq.com/)
2. Create an account
3. Generate an API key
4. Add to your `.env` file

**Note**: The application works perfectly without Groq API - it will automatically fall back to direct Guardian API calls.

## 📁 Project Structure

```
news-fetcher/
├── app.py                 # Flask application
├── news_fetcher.py       # Guardian API integration
├── templates/
│   └── index.html        # Frontend interface
├── static/               # CSS and assets
├── .env                  # Environment variables
├── .env.example         # Environment template
└── README.md            # This file
```

## 🐛 Troubleshooting

### Common Issues

1. **"No articles found"**
   - Check your Guardian API key
   - Verify internet connection
   - Try different search terms

2. **Groq API errors**
   - The app automatically falls back to Guardian API
   - Check your Groq API key if you want natural language processing

3. **Frontend not displaying results**
   - Check browser console for errors
   - Ensure JavaScript is enabled
   - Try refreshing the page

### Debug Mode
Enable debug logging by setting:
```python
app.debug = True
```

## 🔒 Security Notes

- Never commit your `.env` file to version control
- Use environment variables in production
- Rotate API keys regularly
- Monitor API usage to avoid rate limits

## 📊 API Rate Limits

- **Guardian API**: 5,000 requests/day (free tier)
- **Groq API**: Varies by plan
- **Application**: Implements proper rate limiting and error handling

## 🚀 Deployment

### Vercel
1. Connect your GitHub repository
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push

### Heroku
1. Create a `Procfile`:
   ```
   web: python app.py
   ```
2. Set environment variables in Heroku dashboard
3. Deploy using Git

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- [The Guardian](https://www.theguardian.com/) for providing the news API
- [Groq](https://groq.com/) for AI-powered natural language processing
- [Flask](https://flask.palletsprojects.com/) for the web framework

## 📞 Support

If you encounter any issues:

1. Check the [troubleshooting section](#-troubleshooting)
2. Review the [debugging guide](FRONTEND_DEBUGGING_GUIDE.md)
3. Open an issue on GitHub
4. Contact the development team

---

**Built with ❤️ for modern news consumption**