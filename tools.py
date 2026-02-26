## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai_tools import SerperDevTool
from crewai.tools import tool

## Creating search tool
search_tool = SerperDevTool()

## Creating custom pdf reader tool
@tool("Read Financial Document")
def read_data_tool(path: str = 'data/sample.pdf') -> str:
    """Tool to read data from a pdf file from a path
    Args:
        path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.
    Returns:
        str: Full Financial Document file
    """
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        full_report = ""
        for page in reader.pages:
            full_report += page.extract_text() + "\n"
        return full_report
    except Exception as e:
        return f"Error reading PDF: {e}"

## Creating Investment Analysis Tool
@tool("Analyze Investment")
def analyze_investment_tool(financial_document_data: str) -> str:
    """Process and analyze the financial document data"""
    return "Investment analysis functionality to be implemented"

## Creating Risk Assessment Tool
@tool("Create Risk Assessment")
def create_risk_assessment_tool(financial_document_data: str) -> str:
    """Create risk assessment logic"""
    return "Risk assessment functionality to be implemented"