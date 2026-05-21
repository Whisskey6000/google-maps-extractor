import sys
import asyncio
import argparse
import logging
from scraper import scrape_google_maps
from exporter import export_to_excel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

async def main():
    parser = argparse.ArgumentParser(description="Google Maps B2B Leads Extractor & Email Finder")
    parser.add_argument("-q", "--query", required=True, help="Search query (e.g., 'dentists in Miami')")
    parser.add_argument("-c", "--count", type=int, default=10, help="Maximum number of results to extract (default: 10)")
    parser.add_argument("-o", "--output", default="leads.xlsx", help="Output Excel filename (default: leads.xlsx)")
    
    args = parser.parse_args()
    
    logger.info("=== Starting Google Maps Leads Extractor ===")
    logger.info(f"Query: {args.query}")
    logger.info(f"Target count: {args.count}")
    logger.info(f"Output file: {args.output}")
    
    try:
        # Run scraper
        leads = await scrape_google_maps(args.query, args.count)
        
        logger.info(f"Scraping completed. Extracted leads: {len(leads)}")
        
        # Export to Excel
        if leads:
            logger.info(f"Exporting data to {args.output}...")
            success = export_to_excel(leads, args.output)
            if success:
                logger.info(f"Data saved successfully to {args.output}! 🎉")
            else:
                logger.error("Failed to export data to Excel.")
        else:
            logger.warning("No leads extracted. Excel file was not created.")
            
    except Exception as e:
        logger.error(f"Critical error occurred: {e}", exc_info=True)

if __name__ == "__main__":
    # Fix for Windows event loop policy with Playwright
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
