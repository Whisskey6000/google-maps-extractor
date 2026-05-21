# Google Maps Leads Extractor

Asynchronous CLI scraper for extracting leads from Google Maps using Python 3.12, with automated website visiting to find corporate contact emails.

## 🚀 Tech Stack
* **Python 3.12**
* **Playwright** (asynchronous browser automation to render dynamic Google Maps content)
* **openpyxl** (styled Excel report generation)

## ⚡ Features
* **Asynchronous Scraping:** Fast data extraction with automatic scrolling of the Google Maps search feed.
* **Email Finder:** Extracts the company's website, visits it, and scans the homepage for contact emails using optimized regular expressions.
* **Robust Selectors:** Uses attribute-based selectors (`data-item-id`) to remain resilient against Google Maps layout updates.
* **Styled Excel Reports:** Saves leads to a structured Excel spreadsheet featuring corporate formatting (Navy blue headers, aligned cells, and auto-adjusted column widths).

## 🛠 Installation & Setup

1. **Navigate to the project directory:**
   ```bash
   cd portfolio_projects/2_google_maps_extractor
   ```

2. **Install dependencies and the Chromium browser:**
   ```bash
   py -3.12 -m pip install -r requirements.txt
   py -3.12 -m playwright install chromium
   ```

3. **Run the extractor:**
   Specify your search query (`--query`) and the maximum number of results to fetch (`--count`):
   ```bash
   py -3.12 main.py --query "dentist Chicago" --count 10
   ```

4. **Results:**
   A styled file (e.g., `leads.xlsx`) will be created in the project directory.
   *(Columns: Company Name, Phone, Website, Email, Address, Rating, Reviews, Google Maps URL)*
