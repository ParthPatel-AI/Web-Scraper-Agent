import streamlit as st
import asyncio
from smart_scraper_main import webscraper
import pandas as pd
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Streamlit page
st.set_page_config(page_title="AgenticAI Web Scraper", page_icon="🕸️", layout="wide")

def main():
    st.title("🕸️ AgenticAI Web Scraper")
    st.markdown(
        """
        Welcome to the AgenticAI Web Scraper!  
        Enter a URL and custom instructions to extract structured data from any website using GPT-4.
        """
    )

    # Input fields
    url = st.text_input("Website URL", placeholder="https://example.com")
    instructions = st.text_area(
        "Extraction Instructions",
        placeholder="e.g. Extract all article titles and publication dates from the page."
    )
    truncate = st.checkbox("Truncate HTML to 12,000 characters (recommended for large pages)", value=True)

    # Scraping logic
    if st.button("Scrape Website"):
        if not url or not instructions:
            st.warning("Please provide both a URL and extraction instructions.")
            return

        with st.spinner("Scraping and extracting data..."):
            try:
                # Create and set event loop
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                # Show progress
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Log and execute scraping
                status_text.text("Initializing scraper...")
                progress_bar.progress(20)
                logger.info(f"Starting scrape for URL: {url}")
                
                # Execute scraping
                status_text.text("Scraping website...")
                progress_bar.progress(40)
                html_content, result, screenshot = loop.run_until_complete(
                    webscraper(
                        target_url=url,
                        instructions=instructions
                    )
                )
                progress_bar.progress(70)
                logger.info("Scraping completed successfully")

                # Process results
                status_text.text("Processing results...")
                if result and hasattr(result, 'articles'):
                    if isinstance(result.articles, list):
                        # Create DataFrame
                        df = pd.DataFrame([article.dict() for article in result.articles])
                        progress_bar.progress(90)
                        
                        # Display results
                        status_text.text("Displaying results...")
                        st.success("✅ Extraction successful!")
                        st.dataframe(df, use_container_width=True)
                        
                        # Display screenshot if available
                        if screenshot:
                            with st.expander("View Page Screenshot"):
                                st.image(screenshot, caption="Website Screenshot")
                        
                        # Download button for CSV
                        csv = df.to_csv(index=False)
                        st.download_button(
                            "Download Results as CSV",
                            csv,
                            "scraped_data.csv",
                            "text/csv",
                            key='download-csv'
                        )
                    else:
                        st.error("❌ Invalid data format returned")
                        logger.error("Result format invalid: articles not in list format")
                else:
                    st.error("❌ No valid data extracted. Please check your instructions or try another URL.")
                    logger.warning("No valid data in result or missing 'articles' attribute")

            except Exception as e:
                logger.error(f"Scraping failed: {str(e)}", exc_info=True)
                st.error("❌ Error during scraping or extraction")
                
                # Show detailed error in expander
                with st.expander("Show Error Details"):
                    st.code(f"""
            Error Type: {type(e).__name__}
            Error Message: {str(e)}
                    """)

            finally:
                # Cleanup
                if 'progress_bar' in locals():
                    progress_bar.progress(100)
                if 'status_text' in locals():
                    status_text.empty()
                loop.close()

    # Footer
    st.markdown("---")
    st.markdown("#### How it works")
    st.markdown(
        """
        1. Enter a website URL and your extraction instructions.
        2. The app scrapes the HTML and sends it to GPT-4 for structured data extraction.
        3. Results are displayed in a table if possible.
        """
    )
    st.markdown("Powered by [OpenAI GPT-4](https://openai.com/) and AgenticAI.")

if __name__ == "__main__":
    main()