# AutoScout Pro - Automobile Info Scraper

A premium web application to scrape and display automobile specifications from **carwow**.

## Project Structure
- `backend/`: FastAPI server with scraping logic using Playwright and BeautifulSoup.
- `frontend/`: React application built with Vite and Vanilla CSS.

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js & npm

### Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```
5. Run the FastAPI server:
   ```bash
   python main.py
   ```
   The API will be available at `http://localhost:8000`.

### Frontend Setup
1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
   The application will be available at the URL shown in your terminal (usually `http://localhost:5173`).

## Features
- **Premium Design**: Modern, glassmorphism-based UI with smooth animations.
- **Dynamic Scraping**: Uses Playwright to handle dynamic content on carwow.
- **FastAPI Backend**: High-performance asynchronous API.
- **Real-time Specs**: Get engine details, horsepower, torque, and more instantly.
