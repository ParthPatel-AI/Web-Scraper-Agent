'''
from utils.browser_agent import webscapper_agent
from utils.llm_extractor import process_with_llm
from schema.article_schema import EuroArticleList
import asyncio
from IPython.display import Image as IPImage , display, HTML
import os
import json 
import pandas
from tabulate import tabulate



async def webscraper(target_url: str, instructions: str) -> tuple:
    result = None
    screenshot_bytes = None
    scraper = webscapper_agent()
    try:
        await scraper.init_browser()
        html_content = await scraper.scrape_content(target_url)

        if html_content:
            screenshot_bytes = await scraper.screenshot_buffer()
            result = await process_with_llm(html_content, instructions, truncate=True)

    except Exception as e:
        print(f"Error during web scraping: {e}")
        raise e 
    
    finally:
        await scraper.close()   

    return html_content, result, screenshot_bytes
'''

from utils.browser_agent import WebScraperAgent
from utils.llm_extractor import process_with_llm
from schema.article_schema import EuroArticleList
from typing import Tuple, Optional
import asyncio
import logging

logger = logging.getLogger(__name__)

async def webscraper(target_url: str, instructions: str) -> Tuple[Optional[str], Optional[EuroArticleList], Optional[bytes]]:
    """
    Scrape website content and process it with LLM
    
    Args:
        target_url (str): URL to scrape
        instructions (str): Instructions for LLM processing
    
    Returns:
        Tuple[Optional[str], Optional[EuroArticleList], Optional[bytes]]: 
            HTML content, processed result, and screenshot
    """
    result = None
    html_content = None
    screenshot_bytes = None
    scraper = WebScraperAgent()

    try:
        await scraper.init_browser()
        html_content = await scraper.scrape_content(target_url)

        if html_content:
            screenshot_bytes = await scraper.screenshot_buffer()
            result = await process_with_llm(html_content, instructions, truncate=True)

    except Exception as e:
        logger.error(f"Error during web scraping: {e}")
        raise
    
    finally:
        await scraper.close()   

    return html_content, result, screenshot_bytes