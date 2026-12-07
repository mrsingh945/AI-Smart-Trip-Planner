# ✈️ AI Smart Trip Planner

An AI-powered travel planning application that helps users plan personalized trips with AI-generated itineraries, destination recommendations, budget estimation, travel research and interactive maps.

## 🚀 Features

- **AI Destination Recommendations:** Suggests destinations based on travel preferences, budget and interests.
- **AI Travel Research:** Collects information about tourist attractions, hotels, restaurants and transportation.
- **Smart Itinerary Generator:** Creates personalized day-wise travel itineraries.
- **Budget Planner:** Estimates trip expenses and provides category-wise budget breakdowns.
- **Interactive Travel Map:** Displays travel routes between starting locations and destinations.
- **Live Weather Forecast:** Provides current weather conditions and forecasts.
- **Nearby Tourist Attractions:** Helps discover popular attractions near destinations.
- **AI Travel Chatbot:** Answers travel-related questions.
- **Hotel and Flight Recommendations:** Provides travel accommodation and flight information.
- **Destination Image Gallery:** Displays destination photographs.
- **PDF and TXT Reports:** Allows users to download their trip plans.

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Programming Language:** Python
- **AI / LLM:** Groq
- **Agent Framework:** LangChain
- **Travel Research:** Tavily API
- **Maps:** Folium, OpenRouteService, OpenStreetMap
- **Weather:** Open-Meteo API
- **PDF Generation:** ReportLab
- **Version Control:** Git and GitHub

## ⚙️ Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/AI-Smart-Trip-Planner.git
   ```

2. Navigate to the project folder:

   ```bash
   cd AI-Smart-Trip-Planner
   ```

3. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

4. Activate the environment on Windows:

   ```bash
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Create a `.env` file in the project root and add your API keys:

   ```env
   GROQ_API_KEY=your_groq_api_key
   TAVILY_API_KEY=your_tavily_api_key
   OPENROUTESERVICE_API_KEY=your_openrouteservice_api_key
   ```

7. Run 
    streamlit run app.py