# AI Social Media Performance & Content Agent 📊

An AI-powered social media analytics and content planning application built using Python, Streamlit, and Google Gemini API.

The agent analyses Instagram performance data, identifies engagement patterns, discovers high-performing content, generates data-driven content ideas, and creates a personalized weekly content calendar.

## 🚀 Features

- **Instagram Data Upload:** Upload post and reel performance data through CSV files.
- **Engagement Analysis:** Calculate engagement rates using likes, comments, shares, saves, and reach.
- **Top Performing Posts:** Identify posts with the highest reach, engagement, saves, and shares.
- **Content Format Analysis:** Compare Reels, Carousels, and Images.
- **Best Posting Time:** Analyse engagement by weekday and hour.
- **Caption Analysis:** Explore relationships between caption length, hashtags, questions, and engagement.
- **AI-Powered Insights:** Use Gemini to generate performance analysis and recommendations.
- **Content Ideas:** Generate content ideas based on historical performance.
- **Weekly Content Calendar:** Create a customized content calendar based on niche, goals, and posting frequency.
- **CSV Export:** Download the generated content calendar.

## 🛠️ Technologies Used

- Python
- Google Gemini API
- Streamlit
- Pandas
- NumPy

## ⚙️ How It Works

1. Upload Instagram performance data or use sample data.
2. The application processes the data and calculates engagement metrics.
3. Python analytics functions identify top posts, content patterns, and posting times.
4. Gemini uses these analytical results to generate recommendations.
5. The AI generates content ideas and a weekly content calendar.
6. Download the calendar as a CSV file.

## 📂 Project Structure

```text
AI_Social_Media_Agent/
│
├── social_agent.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 💻 Installation & Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd AI_Social_Media_Agent
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```powershell
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API Key

Get an API key from Google AI Studio.

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

### 7. Run the application

```bash
streamlit run social_agent.py
```

## 📊 Required CSV Columns

The uploaded CSV must contain:

- date
- type
- caption
- likes
- comments
- shares
- saves
- reach

Supported content formats: Reel, Carousel, Image.

## 🧠 GenAI Concepts Demonstrated

- Generative AI
- Gemini Function Calling / Tool Use
- Prompt Engineering
- AI-powered Data Analysis
- Data-driven Content Recommendations
- Automated Content Planning
- Data Visualization

## 🔮 Future Improvements

- Instagram Graph API integration
- Automated performance data collection
- Historical performance database
- Post scheduling integration
- Content image generation
- Automated weekly reports

## 👩‍💻 Author

Created as a Generative AI and Data Analytics portfolio project.